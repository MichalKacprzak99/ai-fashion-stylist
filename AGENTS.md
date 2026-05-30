# AI Coding Assistant Context

## Policies & Mandatory Rules

### Workspace Shell Guidance

- This workspace lives in WSL. Default to `wsl -d Ubuntu -- bash -lc` for repo commands, inspection, and checks.
- Do not start with a Windows shell probe for this workspace when the path is `\\wsl.localhost\...`.
- If a command fails with a Windows sandbox or shell setup error, switch immediately to the WSL path instead of retrying the Windows-side invocation.

### Mandatory Skill Usage

#### `$code-change-verification`

Run `$code-change-verification` before marking work complete when changes affect runtime code, tests, or build/test behavior.

Run it when you change:

- `ai_fashion_stylist/` (library code) or shared utilities.
- `tests/` or add or modify snapshot tests.
- Build or test configuration such as `pyproject.toml`, `Makefile`.

You can skip `$code-change-verification` for docs-only or repo-meta changes (for example, `.agents/`, `README.md`, `AGENTS.md`, `.github/`), unless a user explicitly asks to run the full verification stack.

## Project Structure Guide

### Overview

This repository is a small Python app for recommending outfits from local wardrobe data, preferences, weather, and an AI-backed recommender.

### Repo Structure & Important Files

- `ai_fashion_stylist/`: application package with the core models, storage, recommender, weather, agent, and CLI code.
- `tests/`: automated tests for the package.
- `data/`: local JSON state used by the app.
- `pyproject.toml`: Python version, dependencies, and tool configuration.
- `Makefile`: repository tasks such as sync, format, lint, typecheck, and test.
- `README.md`: user-facing setup and usage notes.
- `main.py`: thin local entrypoint.

## Operation Guide

### Prerequisites

- Python 3.14+.
- `uv` for dependency management and command execution.
- `make` for repo tasks.

### Development Workflow

- If dependencies changed or you are setting up the repo, run make sync.
- Implement changes and add or update tests alongside code updates.
- Keep business logic out of `main.py` and other entrypoints.
- When $code-change-verification applies, run it to execute the full verification stack before marking work complete.

### Testing & Automated Checks

Before submitting changes, ensure relevant checks pass and extend tests when you touch code.

When `$code-change-verification` applies, run it to execute the required verification stack from the repository root. Rerun the full stack after applying fixes.

#### Unit tests and type checking

- Run the full test suite:

  ```bash
  make tests
  ```

#### Formatting, linting, and type checking

- Formatting and linting use `ruff`; run `make format` (applies fixes) and `make lint` (checks only).
- Type hints must pass `make typecheck`.
- Write comments as full sentences ending with a period.
- Imports are managed by Ruff and should stay sorted.

#### Mandatory local run order

When `$code-change-verification` applies, run the full sequence in order (or use the skill scripts):

```bash
make format
make lint
make typecheck
make tests
```

### Utilities & Tips

- Install or refresh development dependencies:

  ```bash
  make sync
  ```
