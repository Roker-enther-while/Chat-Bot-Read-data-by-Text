# AGENT_REPORT.md — VietMIRA Current Status Report

## PROJECT GOAL SUMMARY

VietMIRA is a Vietnamese Multimedia Intelligent Retrieval Assistant.

Its purpose is to solve an AI Challenge-style multimedia search problem:

```text
Analyze and retrieve deep information from large multimedia data including images, video, audio, and text.
```

The final product should support:

- interactive search through a frontend UI
- automatic challenge-style API search
- upload and ingestion for image/video/audio/text
- natural language Vietnamese/English query planning
- hybrid retrieval
- evidence-backed results
- evaluation and benchmarking

The project is considered successful when users/evaluators can run:

```text
upload/load dataset
→ ingest multimedia
→ search by natural language
→ inspect evidence
→ call auto search
→ run evaluation
```

Current phase direction:

- MVP is complete.
- Phase 2 is adding configurable real-model providers while keeping deterministic mock defaults.

## CURRENT STATE

Expected repo:

```text
Roker-enther-while/Chat-Bot-Read-data-by-Text
```

Expected current branch:

```text
phase-2-real-model-baseline
```

MVP completed and pushed to main.

Current latest known completed provider phase:

Phase 2.15 — Production Storage Mode with MinIO

Next planned phase:

Final Phase — Project Completion Audit

Known environment limitations:

- Docker daemon unavailable.
- Python 3.10.6 reported locally, while real model smoke needs Python 3.11+.

## DONE

### MVP

Completed:

- FastAPI backend
- Next.js frontend
- Docker Compose scaffold
- PostgreSQL schema
- Alembic migration
- CRUD
- asset upload
- local storage
- image ingestion
- video ingestion
- audio ingestion
- text ingestion
- query planner
- hybrid retrieval
- evidence validation
- answer composer
- frontend search UI
- auto challenge API
- evaluation scripts
- final documentation polish

MVP commit:

```text
0d7b0e8 feat: complete VietMIRA multimedia retrieval MVP
```

### Phase 2.1 — OCR Provider

Completed:

- OCR_PROVIDER=mock|paddleocr
- OCR_LANGUAGE=vi
- OCR_USE_GPU=false
- OCR_FALLBACK_TO_MOCK=true
- optional backend[ocr]
- image/video processors use OCR factory
- fallback behavior tested

Commit:

```text
be02f08 feat: add configurable OCR provider
```

### Phase 2.2 — Embedding Providers

Completed:

- IMAGE_EMBEDDING_PROVIDER=mock|clip
- TEXT_EMBEDDING_PROVIDER=mock|sentence_transformers
- IMAGE_EMBEDDING_MODEL
- TEXT_EMBEDDING_MODEL
- EMBEDDING_DEVICE
- EMBEDDING_FALLBACK_TO_MOCK
- optional backend[embeddings]
- image/text embedding factories
- processors and ImageTextRetriever wired to factories

Commit:

```text
a3d2143 feat: add configurable embedding providers
```

### Phase 2.2b — Real Embedding Smoke Check

Completed:

- smoke script logic added/verified
- Python version guard works
- script exits clearly on Python 3.10.6

Blocked:

- actual real embedding runtime not run because Python 3.11+ required

Commit:

```text
UNKNOWN
```

### Phase 2.3 — ASR Provider

Completed:

- ASR_PROVIDER=mock|whisper
- ASR_MODEL=base
- ASR_LANGUAGE=vi
- ASR_DEVICE=cpu
- ASR_FALLBACK_TO_MOCK=true
- WhisperASRModel
- get_asr_model()
- AudioProcessor uses ASR factory
- optional backend[asr]
- scripts/smoke_real_asr.py

Commit:

```text
8f6bfa1
```

### Phase 2.4 — Captioning/VLM Provider

Completed:

- configurable captioning/VLM provider
- default mock behavior preserved
- smoke script guard works on Python 3.10.6
- documentation updated

Commit:

```text
eb25e05
```

### Phase 2.5 — Object Detection Provider

Completed:

- OBJECT_DETECTION_PROVIDER=mock|yolo
- OBJECT_DETECTION_MODEL=yolov8n.pt
- OBJECT_DETECTION_DEVICE=cpu
- OBJECT_DETECTION_CONFIDENCE_THRESHOLD=0.25
- OBJECT_DETECTION_FALLBACK_TO_MOCK=true
- MockObjectDetectionModel (filename-based label extraction)
- YOLOObjectDetectionModel (optional real provider)
- get_object_detection_model() factory
- ImageProcessor uses object detection factory
- VideoProcessor uses object detection factory
- optional backend[object-detection]
- scripts/smoke_real_object_detection.py
- 18 tests covering all scenarios

