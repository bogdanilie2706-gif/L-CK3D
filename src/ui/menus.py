import os
import pygame
from settings import *
from ui.widgets import LegacyImageButton

BACKGROUND_FILE = "background.png"
BUTTON_FILES = {
    "start": "btn_start.png",
    "quit": "btn_quit.png",
}
TITLE = "L?CK3D"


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
        LegacyImageButton("Start", BUTTON_FILES["start"], (cx, cy), "start"),
        LegacyImageButton("Quit", BUTTON_FILES["quit"], (cx, cy + 110), "quit"),
        ]

    def _load_background(self):
        bg = pygame.Surface((width, height))
        path = os.path.join(UI_DIR, BACKGROUND_FILE)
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