.PHONY: help install setup run test clean docker-up docker-down migrate lint format verify env-check

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install dependencies
	pip install -r requirements.txt

setup: install ## Complete setup (install + migrations)
	@echo "Checking .env file..."
	@test -f .env || (echo "Creating .env from template..." && cp .env.example .env 2>/dev/null || echo "Please create .env file manually")
	@echo "Running migrations..."
	alembic upgrade head
	@echo "✅ Setup complete! Run 'make verify' to check everything."

env-check: ## Verify environment variables are loaded
	@python -c "from app.config import get_settings; s = get_settings(); print(f'✅ Environment loaded:\\n  DB: {s.DATABASE_URL}\\n  ENV: {s.APP_ENV}\\n  LOG: {s.LOG_LEVEL}')"

verify: ## Run comprehensive verification
	python scripts/verify_setup.py

run: ## Run the application locally
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test: ## Run tests
	pytest -v

test-cov: ## Run tests with coverage
	pytest --cov=app --cov-report=html --cov-report=term

docker-up: ## Start Docker containers
	docker-compose up --build

docker-down: ## Stop Docker containers
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

migrate: ## Run database migrations
	alembic upgrade head

migrate-create: ## Create new migration
	alembic revision --autogenerate -m "$(name)"

migrate-rollback: ## Rollback last migration
	alembic downgrade -1

lint: ## Run linters
	flake8 app/ tests/
	mypy app/

format: ## Format code with black
	black app/ tests/

clean: ## Clean up generated files
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache .coverage htmlcov/

db-shell: ## Connect to PostgreSQL shell
	docker-compose exec db psql -U postgres -d fitness_app

app-shell: ## Connect to application container shell
	docker-compose exec app /bin/bash

