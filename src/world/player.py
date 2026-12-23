import pygame
from settings import *

COLOANE = 7 # coloana 0 e idle, restul sunt pt mers
RANDURI = ['down', 'up', 'left', 'right']
FACING = {
    'down': pygame.math.Vector2(0, 1),
    'up': pygame.math.Vector2(0, -1),
    'left': pygame.math.Vector2(-1, 0),
    'right': pygame.math.Vector2(1, 0),
}


class Player:
    def __init__(self, spawn=None):
        self.sheet = pygame.image.load(SPRITES_DIR / 'player_spritesheet.png').convert_alpha()
        # luam marimea unui cadru din sheet ca sa nu o mai schimbam de mana
        self.player_frame_width = self.sheet.get_width() // COLOANE
        self.player_frame_height = self.sheet.get_height() // len(RANDURI)

        self.animations = {directie: [] for directie in RANDURI}
        self.incarca_cadre()

        self.direction = 'down'
        self.status = 'idle'
        self.frame_index = 0
        self.animation_speed = 8

        self.image = self.animations[self.direction][0]
        self.rect = self.image.get_rect()

        # hitbox doar la picioare ca sa poata trece prin spatele mobilei
        self.hitbox = pygame.FRect(0, 0, *PLAYER_HITBOX)
        if spawn is None:
            spawn = (width // 2, height // 2 + PLAYER_HEIGHT // 2)
        self.place(spawn)

    @property
    def facing(self):
        # o sa ne trebuiasca la interactiuni cu E
        return FACING[self.direction]

    def place(self, feet_pos):
        self.hitbox.midbottom = feet_pos
        self._sync_rect()

    def _sync_rect(self):
        self.rect.midbottom = (round(self.hitbox.centerx), round(self.hitbox.bottom))

    def incarca_cadre(self):
        for rand_idx, directie in enumerate(RANDURI):
            for coloana in range(COLOANE):
                x = coloana * self.player_frame_width
                y = rand_idx * self.player_frame_height

                # facem o suprafata goala si perfect transparenta (srcalpha)
                cadru = pygame.Surface((self.player_frame_width, self.player_frame_height), pygame.SRCALPHA)

                # decupam bucata din sheet si o lipim pe suprafata goala
                cadru.blit(self.sheet, (0, 0), (x, y, self.player_frame_width, self.player_frame_height))

                # il micsoram la inaltimea din settings si pastram proportiile
                latime = round(self.player_frame_width * PLAYER_HEIGHT / self.player_frame_height)
                cadru = pygame.transform.smoothscale(cadru, (latime, PLAYER_HEIGHT))

                self.animations[directie].append(cadru)

    def input(self, keys):
        # verifica ce taste s-au apasat
        directie = pygame.math.Vector2(0, 0)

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
            directie = directie.normalize()
            self.status = 'sprint' if keys[pygame.K_LSHIFT] else 'walk'
        else:
            self.status = 'idle'
        return directie

    def move(self, directie, dt, colliders):
        viteza = player_speed * (sprint_multiplier if self.status == 'sprint' else 1)
        miscare = directie * viteza * dt

        # mai intai pe x si dupa pe y ca sa alunece pe langa pereti
        self.hitbox.x += miscare.x
        for r in colliders:
            if self.hitbox.colliderect(r):
                if miscare.x > 0:
                    self.hitbox.right = r.left
                elif miscare.x < 0:
                    self.hitbox.left = r.right

        self.hitbox.y += miscare.y
        for r in colliders:
            if self.hitbox.colliderect(r):
                if miscare.y > 0:
                    self.hitbox.bottom = r.top
                elif miscare.y < 0:
                    self.hitbox.top = r.bottom

        self._sync_rect()

    def animare(self, dt):
        if self.status == 'idle':
            self.frame_index = 0 # idle
        else:
            viteza = self.animation_speed * (sprint_multiplier if self.status == 'sprint' else 1)
            if self.frame_index < 1:
                self.frame_index = 1 # mersul incepe de la 1 nu de la idle
            self.frame_index += viteza * dt
            if self.frame_index >= COLOANE:
                self.frame_index = 1 + (self.frame_index - 1) % (COLOANE - 1)

        # facem update la imaginea afisata
        self.image = self.animations[self.direction][int(self.frame_index)]

    def update(self, dt, colliders=()):
        keys = pygame.key.get_pressed()
        directie = self.input(keys)
        self.move(directie, dt, colliders)
        self.animare(dt)

    def draw(self, surface, offset=(0, 0)):
        surface.blit(self.image, self.rect.move(-offset[0], -offset[1]))
