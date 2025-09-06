import pygame
import sys
import datetime
import numpy as np

import game.utils.ui as ui
import globals as gl
import game.utils.timer as tm
import network.client as cl
from game.menu import Menu

class Main:
    def __init__(self, cursor=None, connect=None, user_id=None):
        pygame.init()
        pygame.mixer.init()

        self.user_id = user_id
        self.cursor = cursor
        self.connect = connect
        self.user_data = {}
        gl.database = {'cursor': self.cursor, 'connect': self.connect}

        self.screen = pygame.display.set_mode((500, 600))
        self.clock = pygame.time.Clock()
        self.FPS = 144
        self.running = True
        self.button_color = [102, 253, 0]

        self.update_list = []
        self.draw_list = []
        self.event_list = []
        self.event = []
        self.dt = 0

        self.main_ref=self

        if self.user_id:
            self.update_user_data(self.user_id)

        self.game = None
        if self.user_id:
            self.init_game()

    def update_user_data(self, user_id):
        self.cursor.execute(""" Select * from users where id = ? """, [user_id])
        self.data = self.cursor.fetchone()
        self.user_data['id'] = self.data[0]
        self.user_data['login'] = self.data[1]
        self.user_data['password'] = self.data[2]
        self.user_data['rating'] = self.data[3]
        self.user_data['nickname'] = self.data[4]
        gl.user_data = self.user_data

    def draw_linear_gradient(self, screen, color_start, color_end, vertical=True):
        width, height = screen.get_size()
        if vertical:
            for y in range(height):
                ratio = y / height
                r = int(color_start[0] + (color_end[0] - color_start[0]) * ratio)
                g = int(color_start[1] + (color_end[1] - color_start[1]) * ratio)
                b = int(color_start[2] + (color_end[2] - color_start[2]) * ratio)
                pygame.draw.line(screen, (r, g, b), (0, y), (width, y))
        else:
            for x in range(width):
                ratio = x / width
                r = int(color_start[0] + (color_end[0] - color_start[0]) * ratio)
                g = int(color_start[1] + (color_end[1] - color_start[1]) * ratio)
                b = int(color_start[2] + (color_end[2] - color_start[2]) * ratio)
                pygame.draw.line(screen, (r, g, b), (x, 0), (x, height))

    def add_update_func(self, object):
        self.update_list.append(object)
    def remove_update_func(self, object):
        self.update_list.remove(object)

    def add_draw_func(self, object):
        self.draw_list.append(object)
    def remove_draw_func(self, object):
        self.draw_list.remove(object)

    def add_event_func(self, object):
        self.event_list.append(object)
    def remove_event_func(self, object):
        self.event_list.remove(object)

    def add_event(self, object):
        self.event.append(object)
    def remove_event(self, object):
        self.event.remove(object)

    def init_game(self):
        self.game = Game(self.screen, self.main_ref)
        self.game.register_connect_room()
        self.game.init_ui()

        self.add_update_func(self.game.update_game_state)
        self.add_update_func(self.game.update_timers)
        self.add_draw_func(self.game.rendering)

    def destroy_game(self):
        self.game.disconnect_server()
        self.game.destroy_ui()
        self.remove_update_func(self.game.update_game_state)
        self.remove_update_func(self.game.update_timers)
        self.remove_draw_func(self.game.rendering)

    def init_menu(self):
        self.menu = Menu(self.screen, self.main_ref)
        self.menu.init_ui()
        self.add_update_func(self.menu.update)
        self.add_draw_func(self.menu.draw)

    def destroy_menu(self):
        self.menu.destroy_ui()
        self.menu.destroy_draw()
        self.menu.destroy_update()
        self.menu.destroy_update_event()

    def game_loop(self):
        while self.running:
            self.draw_linear_gradient(self.screen, [147, 112, 219], [0, 125, 193], vertical=True)
            pygame.display.set_caption(f'{gl.game_state}')
            self.dt = self.clock.tick(self.FPS) / 1000.0
            gl.time += self.dt

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.click_x, self.click_y = event.pos
                for event_object in self.event_list:
                    event_object(event)

            keys = pygame.key.get_pressed()

            for event in self.event:
                if event == 'close_game':
                    self.remove_event(event)
                    self.destroy_game()
                    self.init_menu()
                if event == 'close_menu':
                    self.remove_event(event)
                    self.destroy_menu()
                    self.init_game()


            for update in self.update_list:
                update()

            for draw in self.draw_list:
                draw()

            pygame.display.update()
        pygame.quit()

