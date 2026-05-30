import pytest

from ai_fashion_stylist.models import (
    Category,
    OutfitRecommendation,
    UserPreferences,
    WardrobeItem,
    WeatherSnapshot,
)
from ai_fashion_stylist.recommender import (
    RecommendationError,
    validate_recommendation_items,
    validate_required_categories,
)


def make_item(item_id: str, category: Category) -> WardrobeItem:
    return WardrobeItem(
        id=item_id,
        name=item_id.replace("_", " ").title(),
        category=category,
        colors=["black"],
        warmth=2,
        formality=2,
    )


def test_recommender_rejects_missing_required_categories() -> None:
    with pytest.raises(RecommendationError, match="bottom"):
        validate_required_categories([make_item("top", Category.TOP)])


def test_recommendation_must_reference_known_item_ids() -> None:
    recommendation = OutfitRecommendation(
        top_id="top",
        bottom_id="bottom",
        shoes_id="missing",
        reasoning="Works",
        weather_notes="Mild",
        confidence=0.8,
    )
    items_by_id = {
        "top": make_item("top", Category.TOP),
        "bottom": make_item("bottom", Category.BOTTOM),
    }

    with pytest.raises(RecommendationError, match="unknown shoes_id"):
        validate_recommendation_items(recommendation, items_by_id)


def test_mocked_agent_output_shape() -> None:
    wardrobe = [
        make_item("top", Category.TOP),
        make_item("bottom", Category.BOTTOM),
        make_item("shoes", Category.SHOES),
    ]
    preferences = UserPreferences(preferred_colors=["black"], disliked_colors=[], default_style="casual")
    weather = WeatherSnapshot(city="Warsaw", temperature_c=20, condition="clear")

    def fake_agent(
        items: list[WardrobeItem],
        prefs: UserPreferences,
        snapshot: WeatherSnapshot,
        occasion: str,
        recent_ids: list[str],
    ) -> OutfitRecommendation:
        assert items == wardrobe
        assert prefs == preferences
        assert snapshot == weather
        assert occasion == "casual"
        assert recent_ids == []
        return OutfitRecommendation(
            top_id="top",
            bottom_id="bottom",
            shoes_id="shoes",
            reasoning="Simple casual outfit.",
            weather_notes="Clear and warm.",
            confidence=0.9,
        )

    recommendation = fake_agent(wardrobe, preferences, weather, "casual", [])

    assert recommendation.top_id == "top"
