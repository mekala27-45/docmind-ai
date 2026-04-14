.PHONY: install dev test lint format clean docker-build docker-run docs-serve docs-build

install:
	pip install -e ".[all]"

dev:
	pip install -e ".[dev,all]"
	pre-commit install

test:
	pytest --cov=docmind_ai

lint:
	ruff check src/ tests/ app/

format:
	ruff format src/ tests/ app/

clean:
	rm -rf dist/ build/ *.egg-info .pytest_cache .mypy_cache .ruff_cache htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

docker-build:
	docker build -t docmind-ai .

docker-run:
	docker run -p 7860:7860 --env-file .env docmind-ai

docs-serve:
	mkdocs serve

docs-build:
	mkdocs build
