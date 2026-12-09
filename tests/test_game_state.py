from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for p in (str(ROOT), str(SRC)):
    if p not in sys.path:
        sys.path.insert(0, p)

from logic.game_state import GameState


def test_flags_and_conditions() -> None:
    st = GameState()
    events: list[tuple[str, bool]] = []
    st.on_flag_change(lambda name, active: events.append((name, active)))

    assert st.check(None) is True
    assert st.check("") is True
    assert st.check("flag:usa_deschisa") is False
    assert st.check("!flag:usa_deschisa") is True

    st.set_flag("usa_deschisa")
    assert st.has_flag("usa_deschisa") is True
    assert events == [("usa_deschisa", True)]

    st.inventory.add("cheie_mica")
    assert st.check("item:cheie_mica,flag:usa_deschisa") is True
    assert st.check("item:cheie_mica,!flag:usa_deschisa") is False

    st.clear_flag("usa_deschisa")
    assert events[-1] == ("usa_deschisa", False)

    try:
        st.check("necunoscut:ceva")
        assert False, "Ar fi trebuit sa arunce ValueError"
    except ValueError:
        pass


def test_serialization_roundtrip() -> None:
    st = GameState()
    st.current_room = "camera_2"
    st.play_time = 123.5
    st.set_flag("lumina_aprinsa")
    st.inventory.add("lanterna")
    st.inventory.select(0)

    restored = GameState.from_dict(st.to_dict())
    assert restored.current_room == "camera_2"
    assert restored.play_time == 123.5
    assert restored.has_flag("lumina_aprinsa") is True
    assert restored.inventory.selected() == "lanterna"


if __name__ == "__main__":
    test_flags_and_conditions()
    test_serialization_roundtrip()
    print("OK: test_game_state.py")