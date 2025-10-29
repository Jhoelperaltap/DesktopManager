.PHONY: help build up down logs clean test migrate seed

help:
	@echo "Remote Desktop Support System - Docker Commands"
	@echo ""
	@echo "  make build       - Build all Docker images"
	@echo "  make up          - Start all services"
	@echo "  make down        - Stop all services"
	@echo "  make logs        - View logs from all services"
	@echo "  make clean       - Remove all containers and volumes"
	@echo "  make test        - Run tests"
	@echo "  make migrate     - Run database migrations"
	@echo "  make seed        - Seed database with sample data"
	@echo "  make dev         - Start in development mode"
	@echo ""

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Services started. Access:"
	@echo "  - Signalling: http://localhost:3000"
	@echo "  - Backend API: http://localhost:8000"
	@echo "  - Nginx: http://localhost:80"

down:
	docker-compose down

logs:
	docker-compose logs -f

clean:
	docker-compose down -v
	docker system prune -f

test:
	docker-compose exec signalling npm test
	docker-compose exec backend python manage.py test

migrate:
	docker-compose exec backend python manage.py migrate

seed:
	docker-compose exec db psql -U postgres -d remote_desktop -f /docker-entrypoint-initdb.d/002_seed_data.sql

dev:
	docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

restart:
	docker-compose restart

ps:
	docker-compose ps

shell-signalling:
	docker-compose exec signalling sh

shell-backend:
	docker-compose exec backend sh

shell-db:
	docker-compose exec db psql -U postgres -d remote_desktop
