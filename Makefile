.PHONY: install test lint format typecheck
install:
	uv sync --locked --extra voice
test:
	uv run --locked --extra voice pytest --cov=obs_voice_controller
lint:
	uv run --locked --extra voice ruff check src tests
	uv run --locked --extra voice ruff format --check src tests
format:
	uv run --locked --extra voice ruff check --fix src tests
	uv run --locked --extra voice ruff format src tests
typecheck:
	uv run --locked --extra voice mypy src