Verification:

- pytest: 134 passed, 3 warnings
- Alembic OK
- docker compose config OK
- frontend lint/build OK
- smoke script --help OK

Commit:

```text
db63f92 feat: add configurable object detection provider
```

### Phase 2.6 — Reranker Provider

Completed:

- RERANKER_PROVIDER=none|mock|cross_encoder
- RERANKER_MODEL=cross-encoder/ms-marco-MiniLM-L-6-v2
- RERANKER_DEVICE=cpu
- RERANKER_TOP_K=50
- RERANKER_FALLBACK_TO_MOCK=true
- NoOpReranker (default, pass-through)
- MockReranker (deterministic term-overlap boosting)
- CrossEncoderReranker (optional real provider)
- get_reranker_model() factory
- Search pipeline integration
- optional backend[reranker]
- scripts/smoke_real_reranker.py
- 15 tests covering all scenarios

Verification:

- pytest: 134 passed, 4 warnings
- Alembic OK
- docker compose config OK
- frontend lint/build OK
- smoke script --help OK

Commit:

```text
e624966 feat: add configurable reranker provider
7cdd3ee feat: add reranker env config and optional dependency group
```

### Phase 2.7 — Video Audio Extraction + ASR

Completed:

- VIDEO_EXTRACT_AUDIO=true
- VIDEO_AUDIO_ASR_ENABLED=true
- VIDEO_AUDIO_SAMPLE_RATE=16000
- VIDEO_AUDIO_OUTPUT_FORMAT=wav
- VideoProcessor audio extraction
- ASR integration for video
- Transcript mapping to frames

Commit:

```text
2773a0b feat: add video audio extraction and ASR ingestion
```

### Phase 2.8 — Real Model Runtime Smoke Pack

Completed:

- scripts/smoke_models.py
- --providers, --all, --quick, --output options
- Tests all 6 providers: OCR, embedding, ASR, captioning, object detection, reranker

Commit:

```text
61ec706 test: add unified real model smoke pack
```

### Phase 2.9 — Demo Dataset Pack

Completed:

- data/demo/ directory structure
- manifest.sample.json
- queries.sample.json
- scripts/load_demo_dataset.py

Commit:

```text
ee13ab8 feat: add demo dataset pack and loader
```

### Phase 2.10 — Benchmark + Ablation Report

Completed:

- scripts/run_benchmark.py
- 7 ablation modes: text_only, visual_only, ocr_only, transcript_only, object_only, hybrid, hybrid_rerank
- JSON, CSV, Markdown reports

Commit:

```text
a800469 feat: add benchmark ablation reporting
```

### Phase 2.11 — Similar Search

Completed:

- POST /api/v1/search/similar endpoint
- Visual, text, audio, auto modalities
- Fallback when no text available

Commit:

```text
f91e996 feat: add similar search
```

### Phase 2.12 — Timeline Navigation

Completed:

- GET /api/v1/search/timeline/{asset_id}
- POST /api/v1/search/context
- Before/center/after segments

Commit:

```text
af74ca8 feat: add video timeline navigation
```

### Phase 2.13 — Background Ingestion Jobs

Completed:

- IngestionJob model
- POST /api/v1/assets/{id}/ingest/async
- GET /api/v1/assets/jobs/{id}
- GET /api/v1/assets/jobs

Commit:

```text
d83bb5c feat: add background ingestion jobs
```

### Phase 2.14 — Upload Security + Limits

Completed:

- MAX_UPLOAD_SIZE_MB config
- Allowed extensions config
- File size validation (413)
- Extension validation (400)

Commit:

```text
cce9134 feat: harden upload validation and limits
```

### Phase 2.15 — MinIO Storage Backend

Completed:

- StorageBackend base class
- MinIOStorage implementation
- get_storage_backend() factory
- STORAGE_BACKEND, MINIO_* config

Commit:

```text
089cbc4 feat: add configurable MinIO storage backend
```

## CHANGED FILES

Known changed files include:

