import pytest
from pydantic import ValidationError

from ai_fashion_stylist.models import Category, OutfitRecommendation, WardrobeItem


def test_wardrobe_item_normalizes_colors_and_tags() -> None:
    item = WardrobeItem(
        id="top",
        name="Top",
        category=Category.TOP,
        colors=[" Black "],
        warmth=1,
        formality=2,
        tags=[" Casual "],
    )

    assert item.colors == ["black"]
    assert item.tags == ["casual"]


def test_wardrobe_item_rejects_invalid_category() -> None:
    with pytest.raises(ValidationError, match="category"):
        WardrobeItem.model_validate(
            {
                "id": "bad",
                "name": "Bad",
                "category": "hat",
                "colors": ["black"],
                "warmth": 1,
                "formality": 1,
            }
        )


def test_outfit_recommendation_rejects_duplicate_ids() -> None:
    with pytest.raises(ValidationError, match="distinct"):
        OutfitRecommendation(
            top_id="same",
            bottom_id="same",
            shoes_id="shoes",
            reasoning="Reason",
            weather_notes="Weather",
            confidence=0.7,
        )
