from __future__ import annotations

import json
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from ai_fashion_stylist.models import (
    OutfitHistoryEntry,
    UserPreferences,
    WardrobeItem,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


class StorageError(RuntimeError):
    pass


def read_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        msg = f"Missing data file: {path}"
        raise StorageError(msg) from exc
    except json.JSONDecodeError as exc:
        msg = f"Invalid JSON in {path}: {exc.msg}"
        raise StorageError(msg) from exc


def load_wardrobe(data_dir: Path = DATA_DIR) -> list[WardrobeItem]:
    try:
        return TypeAdapter(list[WardrobeItem]).validate_python(read_json(data_dir / "wardrobe.json"))
    except ValidationError as exc:
        msg = f"Invalid wardrobe data: {exc}"
        raise StorageError(msg) from exc


def load_preferences(data_dir: Path = DATA_DIR) -> UserPreferences:
    try:
        return UserPreferences.model_validate(read_json(data_dir / "preferences.json"))
    except ValidationError as exc:
        msg = f"Invalid preferences data: {exc}"
        raise StorageError(msg) from exc


def load_history(data_dir: Path = DATA_DIR) -> list[OutfitHistoryEntry]:
    path = data_dir / "outfit_history.json"
    if not path.exists():
        return []
    try:
        return TypeAdapter(list[OutfitHistoryEntry]).validate_python(read_json(path))
    except ValidationError as exc:
        msg = f"Invalid outfit history data: {exc}"
        raise StorageError(msg) from exc


def save_history(entries: list[OutfitHistoryEntry], data_dir: Path = DATA_DIR) -> None:
    data_dir.mkdir(parents=True, exist_ok=True)
    payload = [entry.model_dump(mode="json") for entry in entries]
    (data_dir / "outfit_history.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
