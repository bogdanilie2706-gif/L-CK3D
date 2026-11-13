import pygame
from settings import *

class Player:
    def __init__(self):
        # player-ul este un patrat albastru

        self.sheet = pygame.image.load('player_photos/player_spritesheet.png').convert_alpha()
        self.frame_width = 51
        self.frame_height = 100

        self.animations = {
            'up': [],
            'down': [],
            'left': [],
            'right': []
        }

        self.incarca_cadre()

        self.direction = 'down'
        self.status = 'idle'
        self.frame_index = 0
        self.animation_speed = 10

        self.image = self.animations[self.direction][0]
        self.rect = self.image.get_rect(center=(width // 2, height // 2))

        self.pos = pygame.math.Vector2(self.rect.center)
        self.speed = 250

    def incarca_cadre(self):
        # mapam randurile
        randuri = ['down', 'up', 'left', 'right']
        
        for rand_idx, directie in enumerate(randuri):
            for coloana in range(7):
                x = coloana * self.frame_width
                y = rand_idx * self.frame_height
                
                # facem o suprafata goala si perfect transparenta (srcalpha)
                cadru = pygame.Surface((self.frame_width, self.frame_height), pygame.SRCALPHA)
                
                # decupam bucata din sheet si o lipim pe suprafata goala
                cadru.blit(self.sheet, (0, 0), (x, y, self.frame_width, self.frame_height))
                
                self.animations[directie].append(cadru)

    def move_player(self, keys, dt):
        # verifica ce taste s-au apasat
        if keys[pygame.K_w]:
            self.status = 'walk'
            self.direction = 'up'
            self.rect.y -= self.speed * dt
        if keys[pygame.K_s]:
            self.status = 'walk'
            self.direction = 'down'
            self.rect.y += self.speed * dt
        if keys[pygame.K_a]:
            self.status = 'walk'
            self.direction = 'left'
            self.rect.x -= self.speed * dt
        if keys[pygame.K_d]:
            self.status = 'walk'
            self.direction = 'right'
            self.rect.x += self.speed * dt

    def animare(self, dt):
        if self.status == 'idle':
            self.frame_index = 0 # idle
        else:
            self.frame_index += self.animation_speed * dt
            
            if self.frame_index >= 7:
                self.frame_index = 1
                
        # facem update la imaginea afisata
        self.image = self.animations[self.direction][int(self.frame_index)]

    def update(self, dt):
        # misca playerul dupa wasd
        keys = pygame.key.get_pressed()
        self.status = 'idle'
        self.move_player(keys, dt)

        self.animare(dt)

    def draw(self, screen):
        # desenam jucatorul pe ecran
        screen.blit(self.image, self.rect)