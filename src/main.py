import pygame
import sys
from settings import *
from player import Player
from ui import Interfata

class Game:
    def __init__(self):
        pygame.init()
        
        # setam window-ul
        
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

        width, height = self.screen.get_size()        
        pygame.display.set_caption("escape room")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # instantiem clasele din celelalte fisiere
        self.player = Player()
        self.ui = Interfata()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            action = self.ui.handle_event(event)
            if action == "quit":
                self.running = False

    def update(self):
        self.ui.update()
        if not self.ui.menu_active:
            self.player.update()

    def draw(self):
        self.screen.fill((30, 30, 30))

        if self.ui.menu_active:
            self.ui.draw(self.screen)
        else:
            self.player.draw(self.screen)

        pygame.display.flip()

    def run(self):
        # bucla infinita pt joc
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(fps)
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()