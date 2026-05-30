from __future__ import annotations

from typing import Any, Protocol, cast

from pydantic_ai import Agent

from ai_fashion_stylist.models import (
    OutfitRecommendation,
    UserPreferences,
    WardrobeItem,
    WeatherSnapshot,
)

GATEWAY_UPSTREAM_PROVIDER = "openai-responses"


def build_stylist_agent() -> Agent[str, OutfitRecommendation]:

    return cast(
        "Agent[str, OutfitRecommendation]",
        Agent(
            "gateway/openai-responses:gpt-5.2",
            instructions=(
                "You are a practical personal stylist. Recommend exactly one outfit using only item IDs from the "
                "provided wardrobe. Consider weather, occasion, user preferences, color harmony, warmth, and "
                "formality. Do not invent items. Keep reasoning concise."
            ),
            output_type=OutfitRecommendation,
        ),
    )


class AgentRecommender(Protocol):
    def __call__(
        self,
        wardrobe: list[WardrobeItem],
        preferences: UserPreferences,
        weather: WeatherSnapshot,
        occasion: str,
        recent_item_ids: list[str],
    ) -> OutfitRecommendation: ...


def recommend_with_ai(
    wardrobe: list[WardrobeItem],
    preferences: UserPreferences,
    weather: WeatherSnapshot,
    occasion: str,
    recent_item_ids: list[str],
) -> OutfitRecommendation:
    prompt: dict[str, Any] = {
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
