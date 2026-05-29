from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from ai_fashion_stylist.agent import recommend_with_ai
from ai_fashion_stylist.models import Category, OutfitHistoryEntry, OutfitRecommendation, UserPreferences, WardrobeItem
from ai_fashion_stylist.storage import load_history, load_preferences, load_wardrobe, save_history
from ai_fashion_stylist.weather import get_weather


class RecommendationError(RuntimeError):
    pass


@dataclass(frozen=True)
class RecommendationResult:
    recommendation: OutfitRecommendation
    items_by_id: dict[str, WardrobeItem]


AgentRecommender = Callable[
    [list[WardrobeItem], UserPreferences, object, str, list[str]],
    OutfitRecommendation,
]


def recommend_today(
    city: str,
    occasion: str | None = None,
    *,
    weather_provider: Callable[[str], object] = get_weather,
    agent_recommender: AgentRecommender = recommend_with_ai,
    persist_history: bool = True,
) -> RecommendationResult:
    wardrobe = [item for item in load_wardrobe() if item.available]
    preferences = load_preferences()
    weather = weather_provider(city)
    selected_occasion = occasion or preferences.default_style
    candidates = filter_candidates(wardrobe, selected_occasion)
    validate_required_categories(candidates)
    history = load_history()
    recent_item_ids = get_recent_item_ids(history)
    recommendation = agent_recommender(candidates, preferences, weather, selected_occasion, recent_item_ids)
    items_by_id = {item.id: item for item in candidates}
    validate_recommendation_items(recommendation, items_by_id)
    if persist_history:
        history.append(OutfitHistoryEntry(city=city, occasion=selected_occasion, recommendation=recommendation))
        save_history(history)
    return RecommendationResult(recommendation=recommendation, items_by_id=items_by_id)


def filter_candidates(wardrobe: list[WardrobeItem], occasion: str) -> list[WardrobeItem]:
    normalized_occasion = occasion.strip().lower()
    if normalized_occasion == "casual":
        return wardrobe
    tagged = [item for item in wardrobe if normalized_occasion in item.tags]
    return tagged if has_required_categories(tagged) else wardrobe


def validate_required_categories(wardrobe: list[WardrobeItem]) -> None:
    missing = [
        category.value
        for category in (Category.TOP, Category.BOTTOM, Category.SHOES)
        if not any(item.category == category for item in wardrobe)
    ]
    if missing:
        msg = f"Wardrobe is missing required categories: {', '.join(missing)}"
        raise RecommendationError(msg)


def has_required_categories(wardrobe: list[WardrobeItem]) -> bool:
    try:
        validate_required_categories(wardrobe)
    except RecommendationError:
        return False
    return True


def get_recent_item_ids(history: list[OutfitHistoryEntry], limit: int = 5) -> list[str]:
    recent_entries = history[-limit:]
    item_ids: list[str] = []
    for entry in recent_entries:
        recommendation = entry.recommendation
        item_ids.extend(
            item_id
            for item_id in [
                recommendation.top_id,
                recommendation.bottom_id,
                recommendation.shoes_id,
                recommendation.outerwear_id,
                *recommendation.accessory_ids,
            ]
            if item_id is not None
        )
    return sorted(set(item_ids))


def validate_recommendation_items(recommendation: OutfitRecommendation, items_by_id: dict[str, WardrobeItem]) -> None:
    required = {
        "top_id": (recommendation.top_id, Category.TOP),
        "bottom_id": (recommendation.bottom_id, Category.BOTTOM),
        "shoes_id": (recommendation.shoes_id, Category.SHOES),
    }
    for field_name, (item_id, expected_category) in required.items():
        item = items_by_id.get(item_id)
        if item is None:
            msg = f"Recommendation references unknown {field_name}: {item_id}"
            raise RecommendationError(msg)
        if item.category != expected_category:
            msg = f"Recommendation {field_name} must be {expected_category.value}, got {item.category.value}"
            raise RecommendationError(msg)
    if recommendation.outerwear_id is not None:
        outerwear = items_by_id.get(recommendation.outerwear_id)
        if outerwear is None:
            msg = f"Recommendation references unknown outerwear_id: {recommendation.outerwear_id}"
            raise RecommendationError(msg)
        if outerwear.category != Category.OUTERWEAR:
            msg = f"Recommendation outerwear_id must be outerwear, got {outerwear.category.value}"
            raise RecommendationError(msg)
    for accessory_id in recommendation.accessory_ids:
        accessory = items_by_id.get(accessory_id)
        if accessory is None:
            msg = f"Recommendation references unknown accessory_id: {accessory_id}"
            raise RecommendationError(msg)
        if accessory.category != Category.ACCESSORY:
            msg = f"Recommendation accessory_id must be accessory, got {accessory.category.value}"
            raise RecommendationError(msg)