class Game:
    def __init__(self, screen, main_ref):
        self.user_data = gl.user_data
        self.cursor = gl.database['cursor']
        self.connect = gl.database['connect']

        self.screen = screen
        self.main_ref=main_ref

        self.button_color = [102, 253, 0]
        self.sprites = {}
        self.event_list = []
        self.load_image()

    def disconnect_server(self):
        self.client.send(f'disconnect/{self.client.addr}')
    def connection(self):
        self.client = cl.Client()
        self.client.start()

    def register(self):
        addr = self.client.addr
        self.client.send(f'register/{addr}/{self.user_data["nickname"]}')

    def join_room(self, room):
        addr = self.client.addr
        self.client.send(f'join/{addr}/{room}')

    def end_round(self):
        gl.game_state = 'wait_server'
        choice = gl.player_choice
        self.client.send(f'round/{self.client.addr}/{choice}')

    def rendering(self):
        self.button_rock.draw(self.screen)
        self.button_paper.draw(self.screen)
        self.button_scissors.draw(self.screen)
        self.button_close.draw(self.screen)
        self.screen.blit(self.sprites[gl.player_choice], [200, 350])

    def update_game_state(self):
        if gl.game_state == 'start_round':
            gl.game_state = 'round'
            gl.game_state_timer = None
            gl.game_state_timer = tm.GameStateTimer(gl.time, 4, self.end_round, screen=self.screen, type='round')
        elif gl.game_state == 'start_pause':
            gl.game_state = 'pause'
            gl.game_state_timer = None
            gl.game_state_timer = tm.GameStateTimer(gl.time, 2, lambda: setattr(gl, 'game_state', 'start_round'), screen=self.screen, type='pause')
        elif gl.game_state == 'pause':
            if gl.winner_choice != "None":
                self.screen.blit(self.sprites[gl.winner_choice], [200, 150])
                if gl.winner_addr == self.client.addr:
                    ui.label(self.screen, 'Ты победил', [200, 100], size=32)
                else:
                    ui.label(self.screen, 'Ты проиграл', [200, 100], size=32)
            else:
                ui.label(self.screen, 'Ничья', [200, 100], size=32)
        elif gl.game_state == 'reconnect_room':
            self.join_room('test_room')
            gl.game_state = 'wait_server'

    def update_timers(self):
        if gl.game_state_timer:
            gl.game_state_timer.start_timer(gl.time)

    def load_image(self):
        image_rock = pygame.image.load('resources//rock.png').convert_alpha()
        image_paper = pygame.image.load('resources//paper.png').convert_alpha()
        image_scissors = pygame.image.load('resources//scissors.png').convert_alpha()
        self.sprites = {'rock': image_rock, 'paper': image_paper, 'scissors': image_scissors}

    def init_ui(self):
        self.button_rock = ui.Button(100, 500, 100, 100, 'Камень', self.button_color, lambda: setattr(gl, 'player_choice', 'rock'))
        self.main_ref.add_event_func(self.button_rock.update_event)
        self.button_scissors = ui.Button(200, 500, 100, 100, 'Ножницы', self.button_color, lambda: setattr(gl, 'player_choice', 'scissors'))
        self.main_ref.add_event_func(self.button_scissors.update_event)
        self.button_paper = ui.Button(300, 500, 100, 100, 'Бумага', self.button_color, lambda: setattr(gl, 'player_choice', 'paper'))
        self.main_ref.add_event_func(self.button_paper.update_event)

        self.button_close = ui.Button(20, 500, 50, 50, 'закрыть', self.button_color, self.close)
        self.main_ref.add_event_func(self.button_close.update_event)

    def destroy_ui(self):
        self.main_ref.remove_event_func(self.button_rock.update_event)
        self.main_ref.remove_event_func(self.button_scissors.update_event)
        self.main_ref.remove_event_func(self.button_paper.update_event)

        self.main_ref.remove_event_func(self.button_close.update_event)


    def register_connect_room(self):
        self.connection()
        self.register()
        self.join_room('test_room')

    def close(self):
        self.main_ref.add_event('close_game')