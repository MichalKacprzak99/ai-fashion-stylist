from __future__ import annotations

from typing import TYPE_CHECKING, Annotated, NoReturn

import typer

from ai_fashion_stylist.recommender import RecommendationError, RecommendationResult, recommend_today
from ai_fashion_stylist.storage import StorageError, load_wardrobe
from ai_fashion_stylist.weather import WeatherError, manual_weather

if TYPE_CHECKING:
    from ai_fashion_stylist.models import WardrobeItem

app = typer.Typer(
    add_completion=False,
    help="AI Fashion Stylist CLI.",
    no_args_is_help=True,
)


@app.command()
def recommend(
    city: Annotated[str, typer.Option(help="City used for weather lookup.")],
    occasion: Annotated[str | None, typer.Option(help="Occasion or style, e.g. casual, work.")] = None,
    temperature_c: Annotated[float | None, typer.Option(help="Manual temperature override.")] = None,
    condition: Annotated[str | None, typer.Option(help="Manual condition override, e.g. clear, rain.")] = None,
) -> None:
    """Recommend today's outfit."""
    try:
        if temperature_c is not None or condition is not None:
            if temperature_c is None or condition is None:
                fail("--temperature-c and --condition must be used together")
            result = recommend_today(
                city,
                occasion,
                weather_provider=lambda requested_city: manual_weather(requested_city, temperature_c, condition),
            )
        else:
            result = recommend_today(city, occasion)
    except (RecommendationError, StorageError, WeatherError) as exc:
        fail(str(exc))
    print_recommendation(result)


@app.command()
def wardrobe() -> None:
    """List wardrobe items."""
    try:
        items = load_wardrobe()
    except StorageError as exc:
        fail(str(exc))

    typer.echo("Wardrobe")
    for item in items:
        availability = "available" if item.available else "unavailable"
        typer.echo(f"- {item.id}: {item.name} ({item.category.value}, {availability})")


def print_recommendation(result: RecommendationResult) -> None:
    recommendation = result.recommendation
    items_by_id = result.items_by_id
    typer.echo("Today's outfit")
    print_item("Top", recommendation.top_id, items_by_id)
    print_item("Bottom", recommendation.bottom_id, items_by_id)
    print_item("Shoes", recommendation.shoes_id, items_by_id)
    if recommendation.outerwear_id:
        print_item("Outerwear", recommendation.outerwear_id, items_by_id)
    for accessory_id in recommendation.accessory_ids:
        print_item("Accessory", accessory_id, items_by_id)
    typer.echo()
    typer.echo(f"Weather: {recommendation.weather_notes}")
    typer.echo(f"Reason: {recommendation.reasoning}")
    typer.echo(f"Confidence: {recommendation.confidence:.0%}")


def print_item(label: str, item_id: str, items_by_id: dict[str, WardrobeItem]) -> None:
    item = items_by_id[item_id]
    typer.echo(f"- {label}: {item.name} [{item.id}]")


def fail(message: str) -> NoReturn:
    typer.secho(f"Error: {message}", err=True, fg=typer.colors.RED)
    raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
