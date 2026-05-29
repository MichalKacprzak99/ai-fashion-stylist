from __future__ import annotations

from pydantic_ai import Agent

from ai_fashion_stylist.models import (
    OutfitRecommendation,
    UserPreferences,
    WardrobeItem,
    WeatherSnapshot,
)

MODEL_NAME = "gateway/openai:gpt-5.2"


def build_stylist_agent() -> Agent[None, OutfitRecommendation]:
    return Agent(
        MODEL_NAME,
        instructions=(
            "You are a practical personal stylist. Recommend exactly one outfit using only item IDs from the provided "
            "wardrobe. Consider weather, occasion, user preferences, color harmony, warmth, and formality. Do not "
            "invent items. Keep reasoning concise."
        ),
        output_type=OutfitRecommendation,
    )


def recommend_with_ai(
    wardrobe: list[WardrobeItem],
    preferences: UserPreferences,
    weather: WeatherSnapshot,
    occasion: str,
    recent_item_ids: list[str],
) -> OutfitRecommendation:
    prompt = {
        "occasion": occasion,
        "weather": weather.model_dump(),
        "preferences": preferences.model_dump(),
        "wardrobe": [item.model_dump() for item in wardrobe],
        "recent_item_ids": recent_item_ids,
        "rules": [
            "Return only IDs that exist in wardrobe.",
            "Use one top, one bottom, and one pair of shoes.",
            "Use outerwear when the weather is cold, rainy, snowy, or windy.",
            "Avoid recent_item_ids when reasonable.",
        ],
    }
    result = build_stylist_agent().run_sync(str(prompt))
    return result.output
