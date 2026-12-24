import math
import sys
from enum import Enum, auto

import pygame
from settings import *
from logic.game_state import GameState
from logic.interactions import interact
from logic.notes import build_notes
from ui.menus import Interfata, UI
from world.camera import Camera
from world.level import Level
from world.mechanics import Darkness
from world.player import Player


class Mode(Enum):
    MENU = auto()    # meniul principal
    PLAY = auto()    # jocul propriu-zis
    PAUSE = auto()
    END = auto()     # dupa ce detectivul striga numele vinovatului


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

        self.hint_font = pygame.font.SysFont("arial", 10, bold=True)
        self.help_font = pygame.font.SysFont("arial", 13)
        self.play_ui = None # hotbar, inspectare, dialoguri si puzzle uri, se face la new_game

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
        if self.play_ui:
            self.play_ui.resize(size)
        if self.level:
            self.camera.snap(self._camera_target(), self.level.rect, size)

    # schimbam modul doar din functiile astea

    def new_game(self):
        # la fiecare joc nou pornim cu flaguri si inventar goale
        self.state = GameState()
        self._stop_radio()
        self.play_ui = UI(self.state, screen_size=self.screen.get_size())
        self.load_level(self.state.current_room, START_SPAWN)
        self.mode = Mode.PLAY
        self.ui.menu_active = False
        self.play_ui.show_dialog("intro")  # cutscene ul de inceput, aici se da cifrul

    def finish_game(self):
        # usa de la 13: detectivul a strigat numele, jocul se termina
        self._stop_radio()
        self.mode = Mode.END

    def load_level(self, map_name, spawn_name):
        self.level = Level(map_name)
        if self.player is None:
            self.player = Player()
        self.player.place(self.level.spawn(spawn_name))
        self.camera.snap(self._camera_target(), self.level.rect, self.screen.get_size())

    def _camera_target(self):
        # mijlocul playerului luat din hitbox, rect ul e deja rotunjit
        return self.player.hitbox.centerx, self.player.hitbox.bottom - self.player.rect.height / 2

    def _stop_radio(self):
        if self.play_ui:
            self.play_ui.shutdown()
    def to_menu(self):
        self._stop_radio()
        self.mode = Mode.MENU
        self.ui.menu_active = True
        self.ui.fade = 0.0

    def pause(self):
        if self.mode == Mode.PLAY:
            self.mode = Mode.PAUSE
            self.play_ui.pause_audio()

    def resume(self):
        if self.mode == Mode.PAUSE:
            self.mode = Mode.PLAY
            self.play_ui.resume_audio()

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

            elif self.mode == Mode.END:
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE, pygame.K_SPACE):
                    self.to_menu()

    def _handle_play_event(self, event):
        # zoom pe ctrl + rotita (inaintea hotbar ului, care foloseste rotita pt selectie)
        if event.type == pygame.MOUSEWHEEL and pygame.key.get_mods() & pygame.KMOD_CTRL and not self.play_ui.is_blocking():
            self.camera.zoom_by(ZOOM_STEP ** event.precise_y)
            return

        # dialogurile, inspectarea, puzzle urile si hotbar ul iau primele evenimentele
        if self.play_ui.handle_event(event):
            return

        # pinch ul de pe touchpad vine tot ca ctrl + rotita
        if event.type == pygame.MULTIGESTURE and event.num_fingers == 2:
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
            elif event.key == pygame.K_j:
                self._open_notes()
            elif event.key == pygame.K_e:
                obiect = self.level.interactable_in_front(self.player, self.state)
                if obiect:
                    interact(obiect, self.state, self.play_ui, on_end=self.finish_game)

    def _open_notes(self):
        pagini = build_notes(self.state)
        self.play_ui.dialog.open(pagini, title="Notițele detectivului")

    def update(self, dt):
        self.ui.update()                 # animatii meniu, hover, cursor
        if self.mode == Mode.PLAY:      # playerul se misca doar in joc
            self.world_time += dt
            self.play_ui.update(dt)
            if not self.play_ui.is_blocking():
                self.player.update(dt, self.level.active_colliders(self.state))
            self.level.update(dt, self.state)
            self.camera.update(dt, self._camera_target(), self.level.rect, self.screen.get_size())

    def draw(self):
        if self.mode == Mode.MENU:
            self.ui.draw(self.screen)
        elif self.mode == Mode.END:
            self._draw_end()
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
        if not self.play_ui.is_blocking():
            self._draw_hint(offset)
        if self.debug:
            self._draw_debug(offset)

        # scale si nu smoothscale ca sa ramana pixel art ul clar
        pygame.transform.scale(self.world_surf, (sw, sh), self.screen)
        self.play_ui.draw(self.screen)
        self._draw_controls_help()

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

    def _draw_controls_help(self):
        # un rand mic cu tastele, sus in stanga
        text = "E interacționează · 1-8 inventar · I inspectează · J notițe · ESC pauză"
        surf = self.help_font.render(text, True, (235, 228, 210))
        shadow = self.help_font.render(text, True, (0, 0, 0))
        self.screen.blit(shadow, (11, 9))
        self.screen.blit(surf, (10, 8))

    def _draw_end(self):
        sw, sh = self.screen.get_size()
        self.screen.fill((8, 8, 14))
        big = pygame.font.SysFont("arial", 54, bold=True)
        mid = pygame.font.SysFont("arial", 24)
        small = pygame.font.SysFont("arial", 18)
        titlu = big.render("Cazul rezolvat", True, (255, 235, 180))
        nume = mid.render("Vinovatul: Jingle the Elf", True, (240, 230, 210))
        hint = small.render("ENTER - meniul principal", True, (170, 160, 140))
        self.screen.blit(titlu, titlu.get_rect(center=(sw // 2, sh // 2 - 50)))
        self.screen.blit(nume, nume.get_rect(center=(sw // 2, sh // 2 + 10)))
        self.screen.blit(hint, hint.get_rect(center=(sw // 2, sh // 2 + 70)))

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
