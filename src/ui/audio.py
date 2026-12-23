"""Sunetul radioului: colindele (fisiere audio) si zgomotul de statica. Fara placa de sunet nu face nimic."""
from __future__ import annotations

import random
from array import array
from pathlib import Path

import pygame

import settings as cfg

AUDIO_DIR = Path(cfg.ASSETS_DIR) / "audio"


def mixer_ready() -> bool:
    try:
        if pygame.mixer.get_init():
            return True
        pygame.mixer.init()
        return bool(pygame.mixer.get_init())
    except pygame.error:
        return False


class RadioAudio:
    def __init__(self, audio_dir: Path | None = None) -> None:
        self.dir = Path(audio_dir) if audio_dir else AUDIO_DIR
        self.playing: str | None = None
        self._static: pygame.mixer.Sound | None = None

    def _make_static(self) -> pygame.mixer.Sound | None:
        init = pygame.mixer.get_init()
        if not init or init[1] != -16:
            return None
        freq, _, channels = init
        n = int(freq * 0.3) * channels
        samples = array("h", (random.randint(-5000, 5000) for _ in range(n)))
        return pygame.mixer.Sound(buffer=samples.tobytes())

    def static_burst(self) -> None:
        """Putin zgomot cand se schimba frecventa."""
        if not mixer_ready():
            return
        try:
            if self._static is None:
                self._static = self._make_static()
            if self._static is not None:
                self._static.set_volume(0.3)
                self._static.play()
        except pygame.error:
            pass

    def play(self, name: str | None) -> bool:
        """Porneste colindul 'name' din assets/audio, in bucla. False daca lipseste fisierul sau nu avem sunet."""
        self.stop()
        if not name or not mixer_ready():
            return False
        path = self.dir / name
        if not path.is_file():
            return False
        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.play(-1)
        except pygame.error:
            return False
        self.playing = name
        return True

    def ensure(self, name: str | None) -> bool:
        """Ca play(), dar daca acelasi colind canta deja nu-l reporneste (la redeschiderea panoului)."""
        if name and name == self.playing and mixer_ready() and pygame.mixer.music.get_busy():
            return True
        return self.play(name)

    def pause(self) -> None:
        if self.playing and mixer_ready():
            pygame.mixer.music.pause()

    def resume(self) -> None:
        if self.playing and mixer_ready():
            pygame.mixer.music.unpause()
    def stop(self) -> None:
        self.playing = None
        try:
            if pygame.mixer.get_init():
                pygame.mixer.music.stop()
        except pygame.error:
            pass
