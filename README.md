# VietMIRA

Vietnamese Multimedia Intelligent Retrieval Assistant.

VietMIRA is a local-first multimedia retrieval system for image, video, audio, and text search. Milestone 1 provides a runnable Docker Compose skeleton with FastAPI, Next.js, PostgreSQL, Qdrant, Redis, and MinIO.

## Quick Start

```bash
cd vietmira
docker compose up --build
```

Services:

- Backend API: http://localhost:8000/api/v1/health
- Frontend: http://localhost:3000
- Qdrant: http://localhost:6333/dashboard
- MinIO console: http://localhost:9001

## Milestone 1 Scope

Implemented:

- Backend FastAPI app with `GET /api/v1/health`
- Frontend Next.js search shell
- Docker Compose services for backend, frontend, PostgreSQL, Qdrant, Redis, and MinIO
- Project structure for future ingestion, retrieval, evidence, and evaluation milestones

Not implemented yet:

- Database migrations and CRUD
- Upload and ingestion
- Vector indexing and search
- Full evidence composer and auto challenge API

## Local Backend Test

```bash
cd backend
python -m pip install -e ".[dev]"
pytest
```

## Database Migrations

The backend reads `DATABASE_URL` from the environment. To initialize or upgrade PostgreSQL:

```bash
cd backend
alembic upgrade head
```

Current migration:

- `0001_initial_schema`: creates `assets`, `segments`, `evidence_items`, and `search_logs`.

Unit tests use SQLite in-memory so CRUD tests run without Docker. Docker end-to-end acceptance remains pending until the Docker daemon is available on the host.

## Configuration

Copy `.env.example` to `.env` for local overrides. No API keys are hard-coded.
