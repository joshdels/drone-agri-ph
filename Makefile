.PHONY: help install setup migrate migrations superuser run worker test check \
	docker-up docker-down docker-migrate docker-test

UV := uv
MANAGE := $(UV) run --frozen python manage.py

help: ## Show the available commands
	@awk 'BEGIN {FS = ":.*## "; printf "Usage: make <target>\n\n"} /^[a-zA-Z_-]+:.*## / {printf "  %-16s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install the locked Python dependencies with uv
	$(UV) sync --frozen

setup: install migrate ## Install dependencies and apply database migrations

migrate: ## Apply database migrations
	$(MANAGE) migrate

migrations: ## Create migrations after model changes
	$(MANAGE) makemigrations

superuser: ## Create a Django superuser
	$(MANAGE) createsuperuser

run: ## Start the Django development server
	$(MANAGE) runserver

worker: ## Start the processing worker
	$(MANAGE) run_processing_worker

test: ## Run the test suite
	$(UV) run --frozen pytest

check: ## Run Django's system checks
	$(MANAGE) check

docker-up: ## Build and start the Docker Compose stack
	docker compose up --build

docker-down: ## Stop the Docker Compose stack
	docker compose down

docker-migrate: ## Apply migrations in Docker Compose
	docker compose run --rm web python manage.py migrate

docker-test: ## Run tests in Docker Compose
	docker compose run --rm web pytest
