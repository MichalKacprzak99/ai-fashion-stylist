.PHONY: format test typecheck sync

format:
	uv run ruff format .
	uv run ruff check --fix .

test:
	uv run pytest

typecheck:
	uv run ty check

sync:
	uv sync

lint: 
	uv run ruff check