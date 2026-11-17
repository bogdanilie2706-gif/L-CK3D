import os
import pygame
from settings import *

# latimea la care se scaleaza butoanele (inaltimea isi pastreaza proportia)
BUTTON_WIDTH = 130


class ImageButton:
    def __init__(self, label, image_file, center, action):
        self.action = action
        self.base = self._load(label, image_file)
        self.rect = self.base.get_rect(center=center)

        # brighter copy, faded in on hover
        self.bright = self.base.copy()
        self.bright.fill((60, 60, 60, 0), special_flags=pygame.BLEND_RGB_ADD)

        self.hover = 0.0     # 0..1, animated
        self.press = 0.0     # 0..1, animated
        self.hovered = False
        self.pressed = False

    def _load(self, label, image_file):
        path = os.path.join(UI_DIR, image_file)
        if os.path.exists(path):
            img = pygame.image.load(path).convert_alpha()
            h = int(img.get_height() * BUTTON_WIDTH / img.get_width())
            return pygame.transform.smoothscale(img, (BUTTON_WIDTH, h))

        # fallback if the picture is missing: simple rounded button with text
        surf = pygame.Surface((BUTTON_WIDTH, 80), pygame.SRCALPHA)
        pygame.draw.rect(surf, (40, 40, 70), surf.get_rect(), border_radius=18)
        pygame.draw.rect(surf, (120, 120, 200), surf.get_rect(), width=3, border_radius=18)
        font = pygame.font.SysFont("arial", 34, bold=True)
        text = font.render(label, True, (240, 240, 240))
        surf.blit(text, text.get_rect(center=surf.get_rect().center))
        return surf

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)
        # smooth animation towards the target
        self.hover += ((1.0 if self.hovered else 0.0) - self.hover) * 0.2
        target_press = 1.0 if (self.pressed and self.hovered) else 0.0
        self.press += (target_press - self.press) * 0.35

    def draw(self, screen):
        scale = 1.0 + 0.12 * self.hover - 0.08 * self.press
        w = int(self.base.get_width() * scale)
        h = int(self.base.get_height() * scale)
        center = (self.rect.centerx, self.rect.centery - 6 * self.hover)  # small lift

        # soft golden glow behind the button
        if self.hover > 0.02:
            glow = pygame.Surface((w + 100, h + 100), pygame.SRCALPHA)
            steps = 10
            for i in range(steps):  # biggest and faintest first
                r = pygame.Rect(0, 0, w + (steps - i) * 8, h + (steps - i) * 8)
                r.center = glow.get_rect().center
                alpha = int(((i + 1) / steps) * 60 * self.hover)
                pygame.draw.rect(glow, (255, 200, 80, alpha), r, border_radius=20 + (steps - i) * 3)
            screen.blit(glow, glow.get_rect(center=center))

        img = pygame.transform.smoothscale(self.base, (w, h))
        screen.blit(img, img.get_rect(center=center))

        # brighten on hover
        if self.hover > 0.02:
            b = pygame.transform.smoothscale(self.bright, (w, h))
            b.set_alpha(int(255 * self.hover))
            screen.blit(b, b.get_rect(center=center))
