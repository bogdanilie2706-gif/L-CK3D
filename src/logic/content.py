"""Texte si configurari de puzzle-uri din data/puzzles.json si data/dialog.json."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import settings as cfg

_cache: dict[str, Any] = {}


def _read(name: str) -> dict[str, Any]:
    path = Path(cfg.DATA_DIR) / name
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data if isinstance(data, dict) else {}


def load_puzzles(force_reload: bool = False) -> dict[str, Any]:
    if force_reload or "puzzles" not in _cache:
        data = _read("puzzles.json")
        carti = data.get("carti", {})
        ids = {c["id"] for c in carti.get("carti", [])}
        for corecta in carti.get("corecte", []):
            if corecta not in ids:
                raise ValueError(f"puzzles.json: cartea corecta '{corecta}' nu exista in lista de carti")
        _cache["puzzles"] = data
    return _cache["puzzles"]


def load_dialog(force_reload: bool = False) -> dict[str, Any]:
    if force_reload or "dialog" not in _cache:
        _cache["dialog"] = _read("dialog.json")
    return _cache["dialog"]


def dialog_entry(key: str | None) -> dict[str, Any] | None:
    if not isinstance(key, str):
        return None
    entry = load_dialog().get(key)
    return entry if isinstance(entry, dict) else None


def dialog_pages(key_or_text: str) -> tuple[str | None, list[Any]]:
    """Cheie din dialog.json (titlu + pagini) sau un text simplu intr-o singura pagina.
    O pagina e un text sau {"text": ..., "imagine": "poza.png"} (poza din assets/ui/images)."""
    entry = dialog_entry(key_or_text)
    if entry:
        pages = entry.get("pagini")
        if isinstance(pages, list) and pages:
            return entry.get("titlu"), [p if isinstance(p, dict) else str(p) for p in pages]
        if isinstance(entry.get("text"), str):
            return entry.get("titlu"), [entry["text"]]
    return None, [key_or_text]
