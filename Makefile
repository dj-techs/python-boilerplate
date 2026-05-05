# =============================================================================
# Makefile — common dev tasks. Run `make help` to list targets.
# =============================================================================

.PHONY: help install dev lint format typecheck test test-unit test-integration test-e2e \
        cov run docker-build docker-up docker-down clean migrate seed pre-commit

PY ?= python
UV ?= uv
APP_MODULE := app.main:app

help: ## Show this help.
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install runtime + dev dependencies into .venv (uses uv).
	$(UV) sync --all-extras

dev: install pre-commit ## Full first-time setup: deps, pre-commit, .env.
	@test -f .env || cp .env.example .env
	@echo "✓ Setup complete. Activate with: source .venv/bin/activate"

pre-commit: ## Install pre-commit hooks.
	$(UV) run pre-commit install

lint: ## Run ruff linter (no autofix).
	$(UV) run ruff check src tests

format: ## Format with ruff and apply lint fixes.
	$(UV) run ruff format src tests
	$(UV) run ruff check --fix src tests

typecheck: ## Run mypy strict type-check.
	$(UV) run mypy src tests

test: ## Run the full test suite with coverage.
	$(UV) run pytest

test-unit: ## Fast unit tests only.
	$(UV) run pytest -m unit

test-integration: ## Integration tests (requires docker-compose up).
	$(UV) run pytest -m integration

test-e2e: ## End-to-end tests against a running stack.
	$(UV) run pytest -m e2e

cov: ## Open HTML coverage report.
	$(UV) run pytest --cov-report=html
	$(PY) -m webbrowser htmlcov/index.html

run: ## Run the API locally with hot reload.
	$(UV) run uvicorn $(APP_MODULE) --reload --host 0.0.0.0 --port 8000

docker-build: ## Build the production Docker image.
	docker build -t app:latest .

docker-up: ## Start the full local stack (api + postgres + redis).
	docker compose up -d --build

docker-down: ## Stop the local stack.
	docker compose down -v

migrate: ## Run database migrations.
	$(UV) run alembic upgrade head

seed: ## Seed the database with sample data.
	$(UV) run python scripts/seed_db.py

clean: ## Remove caches and build artifacts.
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage coverage.xml dist build *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} +
