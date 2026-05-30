from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, Field, field_validator, model_validator

COLD_WEATHER_C = 12.0


class Category(StrEnum):
    TOP = "top"
    BOTTOM = "bottom"
    SHOES = "shoes"
    OUTERWEAR = "outerwear"
    ACCESSORY = "accessory"


class WardrobeItem(BaseModel):
    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    category: Category
    colors: list[str] = Field(min_length=1)
    warmth: int = Field(ge=1, le=5)
    formality: int = Field(ge=1, le=5)
    tags: list[str] = Field(default_factory=list)
    available: bool = True

    @field_validator("colors", "tags")
    @classmethod
    def normalize_words(cls, values: list[str]) -> list[str]:
        normalized = [value.strip().lower() for value in values if value.strip()]
        if not normalized:
            msg = "at least one non-empty value is required"
            raise ValueError(msg)
        return normalized


class UserPreferences(BaseModel):
    preferred_colors: list[str] = Field(default_factory=list)
    disliked_colors: list[str] = Field(default_factory=list)
    default_style: str = "casual"
    notes: str = ""

    @field_validator("preferred_colors", "disliked_colors")
    @classmethod
    def normalize_colors(cls, values: list[str]) -> list[str]:
        return [value.strip().lower() for value in values if value.strip()]

    @field_validator("default_style")
    @classmethod
    def normalize_style(cls, value: str) -> str:
        return value.strip().lower() or "casual"


class WeatherSnapshot(BaseModel):
    city: str = Field(min_length=1)
    temperature_c: float
    condition: str = Field(min_length=1)
    precipitation_mm: float = Field(default=0.0, ge=0.0)
    wind_kph: float = Field(default=0.0, ge=0.0)

    @property
    def is_cold(self) -> bool:
        return self.temperature_c < COLD_WEATHER_C

    @property
    def is_rainy(self) -> bool:
        return self.precipitation_mm > 0 or "rain" in self.condition.lower()


class OutfitRecommendation(BaseModel):
    top_id: str
    bottom_id: str
    shoes_id: str
    outerwear_id: str | None = None
    accessory_ids: list[str] = []
    reasoning: str
    weather_notes: str
    confidence: float = Field(ge=0.0, le=1.0)

    @model_validator(mode="after")
    def require_distinct_items(self) -> Self:

        selected_ids = self.items_ids
        if len(selected_ids) != len(set(selected_ids)):
            msg = "outfit item ids must be distinct"
            raise ValueError(msg)
        return self

    @property
    def items_ids(self) -> list[str]:
        _items_ids: list[str | None] = [
            self.top_id,
            self.bottom_id,
            self.shoes_id,
            self.outerwear_id,
            *self.accessory_ids,
        ]
        return [item_id for item_id in _items_ids if item_id is not None]


class OutfitHistoryEntry(BaseModel):
    recommended_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    city: str
    occasion: str
    recommendation: OutfitRecommendation
