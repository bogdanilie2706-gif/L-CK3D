import pygame
from settings import *

class Player:
    def __init__(self):
        # player-ul este un patrat albastru

        self.sheet = pygame.image.load(SPRITES_DIR / 'player_spritesheet.png').convert_alpha()
        self.player_frame_width = 51
        self.player_frame_height = 100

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
        self.animation_speed = 8

        self.image = self.animations[self.direction][0]
        self.rect = self.image.get_rect(center=(width // 2, height // 2))

        self.pos = pygame.math.Vector2(self.rect.center)

    def incarca_cadre(self):
        # mapam randurile
        randuri = ['down', 'up', 'left', 'right']
        
        for rand_idx, directie in enumerate(randuri):
            for coloana in range(7):
                x = coloana * self.player_frame_width
                y = rand_idx * self.player_frame_height
                
                # facem o suprafata goala si perfect transparenta (srcalpha)
                cadru = pygame.Surface((self.player_frame_width, self.player_frame_height), pygame.SRCALPHA)
                
                # decupam bucata din sheet si o lipim pe suprafata goala
                cadru.blit(self.sheet, (0, 0), (x, y, self.player_frame_width, self.player_frame_height))
                
                self.animations[directie].append(cadru)

    def move_player(self, keys, dt):
        # verifica ce taste s-au apasat
        directie = pygame.math.Vector2(0,0)

        if keys[pygame.K_w]:
            directie.y -= 1
            self.direction = 'up'
        if keys[pygame.K_s]:
            directie.y += 1
            self.direction = 'down'
        if keys[pygame.K_a]:
            directie.x -= 1
            self.direction = 'left'
        if keys[pygame.K_d]:
            directie.x += 1
            self.direction = 'right'
        
        if directie.length() > 0:
            self.status = 'walk'
            directie = directie.normalize()

            if keys[pygame.K_LSHIFT]:
                self.status = 'sprint'
                dt *= sprint_multiplier

            self.pos += directie * player_speed * dt
            self.rect.center = (round(self.pos.x), round(self.pos.y))

    def animare(self, dt):
        if self.status == 'idle':
            self.frame_index = 0 # idle
        elif self.status == 'walking':
            self.frame_index += self.animation_speed * dt
        else:
            self.frame_index += self.animation_speed * dt * sprint_multiplier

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