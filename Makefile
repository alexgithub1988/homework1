.PHONY: install format lint test coverage run

install:
    poetry install

format:
    poetry run isort src tests
    poetry run black src tests

lint:
    poetry run flake8 src tests
    poetry run black --check src tests
    poetry run isort --check-only src tests
    poetry run mypy src

test:
    poetry run pytest

coverage:
    poetry run pytest --cov=log_analyzer --cov-report=term-missing

run:
    poetry run python -m log_analyzer.log_analyzer