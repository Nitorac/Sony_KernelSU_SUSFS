.PHONY: typecheck lint lint-check format test

all: format lint typecheck

typecheck:
	uv run mypy .

lint:
	uv run ruff check . --fix

lint-check:
	uv run ruff check .

format:
	uv run ruff format .