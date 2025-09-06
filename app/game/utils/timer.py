import globals as gl
import game.utils.ui as ui

class GameStateTimer:
    def __init__(self,t0,t1,func=None,screen=None,type=None):
        self.t0=t0
        self.t1=t1
        self.func=func
        self.screen=screen

        self.type=type

        self.active=True

    def start_timer(self,time):
        if not self.active:
            return False

        if self.screen:
            if self.type == 'pause':
                ui.label(self.screen, "Pause", [20, 20])
            if self.type == 'round':
                ui.label(self.screen, "Round", [20, 20])
            ui.label(self.screen,str(round((self.t0+self.t1)-gl.time,1)),[220,20])

        if time >= self.t0+self.t1:
            if self.func:
                self.func()
            self.active = False
            gl.game_state_timer = None
            return False  # Таймер завершен

        return True