import pygame
import sys
from enum import Enum, auto
from settings import *
from world.player import Player
from ui.menus import Interfata

class Mode(Enum):
    MENU = auto()    # meniul principal
    PLAY = auto()    # jocul propriu-zis
    PAUSE = auto()


class Game:
    def __init__(self):
        pygame.init()
        
        # setam window-ul
        screen_flags = pygame.SCALED | (pygame.FULLSCREEN if FULLSCREEN else 0)
        self.screen = pygame.display.set_mode((width, height), screen_flags)
        pygame.display.set_caption("L?CK3D")
        
        self.clock = pygame.time.Clock()
        self.running = True

        self.mode = Mode.MENU # menu game pause etc
        self.player = Player()
        self.ui = Interfata()
        self.pause_overlay = self._make_pause_overlay()

    def new_game(self):
        # self.player = Player() se va folosi dupa ce se face 
        self.mode = Mode.PLAY
        self.ui.menu_active = False

    def to_menu(self):
        self.mode = Mode.MENU
        self.ui.menu_active = True
        self.ui.fade = 0.0

    def pause(self):
        if self.mode == Mode.PLAY:
            self.mode = Mode.PAUSE

    def resume(self):
        if self.mode == Mode.PAUSE:
            self.mode = Mode.PLAY

    def quit(self):
        self.running = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
                continue
            
            if self.mode == Mode.MENU:
                action = self.ui.handle_event(event)
                if action == "start":
                    self.new_game()
                elif action == "quit":
                    self.quit()
            
            elif self.mode == Mode.PLAY:
                if event.type == pygame.KEYDOWN: 
                    if event.key == pygame.K_ESCAPE:
                        self.pause()
                    # alte butoane cum ar fi E sau F depinde ce folosim
            
            elif self.mode == Mode.PAUSE:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.resume()
                    elif event.key == pygame.K_m:
                        self.to_menu()
            


    def update(self, dt):
        self.ui.update()                 # animatii meniu, hover, cursor
        if self.mode == Mode.PLAY:      # playerul se misca doar in joc
            self.player.update(dt)

    def draw(self):
        self.screen.fill((30, 30, 30))

        if self.mode == Mode.MENU:
            self.ui.draw(self.screen)
        else:
            self.player.draw(self.screen)
            if self.mode == Mode.PAUSE:
                self.screen.blit(self.pause_overlay, (0,0))

        pygame.display.flip()

    def _make_pause_overlay(self):
        # meniu de pauza temporar 

        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        big = pygame.font.SysFont("arial", 56, bold=True)
        small = pygame.font.SysFont("arial", 22)
        title = big.render("PAUZĂ", True, (255, 235, 180))
        hint = small.render("ESC - continuă   ·   M - meniul principal", True, (220, 220, 220))
        overlay.blit(title, title.get_rect(center=(width // 2, height // 2 - 20)))
        overlay.blit(hint, hint.get_rect(center=(width // 2, height // 2 + 35)))
        return overlay

    def run(self):
        # bucla infinita pt joc
        while self.running:

            dt = min(self.clock.tick(fps) / 1000.0, MAX_DT)

            self.handle_events()
            self.update(dt)
            self.draw()
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()