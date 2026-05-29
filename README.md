# AI Fashion Stylist

Small Typer CLI MVP that recommends a daily outfit from local wardrobe data, user preferences, weather, and a Pydantic
AI agent.

## Setup

```bash
uv sync
```

Configure your model/provider credentials in `.env` or the shell environment used by Pydantic AI.

## Usage

List wardrobe items:

```bash
uv run stylist wardrobe
```

Recommend an outfit using live weather from Open-Meteo:

```bash
uv run stylist recommend --city Warsaw
uv run stylist recommend --city Warsaw --occasion work
```

Use manual weather when offline or testing:

```bash
uv run stylist recommend --city Warsaw --temperature-c 18 --condition clear
```

## Data

Edit local JSON files:

- `data/wardrobe.json`
- `data/preferences.json`
- `data/outfit_history.json`

The AI must choose item IDs from `data/wardrobe.json`; recommendations referencing unknown or wrong-category items are
rejected.
