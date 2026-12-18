import math
import sys
from enum import Enum, auto

import pygame
from settings import *
from logic.game_state import GameState
from ui.menus import Interfata
from world.camera import Camera
from world.level import Level
from world.mechanics import Darkness
from world.player import Player


class Mode(Enum):
    MENU = auto()    # meniul principal
    PLAY = auto()    # jocul propriu-zis
    PAUSE = auto()


ZOOM_IN_KEYS = (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS)
ZOOM_OUT_KEYS = (pygame.K_MINUS, pygame.K_KP_MINUS)


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("L?CK3D")
        # setam window-ul
        self.fullscreen = FULLSCREEN
        self.screen = None
        self._set_display_mode()

        self.clock = pygame.time.Clock()
        self.running = True

        self.state = GameState()
        self.camera = Camera()
        self.level = None
        self.player = None
        self.world_surf = None

        self.debug = False
        self.debug_font = pygame.font.SysFont("arial", 11)

        # mesajul de la interactiuni, pana face gheorghe fereastra de inspectare
        self.message = None
        self.message_font = pygame.font.SysFont("arial", 20)
        self.hint_font = pygame.font.SysFont("arial", 10, bold=True)

        self.darkness = Darkness()
        self.world_time = 0 # secunde de joc, pt animatiile mici

        self.ui = Interfata()
        self.pause_overlay = self._make_pause_overlay()
        self.mode = Mode.MENU # menu game pause etc
        self.to_menu()

    def _set_display_mode(self):
        # fara SCALED ca sa nu se mareasca tot, marim lumea doar cu zoom ul
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        self._set_display_mode()
        self._on_resize()

    def _on_resize(self):
        self.screen = pygame.display.get_surface()
        size = self.screen.get_size()
        self.pause_overlay = self._make_pause_overlay()
        if self.level:
            self.camera.snap(self.player.rect.center, self.level.rect, size)

    # schimbam modul doar din functiile astea

    def new_game(self):
        # la fiecare joc nou pornim cu flaguri si inventar goale
        self.state = GameState()
        self.message = None
        self.load_level(self.state.current_room, START_SPAWN)
        self.mode = Mode.PLAY
        self.ui.menu_active = False

    def load_level(self, map_name, spawn_name):
        self.level = Level(map_name)
        if self.player is None:
            self.player = Player()
        self.player.place(self.level.spawn(spawn_name))
        self.camera.snap(self.player.rect.center, self.level.rect, self.screen.get_size())

    def to_menu(self):
        self.mode = Mode.MENU
        self.ui.menu_active = True
        self.ui.fade = 0.0

    def pause(self):
        if self.mode == Mode.PLAY:
            self.mode = Mode.PAUSE

    def resume(self):
        if self.mode == Mode.PAUSE:
            self.mode = Mode.PLAY

    def quit(self):
        self.running = False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()
                continue

            # p si resize merg in orice mod
            if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                self.toggle_fullscreen()
                continue
            if event.type == pygame.WINDOWSIZECHANGED:
                self._on_resize()
                continue

            if self.mode == Mode.MENU:
                action = self.ui.handle_event(event)
                if action == "start":
                    self.new_game()
                elif action == "quit":
                    self.quit()

            elif self.mode == Mode.PLAY:
                self._handle_play_event(event)

            elif self.mode == Mode.PAUSE:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.resume()
                    elif event.key == pygame.K_m:
                        self.to_menu()

    def _handle_play_event(self, event):
        # cat e deschis mesajul doar il inchidem
        if self.message:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_e, pygame.K_ESCAPE, pygame.K_SPACE, pygame.K_RETURN):
                self.message = None
            return

        # zoom pe ctrl + rotita, pinch ul de pe touchpad vine tot ca ctrl + rotita
        if event.type == pygame.MOUSEWHEEL and pygame.key.get_mods() & pygame.KMOD_CTRL:
            self.camera.zoom_by(ZOOM_STEP ** event.precise_y)
        elif event.type == pygame.MULTIGESTURE and event.num_fingers == 2:
            self.camera.zoom_by(1 + event.pinched * 2)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.pause()
            elif event.key in ZOOM_IN_KEYS:
                self.camera.zoom_by(ZOOM_STEP)
            elif event.key in ZOOM_OUT_KEYS:
                self.camera.zoom_by(1 / ZOOM_STEP)
            elif event.key == pygame.K_F3:
                self.debug = not self.debug
            elif event.key == pygame.K_e:
                obiect = self.level.interactable_in_front(self.player, self.state)
                if obiect:
                    self.message = obiect.interact(self.state)

    def update(self, dt):
        self.ui.update()                 # animatii meniu, hover, cursor
        if self.mode == Mode.PLAY:      # playerul se misca doar in joc
            self.world_time += dt
            if not self.message:
                self.player.update(dt, self.level.active_colliders(self.state))
            self.level.update(dt, self.state)
            self.camera.update(dt, self.player.rect.center, self.level.rect, self.screen.get_size())

    def draw(self):
        if self.mode == Mode.MENU:
            self.ui.draw(self.screen)
        else:
            self._draw_world()
            if self.mode == Mode.PAUSE:
                self.screen.blit(self.pause_overlay, (0, 0))
        pygame.display.flip()

    def _draw_world(self):
        # desenam lumea pe o suprafata mai mica si dupa o marim la ecran, asa facem zoom ul
        sw, sh = self.screen.get_size()
        vw, vh = self.camera.view_size((sw, sh))
        size = (math.ceil(vw), math.ceil(vh))
        if self.world_surf is None or self.world_surf.get_size() != size:
            self.world_surf = pygame.Surface(size)

        offset = self.camera.offset((sw, sh))
        self.world_surf.fill((10, 10, 14))
        self.level.draw_below(self.world_surf, offset)
        self.level.draw_sorted(self.world_surf, offset, self.state, self.player)
        if SPARKLES:
            self.level.draw_sparkles(self.world_surf, offset, self.state, self.world_time)
        self.level.draw_above(self.world_surf, offset)
        self.level.draw_hidden(self.world_surf, offset)
        if self.level.is_dark(self.state):
            centru = (self.player.rect.centerx - offset[0], self.player.rect.centery - offset[1])
            self.darkness.draw(self.world_surf, centru)
        if not self.message:
            self._draw_hint(offset)
        if self.debug:
            self._draw_debug(offset)

        # scale si nu smoothscale ca sa ramana pixel art ul clar
        pygame.transform.scale(self.world_surf, (sw, sh), self.screen)
        if self.message:
            self._draw_message()

    def _draw_hint(self, offset):
        # un E mic deasupra obiectului din fata playerului
        obiect = self.level.interactable_in_front(self.player, self.state)
        if not obiect:
            return
        litera = self.hint_font.render("E", True, (40, 30, 20))
        box = litera.get_rect().inflate(6, 2)
        salt = round(math.sin(self.world_time * 4) * 2) # urca si coboara putin
        box.midbottom = (obiect.rect.centerx - offset[0], obiect.rect.top - offset[1] - 5 + salt)
        pygame.draw.rect(self.world_surf, (245, 235, 210), box, border_radius=3)
        self.world_surf.blit(litera, litera.get_rect(center=box.center))

    def _draw_message(self):
        # caseta simpla jos pe ecran, temporara
        sw, sh = self.screen.get_size()
        box = pygame.Rect(0, 0, min(sw - 40, 700), 110)
        box.midbottom = (sw // 2, sh - 20)
        pygame.draw.rect(self.screen, (25, 20, 18), box, border_radius=8)
        pygame.draw.rect(self.screen, (200, 170, 110), box, 2, border_radius=8)

        # impartim textul pe randuri dupa latimea casetei
        randuri, rand = [], ""
        for cuvant in self.message.split():
            incercare = f"{rand} {cuvant}".strip()
            if self.message_font.size(incercare)[0] > box.width - 30:
                randuri.append(rand)
                rand = cuvant
            else:
                rand = incercare
        randuri.append(rand)

        y = box.top + 15
        for r in randuri[:3]:
            self.screen.blit(self.message_font.render(r, True, (240, 230, 210)), (box.left + 15, y))
            y += 26
        hint = self.debug_font.render("E pentru a inchide", True, (160, 150, 130))
        self.screen.blit(hint, hint.get_rect(bottomright=(box.right - 10, box.bottom - 6)))

    def _draw_debug(self, offset):
        ox, oy = offset
        self.level.draw_debug(self.world_surf, offset, self.debug_font, self.state)
        pygame.draw.rect(self.world_surf, (255, 220, 60), self.player.rect.move(-ox, -oy), 1)
        pygame.draw.rect(self.world_surf, (255, 60, 60), self.player.hitbox.move(-ox, -oy), 1)

    def _make_pause_overlay(self):
        # meniu de pauza temporar
        w, h = self.screen.get_size()
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        big = pygame.font.SysFont("arial", 56, bold=True)
        small = pygame.font.SysFont("arial", 22)
        title = big.render("PAUZĂ", True, (255, 235, 180))
        hint = small.render("ESC continuă   M meniul principal", True, (220, 220, 220))
        overlay.blit(title, title.get_rect(center=(w // 2, h // 2 - 20)))
        overlay.blit(hint, hint.get_rect(center=(w // 2, h // 2 + 35)))
        return overlay

    def run(self):
        # bucla infinita pt joc
        while self.running:
            dt = min(self.clock.tick(fps) / 1000.0, MAX_DT)
            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
