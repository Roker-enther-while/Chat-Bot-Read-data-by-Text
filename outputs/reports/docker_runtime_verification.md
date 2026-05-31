# Docker Runtime Verification Report

**Date:** 2026-05-31
**Repo:** VietMIRA (F:\Tro-Ly-Ao\vietmira)
**Branch:** phase-2-real-model-baseline
**Latest commit:** 8f6bfa1 feat: add configurable ASR provider

---

## 1. Docker Version

| Component | Version |
|-----------|---------|
| Docker Engine | 29.4.0, build 9d7ad9f |
| Docker Compose | v5.1.1 |
| Docker Desktop | Running (PID 4572) |

## 2. Compose Services Status

| Service | Image | Status | Ports |
|---------|-------|--------|-------|
| postgres | postgres:16-alpine | ✅ healthy | 5432:5432 |
| qdrant | qdrant/qdrant:v1.12.4 | ✅ running | 6333:6333, 6334:6334 |
| redis | redis:7-alpine | ✅ healthy | 6379:6379 |
| minio | minio/minio:RELEASE.2025-04-22 | ✅ running | 9000:9000, 9001:9001 |
| backend | vietmira-backend (built) | ✅ healthy | 8000:8000 |
| frontend | vietmira-frontend (built) | ✅ running | 3000:3000 |

## 3. URLs

- **Frontend:** http://localhost:3000 (HTTP 200)
- **Backend API:** http://localhost:8000/api/v1
- **Backend Health:** http://localhost:8000/api/v1/health → `{"status":"ok","services":{"postgres":"ok","qdrant":"ok","redis":"ok","storage":"ok"}}`
- **Qdrant:** http://localhost:6333/healthz → passed
- **Minio:** http://localhost:9000

## 4. Bug Fixes Applied (Minimal, No Feature Added)

### Bug 1: `BACKEND_CORS_ORIGINS` JSON parse error
- **File:** `.env.example`
- **Issue:** `BACKEND_CORS_ORIGINS=http://localhost:3000` — pydantic-settings tries JSON decode for `list[str]` field before field_validator runs
- **Fix:** Changed to `BACKEND_CORS_ORIGINS=["http://localhost:3000"]`

### Bug 2: Missing `alembic.ini` in Docker image
- **File:** `backend/Dockerfile`
- **Issue:** `alembic.ini` not copied into Docker image, so `alembic upgrade head` fails
- **Fix:** Changed `COPY pyproject.toml ./` to `COPY pyproject.toml alembic.ini ./`

## 5. Database Migration

```
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade  -> 0001_initial_schema, initial schema
```

✅ Migration successful.

## 6. Demo Flow Results

### 6.1 Upload

```bash
curl -X POST http://localhost:8000/api/v1/assets/upload \
  -F "file=@test_sample.txt" -F "language_hint=vi" -F "source=demo"
```

**Result:**
```json
{
  "asset_id": "text_321f1fa6945a4eefbd52c2ef1fafb695",
  "status": "uploaded",
  "asset_type": "text",
  "original_filename": "test_sample.txt",
  "media_path": "text_321f1fa6945a4eefbd52c2ef1fafb695/test_sample.txt",
  "next_step": "run_ingestion"
}
```

✅ Upload successful.

### 6.2 Ingest

```bash
curl -X POST http://localhost:8000/api/v1/assets/text_321f1fa6945a4eefbd52c2ef1fafb695/ingest \
  -H "Content-Type: application/json" \
  -d '{"extract_keyframes":true,"run_ocr":true,"run_asr":true,"run_captioning":true,"run_object_detection":true,"index_after_processing":true}'
```

**Result:**
```json
{
  "asset_id": "text_321f1fa6945a4eefbd52c2ef1fafb695",
  "status": "completed",
  "segments_created": 1,
  "evidence_created": 1,
  "qdrant_indexed": true,
  "warnings": []
}
```

✅ Ingest successful. 1 segment, 1 evidence, indexed to Qdrant.

### 6.3 Search

```bash
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{"query":"noi dung thu nghiem","mode":"interactive","top_k":5}'
```

**Result:**
- search_id: `search_52634d7764e54cf29d639e770ce1517e`
- 1 result found: `text_321f1fa6945a4eefbd52c2ef1fafb695`
- score: 0.0328
- matched evidence: transcript + text
- latency: 11ms

✅ Search successful.

### 6.4 Auto Search

```bash
curl -X POST http://localhost:8000/api/v1/auto/search \
  -H "Content-Type: application/json" \
  -d '{"query":"VietMIRA thu nghiem","query_id":"q_demo_001","speed_mode":"balanced","top_k":5}'
```

**Result:**
- query_id: `q_demo_001`
- 1 answer: rank=1, asset_id=`text_321f1fa6945a4eefbd52c2ef1fafb695`
- evidence: transcript + text
- latency: 6ms

✅ Auto search successful.

### 6.5 Evaluation

```bash
python scripts/run_eval.py --queries data/eval.sample.json \
  --api-url http://localhost:8000 --output-dir reports/demo_eval --speed-mode balanced
```

**Result:**

| Metric | Value |
|--------|-------|
| Recall@1 | 0.0000 |
| Recall@5 | 0.0000 |
| Recall@10 | 0.0000 |
| MRR | 0.0000 |
| latency_avg | 20ms |
| latency_p50 | 20ms |
| latency_p95 | 20ms |
| total_queries | 1 |
| answered_queries | 1 |

Note: Recall=0 because eval.sample.json ground truth references asset `video_00012` which is not in the database. The eval pipeline itself works correctly.

✅ Evaluation script executed successfully.

### 6.6 Export Submission

```bash
python scripts/export_submission.py \
  --answers reports/demo_eval/eval_predictions.json \
  --output reports/demo_eval/challenge_submission.json
```

**Result:** `Wrote 1 submission rows to reports/demo_eval/challenge_submission.json`

✅ Export submission successful.

## 7. Verification Commands

| Command | Result |
|---------|--------|
| `pytest` (backend) | ✅ 101 passed, 4 warnings (2.40s) |
| `npm run lint` (frontend) | ✅ Clean |
| `npm run build` (frontend) | ✅ Compiled successfully (Turbopack) |
| `docker compose config --quiet` | ✅ Exit 0 |

## 8. Errors / Warnings

1. **Qdrant client version mismatch:** Client 1.18.0 vs Server 1.12.4 — warning only, no functional impact
2. **Eval sample recall=0:** Expected — ground truth asset `video_00012` not ingested in this demo run
3. **No remaining blocking errors**

## 9. Conclusion

All 6 Docker services start and run correctly. The full demo flow (upload → ingest → search → auto search → evaluation → export) completes end-to-end. Two minimal Docker runtime bugs were fixed (CORS JSON format, missing alembic.ini in Dockerfile).
