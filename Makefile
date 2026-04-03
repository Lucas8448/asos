.PHONY: up down logs test lint seed

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

test:
	pnpm test

lint:
	pnpm lint

seed:
	docker compose exec sim-engine python3 -m src.seed