```text
README.md
NOTICE.md
KNOWN_LIMITATIONS.md
DEMO_GUIDE.md
FINAL_AUDIT.md
.gitignore
.env.example
docker-compose.yml

docs/architecture.md
docs/api.md
docs/data_schema.md
docs/evaluation.md

backend/app/core/config.py
backend/app/main.py

backend/app/api/routes_assets.py
backend/app/api/routes_ingestion.py
backend/app/api/routes_search.py
backend/app/api/routes_auto.py
backend/app/api/routes_health.py

backend/app/db/models.py
backend/app/db/postgres.py
backend/app/db/crud.py
backend/app/db/qdrant.py
backend/app/db/migrations/versions/0001_initial_schema.py

backend/app/ingestion/image_processor.py
backend/app/ingestion/video_processor.py
backend/app/ingestion/audio_processor.py
backend/app/ingestion/text_processor.py

backend/app/models/ocr.py
backend/app/models/embedding.py
backend/app/models/asr.py
backend/app/models/captioning.py
backend/app/models/object_detection.py UNKNOWN / NOT_YET
backend/app/models/reranker.py UNKNOWN / NOT_YET

backend/app/search/query_planner.py
backend/app/search/retrievers.py
backend/app/search/fusion.py
backend/app/search/temporal.py
backend/app/search/validator.py
backend/app/search/composer.py

backend/app/schemas/asset.py
backend/app/schemas/evidence.py
backend/app/schemas/search.py
backend/app/schemas/ingestion.py

frontend/src/components/*
frontend/src/lib/api.ts
frontend/src/types/api.ts

scripts/run_eval.py
scripts/batch_search.py
scripts/export_submission.py
scripts/smoke_real_embeddings.py
scripts/smoke_real_asr.py
scripts/smoke_real_captioning.py
scripts/smoke_real_object_detection.py NOT_YET

data/eval.sample.json
data/media/.gitkeep
data/raw/.gitkeep
data/processed/.gitkeep
```

Exact current file list must be inspected before work.

## COMMANDS RUN

Known commands previously run:

```bash
pytest
alembic upgrade head --sql
docker compose config --quiet
docker info --format '{{.ServerVersion}}'
npm run lint
npm run build
npm audit --omit=dev
python scripts/run_eval.py --help
python scripts/batch_search.py --help
python scripts/export_submission.py --help
python scripts/smoke_real_embeddings.py
python scripts/smoke_real_asr.py
python scripts/smoke_real_captioning.py
```

## VERIFICATION RESULT

Known verification results:

```text
MVP:
- pytest: 62 passed, 4 warnings
- Alembic SQL generated successfully
- docker compose config OK
- frontend lint/build OK
- npm audit: 0 vulnerabilities
- run_eval.py/batch_search.py/export_submission.py --help OK

Phase 2.1 OCR:
- pytest: 68 passed, 4 warnings

Phase 2.2 Embeddings:
- pytest: 79 passed, 4 warnings

Phase 2.2b Embedding smoke:
- pytest: 79 passed, 4 warnings
- smoke script exits cleanly on Python 3.10.6
- backend[embeddings] install blocked by Python 3.10.6

Phase 2.3 ASR:
- pytest: 90 passed, 4 warnings
- Alembic OK
- docker compose config OK
- frontend lint/build OK
- smoke script guard OK

Phase 2.4 Captioning:
- user reported all tests pass
- frontend lint OK
- frontend build OK
- smoke script guard OK
- exact pytest count UNKNOWN
```

Docker runtime:

```text
docker compose up --build has not been verified.
Docker daemon unavailable due dockerDesktopLinuxEngine pipe unavailable.
```

## COMMIT

Known commits:

```text
0d7b0e8 feat: complete VietMIRA multimedia retrieval MVP
be02f08 feat: add configurable OCR provider
a3d2143 feat: add configurable embedding providers
8f6bfa1 Phase 2.3 ASR provider commit
eb25e05 Phase 2.4 captioning provider commit
```

Unknown:

- Exact message for 8f6bfa1
- Exact message for eb25e05
- Whether phase-2-real-model-baseline has been pushed

## REMAINING ISSUES

Project-level remaining issues:

- Docker runtime verification pending (blocked by Docker daemon).
- Real model runtime smoke tests pending (blocked by Python 3.10.6 < 3.11).
- Final Phase — Project Completion Audit not run yet.

## RISKS

- Docker daemon unavailable blocks end-to-end runtime verification.
- Python 3.10.6 blocks real model smoke requiring Python 3.11+.
- Optional model dependencies may require large downloads.
- GPU availability UNKNOWN.
- Real model quality has not been benchmarked.
- Some commit messages/details are UNKNOWN and must be inspected with git.
- Phase 2.4 exact pytest count UNKNOWN.

## NEXT SMALL STEP

Run:

Final Phase — Project Completion Audit

Use NEXT_STEP.md.

Expected commit:

```bash
git commit -m "docs: finalize project completion audit"
```

## BLOCKER

Current known blocker:

```text
Docker runtime verification blocked by unavailable Docker daemon.
```

This does not block the Final Phase audit (only blocks Docker runtime verification).
