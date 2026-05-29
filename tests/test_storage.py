from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from ai_fashion_stylist.storage import StorageError, load_preferences, load_wardrobe

if TYPE_CHECKING:
    from pathlib import Path


def test_load_wardrobe_validates_sample_file(tmp_path: Path) -> None:
    (tmp_path / "wardrobe.json").write_text(
        json.dumps(
            [
                {
                    "id": "top_black_tshirt",
                    "name": "Black T-shirt",
                    "category": "top",
                    "colors": ["black"],
                    "warmth": 1,
                    "formality": 1,
                    "tags": ["casual"],
                }
            ]
        ),
        encoding="utf-8",
    )

    items = load_wardrobe(tmp_path)

    assert items[0].id == "top_black_tshirt"


def test_load_wardrobe_reports_invalid_fields(tmp_path: Path) -> None:
    (tmp_path / "wardrobe.json").write_text(json.dumps([{"id": "missing-fields"}]), encoding="utf-8")

    with pytest.raises(StorageError, match="Invalid wardrobe data"):
        load_wardrobe(tmp_path)


def test_load_preferences_validates_file(tmp_path: Path) -> None:
    (tmp_path / "preferences.json").write_text(
        json.dumps(
            {
                "preferred_colors": ["Black"],
                "disliked_colors": [],
                "default_style": "Casual",
                "notes": "Comfort first",
            }
        ),
        encoding="utf-8",
    )

    preferences = load_preferences(tmp_path)

    assert preferences.preferred_colors == ["black"]
    assert preferences.default_style == "casual"
