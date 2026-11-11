import os
import pygame
from settings import *

# ---------- things you edit ----------
ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
BACKGROUND_FILE = "background.png"      # your menu background
BUTTON_FILES = {
    "start": "btn_start.png",           # your Start button picture
    "quit": "btn_quit.png",             # your Quit button picture
}
BUTTON_WIDTH = 130                     # buttons are scaled to this width (height keeps the ratio)
TITLE = "L?CK3D"                # set to None if your background already has a title
# --------------------------------------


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
        path = os.path.join(ASSETS_DIR, image_file)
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


class Interfata:
    def __init__(self):
        self.menu_active = True
        self.fade = 0.0
        self.cursor_hand = False

        self.title_font = pygame.font.SysFont("arial", 64, bold=True)
        self.background = self._load_background()

        cx = width // 2
        cy = height // 2

        self.buttons = [
        ImageButton("Start", BUTTON_FILES["start"], (cx, cy), "start"),
        ImageButton("Quit", BUTTON_FILES["quit"], (cx, cy + 110), "quit"),
        ]

    def _load_background(self):
        bg = pygame.Surface((width, height))
        path = os.path.join(ASSETS_DIR, BACKGROUND_FILE)
        if os.path.exists(path):
            img = pygame.image.load(path).convert()
            iw, ih = img.get_size()
            s = max(width / iw, height / ih)  # "cover" scaling, no stretching
            img = pygame.transform.smoothscale(img, (int(iw * s) + 1, int(ih * s) + 1))
            bg.blit(img, img.get_rect(center=(width // 2, height // 2)))
        else:
            bg.fill((20, 20, 35))

        # slight dark overlay so buttons/title stay readable
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 80))
        bg.blit(overlay, (0, 0))
        return bg

    def _set_cursor(self, hand):
        if hand != self.cursor_hand:
            self.cursor_hand = hand
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)

    def handle_event(self, event):
        """Returns "start", "quit" or None."""
        if not self.menu_active:
            # ESC during the game goes back to the menu
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.menu_active = True
                self.fade = 0.0
            return None

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for b in self.buttons:
                if b.rect.collidepoint(event.pos):
                    b.pressed = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            clicked = None
            for b in self.buttons:
                if b.pressed and b.rect.collidepoint(event.pos):
                    clicked = b.action
                b.pressed = False

            if clicked == "start":
                self.menu_active = False
                self._set_cursor(False)
            return clicked

        return None

    def update(self):
        if not self.menu_active:
            return
        self.fade = min(1.0, self.fade + 0.04)
        mouse = pygame.mouse.get_pos()
        for b in self.buttons:
            b.update(mouse)
        self._set_cursor(any(b.hovered for b in self.buttons))

    def draw(self, screen):
        if not self.menu_active:
            return

        screen.blit(self.background, (0, 0))

        if TITLE:
            shadow = self.title_font.render(TITLE, True, (0, 0, 0))
            text = self.title_font.render(TITLE, True, (255, 235, 180))
            pos = (width // 2, height // 4)
            screen.blit(shadow, shadow.get_rect(center=(pos[0] + 3, pos[1] + 3)))
            screen.blit(text, text.get_rect(center=pos))

        for b in self.buttons:
            b.draw(screen)

        # fade-in when the menu appears
        if self.fade < 1.0:
            veil = pygame.Surface((width, height))
            veil.set_alpha(int(255 * (1.0 - self.fade)))
            screen.blit(veil, (0, 0))