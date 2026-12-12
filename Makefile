.PHONY: install test lint format typecheck
install:
	python -m pip install -e '.[dev,voice]'
test:
	python -m pytest --cov=obs_voice_controller
lint:
	python -m ruff check src tests
	python -m ruff format --check src tests
format:
	python -m ruff check --fix src tests
	python -m ruff format src tests
typecheck:
	python -m mypy src
