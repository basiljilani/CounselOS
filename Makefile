.PHONY: up down migrate seed api worker web test install install-web fmt

# --- Infrastructure -------------------------------------------------------
up:               ## Start postgres(pgvector) + redis
	docker compose up -d

down:             ## Stop infrastructure
	docker compose down

# --- Backend --------------------------------------------------------------
install:          ## Install backend deps
	cd backend && pip install -e .

migrate:          ## Apply DB migrations
	cd backend && alembic upgrade head

seed:             ## Seed firm/users/matters + ingest sample docs
	cd backend && python -m app.seed

api:              ## Run FastAPI (dev, reload)
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

worker:           ## Run Celery ingestion worker
	cd backend && celery -A app.workers.celery_app worker --loglevel=info

test:             ## Run backend tests
	cd backend && pytest tests -v

# --- Frontend -------------------------------------------------------------
install-web:      ## Install frontend deps
	cd frontend && npm install

web:              ## Run Next.js dev server
	cd frontend && npm run dev
