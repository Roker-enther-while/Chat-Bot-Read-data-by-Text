# NEXT_STEP.md — VietMIRA Next Execution Context

## PROJECT GOAL SNAPSHOT

VietMIRA is a multimedia retrieval MVP. Its final goal is to provide a working, Dockerized system where users can upload media/documents, ingest content into evidence segments, index/search it, run auto-search, evaluate retrieval, and export results.

The project must remain runnable with default mock providers while supporting optional real AI providers. Each real-model integration must be added safely through a provider/fallback pattern.

## Current state

Latest confirmed state:

- Docker runtime verification: DONE.
- Object Detection provider: DONE.
- Reranker provider: DONE.
- Video audio extraction + ASR: DONE.
- Background ingestion jobs: DONE.
- Upload validation hardening: DONE.
- Branch: `phase-2-real-model-baseline`.
- Latest commit: `cce9134 feat: harden upload validation and limits`.
- All commits pushed to `origin/phase-2-real-model-baseline`.
- Backend tests: 134 passed.
- Frontend lint/build: OK.
- Docker compose config: OK.
- Working tree: clean.

## Completed phases

1. MVP source verification (`0d7b0e8`)
2. Docker runtime verification (`34abf5b`)
3. Real ASR Provider (`8f6bfa1`)
4. Real Captioning Provider (`eb25e05`)
5. Object Detection Provider (`db63f92`)
6. Reranker Provider (`e624966`, `7cdd3ee`)
7. Video audio extraction + ASR (`2773a0b`)
8. Unified real model smoke pack (`61ec706`)
9. Demo dataset pack and loader (`ee13ab8`)
10. Benchmark ablation reporting (`a800469`)
11. Similar search (`f91e996`)
12. Video timeline navigation (`af74ca8`)
13. Background ingestion jobs (`d83bb5c`)
14. Upload validation hardening (`cce9134`)

## Possible next phases

### Option A: Real model runtime smoke tests

All provider smoke scripts require Python 3.11+ and optional dependencies. To verify real runtime:

1. Install Python 3.11+.
2. Install optional dependency groups: `pip install -e ".[embeddings,ocr,asr,captioning,object-detection,reranker]"`.
3. Run each smoke script with `--strict`.
4. Verify real model inference works end-to-end.

### Option B: Qdrant version alignment

- Current: client 1.18.0 vs server 1.12.4.
- Action: upgrade `qdrant/qdrant` image in docker-compose.yml to match client.
- Risk: may require re-indexing existing data.

### Option C: Eval sample alignment

- Current: eval.sample.json references video_00012 which is not ingested.
- Action: either ingest matching video sample or update eval sample to match demo asset.
- Risk: changing eval sample may affect benchmark comparability.

### Option D: Production hardening

- Health check improvements.
- Error handling refinements.
- Logging/monitoring.
- Rate limiting.
- Security hardening.

### Option E: Frontend UI polish

- Search result display improvements.
- Video/audio player integration.
- Evidence inspection UI.

## Recommendation

The most impactful next step is **Option A: Real model runtime smoke tests** to validate that the optional real providers actually work end-to-end. This requires Python 3.11+ environment setup.

If Python 3.11+ is not available, **Option C: Eval sample alignment** is low-risk and improves demo quality.

## BLOCKER

Current blocker: NONE.
