---
name: code-change-verification
description: Run this repo's verification stack before marking code, test, or build-related changes complete.
---

# Code Change Verification

## Overview

Use this skill when changes touch runtime code, tests, or build/test behavior in this repository. It keeps verification consistent before work is marked complete.

## When To Use

Use it for edits under `ai_fashion_stylist/`, `tests/`, `pyproject.toml`, `Makefile`, or any other change that can affect execution, linting, typing, or tests.

Skip it for docs-only or repo-metadata-only changes unless the full verification stack is explicitly requested.

## Workflow

1. If dependencies may be stale or missing, run `make sync` first.
2. Run `make format` from the repository root.
3. Run `make lint`, `make typecheck`, and `make test`.
4. If any step fails, fix the issue and rerun the full sequence from `make format`.
5. Do not mark the work complete until every check passes cleanly.

## Scripts

- Use `scripts/run.sh` on WSL or Linux.
- The wrappers run `make format` first, then run `make lint`, `make typecheck`, and `make test` in parallel with fail-fast behavior and periodic heartbeat updates while checks are still running.
