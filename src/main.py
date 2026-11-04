import pygame
import sys
from settings import *
from player import Player
from ui import Interfata

class Game:
    def __init__(self):
        pygame.init()
        
        # setam window-ul
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("escape room")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # instantiem clasele din celelalte fisiere
        self.player = Player()
        self.ui = Interfata()

    def handle_events(self):
        # verificam daca dam click pe x
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # dam pass la event uri catre ui ca sa proceseze gheorghe clickurile
            if event.type == pygame.MOUSEBUTTONDOWN:
                print("click gasit la coordonate", event.pos)

    def update(self):
        # apelam update din clasa player
        self.player.update()

    def draw(self):
        # curatam ecranul cu gri
        self.screen.fill((30, 30, 30))
        
        # desenam elementele in ordine pe layere
        self.player.draw(self.screen)
        self.ui.draw(self.screen)
        
        # dam update la monitor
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