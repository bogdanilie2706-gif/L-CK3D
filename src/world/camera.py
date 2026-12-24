import pygame
from settings import *


class Camera:
    # daca harta e mai mica decat ecranul sta centrata, altfel merge dupa player
    # dar nu iese niciodata din harta
    def __init__(self):
        self.center = pygame.Vector2(0, 0) # punctul din lume care e in mijlocul ecranului
        self.zoom = ZOOM_DEFAULT
        self.target = pygame.Vector2(0, 0) # pozitia exacta a playerului, cu zecimale
        self.goal = pygame.Vector2(0, 0)   # unde vrea sa ajunga camera, fara sa iasa din harta

    def zoom_by(self, factor):
        self.zoom = max(ZOOM_MIN, min(ZOOM_MAX, self.zoom * factor))

    def view_size(self, screen_size):
        # cat din lume se vede pe ecran la zoom ul curent
        return screen_size[0] / self.zoom, screen_size[1] / self.zoom

    def _target(self, target, world_rect, screen_size):
        vw, vh = self.view_size(screen_size)
        x, y = target
        if world_rect.width <= vw:
            x = world_rect.centerx
        else:
            x = max(world_rect.left + vw / 2, min(world_rect.right - vw / 2, x))
        if world_rect.height <= vh:
            y = world_rect.centery
        else:
            y = max(world_rect.top + vh / 2, min(world_rect.bottom - vh / 2, y))
        return pygame.Vector2(x, y)

    def update(self, dt, target, world_rect, screen_size):
        self.target = pygame.Vector2(target)
        self.goal = self._target(target, world_rect, screen_size)
        self.center += (self.goal - self.center) * min(1.0, CAMERA_SMOOTH * dt)

    def snap(self, target, world_rect, screen_size):
        self.target = pygame.Vector2(target)
        self.goal = self._target(target, world_rect, screen_size)
        self.center = pygame.Vector2(self.goal)

    def offset(self, screen_size):
        # rotunjim ca sa nu tremure sprite urile
        vw, vh = self.view_size(screen_size)
        x = self._round_axis(self.center.x - vw / 2, self.target.x, self.goal.x)
        y = self._round_axis(self.center.y - vh / 2, self.target.y, self.goal.y)
        return x, y

    def _round_axis(self, start, target, goal):
        # la marginea hartii camera sta pe loc, deci rotunjim normal
        if goal != target:
            return round(start)
        # altfel rotunjim distanta pana la player, asa se misca amandoi in acelasi timp
        return round(target) - round(target - start)

    def screen_to_world(self, pos, screen_size):
        # o sa ne trebuiasca pt click pe obiecte
        ox, oy = self.offset(screen_size)
        return ox + pos[0] / self.zoom, oy + pos[1] / self.zoom
