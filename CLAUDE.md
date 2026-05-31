# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**VietMIRA** (Vietnamese Multimedia Intelligent Retrieval Assistant) is a local-first multimedia retrieval system for searching across image, video, audio, and text collections. It supports two modes:
- **Interactive**: Next.js web UI for search and evidence inspection
- **Auto**: API-only mode returning top-k JSON answers (competition submission format)

The MVP runs without GPU — all ML providers (OCR, captioning, embeddings, ASR, reranking) are mock by default with optional real providers via environment variables.

## Development Commands

### Backend (Python / FastAPI)

```bash
cd backend
python -m pip install -e ".[dev]"    # install with dev deps
pytest                                # run all tests
pytest backend/tests/test_search_service.py  # run single test file
alembic upgrade head --sql            # check migrations without applying
```

### Frontend (Next.js / TypeScript)

```bash
cd frontend
npm install
npm run dev       # dev server (next dev -H 0.0.0.0)
npm run lint      # eslint
npm run build     # production build
npm audit --omit=dev
```

### Full Stack

```bash
docker compose up --build             # run all services
```

### Evaluation Scripts

```bash
python scripts/batch_search.py --queries data/queries.sample.json --api-url http://localhost:8000 --output reports/answers.json
python scripts/export_submission.py --answers reports/answers.json --output reports/challenge_submission.json
python scripts/run_eval.py --queries data/eval.sample.json --api-url http://localhost:8000 --top-k 10 --output-dir reports
python scripts/smoke_real_embeddings.py
```

### Full Verification (CI-equivalent)

```bash
pytest
cd backend && alembic upgrade head --sql
cd .. && docker compose config --quiet
cd frontend && npm run lint && npm run build && npm audit --omit=dev
```

## Architecture

### Search Pipeline (core flow)

```
User query
  → QueryPlanner (rule-based intent/modality/object/temporal detection)
  → Select retrievers based on detected modalities
     (TextSparseRetriever always included as fallback)
     (ImageTextRetriever, ObjectRetriever, OCRRetriever, TranscriptRetriever,
      AudioEventRetriever, TemporalRetriever, MetadataRetriever)
  → Reciprocal Rank Fusion
  → EvidenceValidator (checks which modality conditions are met/missing)
  → AnswerComposer (evidence-first result with explanation)
  → SearchLog persisted to DB
  → UI result grid or auto JSON response
```

### Key Directories

| Directory | Purpose |
|---|---|
| `backend/app/api/` | FastAPI route handlers (health, assets, ingestion, search, auto mode) |
| `backend/app/core/` | Settings (`pydantic-settings`), error definitions, logging |
| `backend/app/db/` | SQLAlchemy models, PostgreSQL session, CRUD, Qdrant client, Alembic migrations |
| `backend/app/ingestion/` | Media processors: image, video, audio, text |
| `backend/app/models/` | **Replaceable ML interfaces**: OCR, ASR, captioning, embedding, object detection, reranker (mock by default) |
| `backend/app/search/` | Search pipeline: query planner, retrievers, RRF fusion, evidence validator, answer composer |
| `backend/app/schemas/` | Pydantic request/response schemas |
| `backend/app/storage/` | File storage abstraction (local filesystem) |
| `backend/tests/` | pytest suite (in-memory SQLite, ~20 test files) |
| `frontend/src/app/` | Next.js App Router pages |
| `frontend/src/components/` | React UI components |
| `frontend/src/lib/` | API client |
| `configs/` | YAML configs for challenge mode, model providers, retrieval weights |
| `scripts/` | CLI helpers for batch search, export, eval, ingestion, indexing |
| `docs/` | architecture.md, api.md, data_schema.md, evaluation.md |

### Data Model (PostgreSQL)

- **Asset** — a media file (image/video/audio/text) with metadata
- **Segment** — time-bounded or logical chunk of an asset (keyframe, text chunk, audio segment)
- **EvidenceItem** — OCR text, caption, transcript, objects, audio events attached to a segment
- **SearchLog** — persisted search request/response with parsed query, retriever outputs, latency

### Services (Docker Compose)

- **Backend**: FastAPI (port 8000)
- **Frontend**: Next.js (port 3000)
- **PostgreSQL 16**: metadata and evidence database
- **Qdrant**: vector DB for dense retrieval (3 collections: image, text, audio)
- **Redis**: queue/cache scaffold
- **MinIO**: optional object storage

### Model Provider System

All ML models are behind replaceable interfaces in `backend/app/models/`. Default implementations are deterministic mocks. Real providers are enabled via environment variables:
- `EMBEDDING_PROVIDER`: `mock` (default) or `sentence-transformers` (requires `pip install -e ".[embeddings]"`)
- `OCR_PROVIDER`: `mock` (default) or `paddleocr` (requires `pip install -e ".[ocr]"`)

Configuration lives in `configs/models.yaml`.

## Tech Stack

- **Backend**: Python 3.13, FastAPI, SQLAlchemy, Alembic, Qdrant, Redis, Pillow, OpenCV
- **Frontend**: Next.js 16, React 18, TypeScript 5.6, Tailwind CSS, zustand, @tanstack/react-query, ESLint 9
- **Infrastructure**: Docker Compose, PostgreSQL 16, Qdrant, Redis, MinIO
