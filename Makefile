.PHONY: help install install-dev test lint format clean build docker-build docker-run ci-test

# Default target
help:
	@echo "Available commands:"
	@echo "  install      Install production dependencies"
	@echo "  install-dev  Install development dependencies"
	@echo "  test         Run tests with coverage"
	@echo "  lint         Run linting checks"
	@echo "  format       Format code with black and isort"
	@echo "  clean        Clean up cache and build artifacts"
	@echo "  build        Build the package"
	@echo "  docker-build Build Docker image"
	@echo "  docker-run   Run Docker container"
	@echo "  ci-test      Run full CI test suite"
	@echo "  migrate      Generate database migration"
	@echo "  migrate-up   Apply database migrations"

# Installation
install:
	pip install -e .

install-dev:
	pip install -e .[dev]

# Testing
test:
	pytest tests/ --cov=app --cov-report=html --cov-report=term-missing -v

ci-test:
	pytest tests/ --cov=app --cov-report=xml --cov-report=html --cov-report=term-missing -v

# Code quality
lint:
	flake8 app tests --max-line-length=88 --extend-ignore=E203,W503
	black --check app tests
	isort --check-only app tests

format:
	black app tests
	isort app tests

# Database
migrate:
	alembic revision --autogenerate -m "Auto-generated migration"

migrate-up:
	alembic upgrade head

# Docker
docker-build:
	docker build -t push-notification-service:latest .

docker-run:
	docker run -p 8000:8000 -e PUSH_NOTIFICATIONS_DRY_RUN=true push-notification-service:latest

# Cleanup
clean:
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.pyc" -delete
	rm -rf .coverage htmlcov/ .pytest_cache/ dist/ build/ *.egg-info/

# Build
build:
	python -m build