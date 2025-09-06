import pygame

import game.utils.ui as ui

# 3 основные функции
# update()
# draw()
# event(event)

class Menu:
    def __init__(self, screen, main_ref):
        self.screen = screen
        self.main_ref = main_ref

        self.button_color = [102,253,0]

    def close(self):
        self.main_ref.add_event('close_menu')


    def init_ui(self):
        self.button_close = ui.Button(100, 500, 100, 100, 'Закрыть', self.button_color,self.close)
        self.main_ref.add_event_func(self.button_close.update_event)

    def update(self):
        pass

    def draw(self):
        self.button_close.draw(self.screen)
        ui.label(self.screen, "hello",[100,100])

    def update_event(self,event):
        pass


    def destroy_ui(self):
        self.main_ref.remove_event_func(self.button_close.update_event)

    def destroy_update(self):
        pass

    def destroy_draw(self):
        self.main_ref.remove_draw_func(self.draw)

    def destroy_update_event(self):
        pass