import math
import pygame

SPARKLE_EVERY = 2.5 # la cate secunde sclipeste un obiect
SPARKLE_TIME = 0.6 # cat tine o sclipire


def draw_sparkle(surface, pozitie, offset, timp):
    # o stea mica in 4 colturi care creste si dispare
    # pornim de la pozitie ca sa nu sclipeasca toate obiectele deodata
    t = (timp + pozitie[0] * 0.37 + pozitie[1] * 0.11) % SPARKLE_EVERY
    if t > SPARKLE_TIME:
        return
    marime = round(5 * math.sin(math.pi * t / SPARKLE_TIME))
    if marime < 1:
        return
    x, y = pozitie[0] - offset[0], pozitie[1] - offset[1]
    culoare = (255, 245, 190)
    pygame.draw.line(surface, culoare, (x - marime, y), (x + marime, y))
    pygame.draw.line(surface, culoare, (x, y - marime), (x, y + marime))
    pygame.draw.rect(surface, (255, 255, 255), (x - 1, y - 1, 3, 3))


class HiddenZone:
    # o camera acoperita cat timp e adevarata conditia, dupa dispare treptat
    # acoperis e imaginea intregii harti cu ce se vede in locul camerei, fara ea e negru
    def __init__(self, rect, conditie, timp=0.6, acoperis=None):
        self.rect = rect
        self.conditie = conditie
        self.viteza = 255 / timp
        self.alpha = None # il aflam la primul update, ca sa nu se vada animatia cand intri in harta
        self.surf = pygame.Surface(rect.size)
        if acoperis:
            self.surf.blit(acoperis, (0, 0), rect)

    def update(self, dt, state):
        tinta = 255 if state.check(self.conditie) else 0
        if self.alpha is None:
            self.alpha = tinta
        elif self.alpha < tinta:
            self.alpha = min(tinta, self.alpha + self.viteza * dt)
        else:
            self.alpha = max(tinta, self.alpha - self.viteza * dt)

    def draw(self, surface, offset):
        if self.alpha:
            self.surf.set_alpha(int(self.alpha))
            surface.blit(self.surf, self.rect.move(-offset[0], -offset[1]))


class Darkness:
    # intunericul din camere, se vede doar un cerc in jurul playerului
    def __init__(self, radius=90, alpha=240):
        self.alpha = alpha
        self.light = self._make_light(radius)
        self.surf = None

    def _make_light(self, radius):
        # cerc transparent in mijloc care se intuneca spre margini
        size = radius * 2
        light = pygame.Surface((size, size), pygame.SRCALPHA)
        light.fill((0, 0, 0, self.alpha))
        for r in range(radius, 0, -2):
            a = int(self.alpha * (r / radius) ** 2)
            pygame.draw.circle(light, (0, 0, 0, a), (radius, radius), r)
        return light

    def draw(self, surface, center):
        if self.surf is None or self.surf.get_size() != surface.get_size():
            self.surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        self.surf.fill((0, 0, 0, self.alpha))
        # MIN pastreaza transparenta cercului peste intuneric
        self.surf.blit(self.light, self.light.get_rect(center=center), special_flags=pygame.BLEND_RGBA_MIN)
        surface.blit(self.surf, (0, 0))
