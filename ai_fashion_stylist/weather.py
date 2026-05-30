from __future__ import annotations

from typing import Any, Protocol

import httpx

from ai_fashion_stylist.models import WeatherSnapshot


class WeatherError(RuntimeError):
    pass


class WeatherProvider(Protocol):
    def __call__(self, city: str) -> WeatherSnapshot: ...


WEATHER_CODE_LABELS = {
    0: "clear",
    1: "mainly clear",
    2: "partly cloudy",
    3: "overcast",
    45: "fog",
    48: "depositing rime fog",
    51: "light drizzle",
    53: "moderate drizzle",
    55: "dense drizzle",
    61: "slight rain",
    63: "moderate rain",
    65: "heavy rain",
    71: "slight snow",
    73: "moderate snow",
    75: "heavy snow",
    80: "slight rain showers",
    81: "moderate rain showers",
    82: "violent rain showers",
    95: "thunderstorm",
}


def manual_weather(city: str, temperature_c: float, condition: str) -> WeatherSnapshot:
    return WeatherSnapshot(city=city, temperature_c=temperature_c, condition=condition)


def get_weather(city: str) -> WeatherSnapshot:
    with httpx.Client(timeout=10.0) as client:
        location = _get_location(client, city)
        return _get_current_weather(client, location)


def _get_location(client: httpx.Client, city: str) -> dict[str, Any]:
    response = client.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1, "language": "en", "format": "json"},
    )
    response.raise_for_status()
    results = response.json().get("results") or []
    if not results:
        msg = f"Could not find weather location for city: {city}"
        raise WeatherError(msg)
    return results[0]


def _get_current_weather(client: httpx.Client, location: dict[str, Any]) -> WeatherSnapshot:
    response = client.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": "temperature_2m,precipitation,weather_code,wind_speed_10m",
        },
    )
    response.raise_for_status()
    current = response.json()["current"]
    code = int(current.get("weather_code", 0))
    city_name = str(location.get("name", "Unknown"))
    country = location.get("country")
    city = f"{city_name}, {country}" if country else city_name
    return WeatherSnapshot(
        city=city,
        temperature_c=float(current["temperature_2m"]),
        condition=WEATHER_CODE_LABELS.get(code, f"weather code {code}"),
        precipitation_mm=float(current.get("precipitation", 0.0)),
        wind_kph=float(current.get("wind_speed_10m", 0.0)),
    )
