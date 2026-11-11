import pygame
from settings import *

class Player:
    def __init__(self):
        # player-ul este un patrat albastru
        self.surface = pygame.Surface((50, 50))
        self.surface.fill((0, 128, 255))
        
        # hitbox-ul este pus pe mijlocul ecranului
        self.rect = self.surface.get_rect(center=(width // 2, height // 2))

        self.pos = pygame.math.Vector2(self.rect.center)
        self.speed = 500

    def move_player(self, keys, dt):
        # verifica ce taste s-au apasat
        if keys[pygame.K_w]:
            self.rect.y -= self.speed * dt
        if keys[pygame.K_s]:
            self.rect.y += self.speed * dt
        if keys[pygame.K_a]:
            self.rect.x -= self.speed * dt
        if keys[pygame.K_d]:
            self.rect.x += self.speed * dt

    def update(self, dt):
        # misca playerul dupa wasd
        keys = pygame.key.get_pressed()
        self.move_player(keys, dt)

    def draw(self, screen):
        # desenam jucatorul pe ecran
        screen.blit(self.surface, self.rect)