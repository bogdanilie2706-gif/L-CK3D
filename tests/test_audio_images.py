"""Radioul reda colindele din fisiere audio, iar panourile pot avea poze puse de noi."""
import tempfile
import wave
from pathlib import Path

import conftest  # noqa: F401

import pygame

import settings as cfg
from logic.game_state import GameState
from ui import images
from ui.audio import RadioAudio, mixer_ready
from ui.dialog import DialogBox
from ui.puzzles_ui import CodeLockPuzzle, RadioPuzzle

FRECVENTE = [
    {"id": "standard", "frecventa": "88.5", "text_fara_audio": "Doar statica."},
    {"id": "colind_reni", "frecventa": "101.2", "audio": "colinde/test.wav", "text_fara_audio": "versuri"},
]


def _wav(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(22050)
        w.writeframes(b"\x00\x10" * 22050)


def _png(path: Path, size=(40, 20)) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pygame.image.save(pygame.Surface(size), str(path))


def test_colindul_porneste_din_fisier_si_se_opreste():
    pygame.init()
    with tempfile.TemporaryDirectory() as d:
        _wav(Path(d) / "colinde/test.wav")
        audio = RadioAudio(Path(d))
        assert audio.play("colinde/lipsa.wav") is False
        if not mixer_ready():
            return  # fara placa de sunet nu se poate reda nimic
        assert audio.play("colinde/test.wav") is True and pygame.mixer.music.get_busy()
        audio.stop()
        assert not pygame.mixer.music.get_busy() and audio.playing is None


def test_radioul_porneste_cate_un_colind_pe_frecventa_si_nu_arata_versuri_cand_se_aude():
    pygame.init()
    with tempfile.TemporaryDirectory() as d:
        _wav(Path(d) / "colinde/test.wav")
        state = GameState()
        radio = RadioPuzzle((800, 600), state, FRECVENTE, audio=RadioAudio(Path(d)))
        assert radio.sound_ok is False  # pe 88.5 nu e niciun fisier
        radio.step(1)
        assert state.has_flag("radio_colind_reni") and state.has_flag("colind_reni_auzit")
        assert radio.sound_ok == mixer_ready()
        radio.step(1)
        assert not state.has_flag("radio_colind_reni")
        radio.close()
        assert not radio.active and not pygame.mixer.music.get_busy() if mixer_ready() else True


def test_fara_fisier_audio_se_vede_textul_de_rezerva():
    pygame.init()
    surf = pygame.Surface((800, 600))
    radio = RadioPuzzle((800, 600), GameState(), FRECVENTE, audio=RadioAudio(Path(tempfile.mkdtemp())))
    radio.step(1)
    assert radio.sound_ok is False
    radio.draw(surf)  # deseneaza textul "fara sunet" fara erori


def test_poza_pusa_in_assets_ui_images_apare_in_panouri():
    pygame.init()
    pygame.display.set_mode((800, 600))
    vechi = cfg.UI_DIR
    with tempfile.TemporaryDirectory() as d:
        try:
            cfg.UI_DIR = Path(d)
            images._cache.clear()
            _png(Path(d) / "images/poza_test.png")
            fara = CodeLockPuzzle((800, 600), "1234")
            cu = CodeLockPuzzle((800, 600), "1234", imagine="poza_test.png")
            assert fara.image is None and cu.image is not None
            assert cu.rect.width == fara.rect.width + 210  # coloana cu poza
            cu.draw(pygame.display.get_surface())
            assert images.load_ui_image("nu_exista.png", (50, 50)) is None

            box = DialogBox((800, 600))
            box.open([{"text": "Cu poza", "imagine": "poza_test.png"}, "Fara poza"])
            box.draw(pygame.display.get_surface())
            box.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e))
            box.draw(pygame.display.get_surface())
            assert box.pages == ["Cu poza", "Fara poza"]
        finally:
            cfg.UI_DIR = vechi
            images._cache.clear()


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for name, fn in tests:
        fn()
        print("ok  ", name)
    print(f"{len(tests)} teste trecute")
