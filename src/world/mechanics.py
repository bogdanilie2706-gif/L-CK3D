import pygame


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
