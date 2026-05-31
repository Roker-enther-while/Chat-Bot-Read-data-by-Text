# VietMIRA

Vietnamese Multimedia Intelligent Retrieval Assistant.

VietMIRA is a local-first multimedia retrieval system for image, video, audio, and text collections. It supports two competition workflows:

- Interactive mode: users search and inspect evidence through the Next.js UI.
- Auto mode: external systems call the API and receive top-k JSON answers.

The MVP is designed to run without GPU or heavy model downloads. OCR, captioning, embeddings, ASR, and reranking are deterministic mock implementations behind replaceable interfaces.

## Architecture

```text
User query
  -> QueryPlanner
  -> Retriever set selected by modality
  -> RRF fusion
  -> EvidenceValidator
  -> AnswerComposer
  -> UI result grid or auto JSON response
```

Services:

- Backend: FastAPI, SQLAlchemy, Alembic, pytest.
- Frontend: Next.js, TypeScript, Tailwind CSS.
- Metadata DB: PostgreSQL.
- Vector DB: Qdrant, optional/degraded in local tests.
- Queue/cache: Redis scaffold.
- Storage: local filesystem under `data/raw` and `data/processed`; MinIO is configured in Docker Compose for future object storage.

## Requirements

- Python 3.11+ for Docker images. Local tests in this workspace were run with Python 3.10.
- Node.js compatible with the installed Next.js toolchain.
- Docker Desktop for full Compose runtime.

Docker daemon note: if Docker Desktop is stopped, `docker compose up --build` cannot be verified. This is tracked as an environment limitation, not a code failure.

## Environment

Copy `.env.example` to `.env` for local overrides:

```bash
cp .env.example .env
```

Important variables:

- `DATABASE_URL`
- `QDRANT_URL`
- `REDIS_URL`
- `STORAGE_ROOT`
- `PROCESSED_ROOT`
- `IMAGE_COLLECTION_NAME`
- `TEXT_COLLECTION_NAME`
- `AUDIO_COLLECTION_NAME`
- `OCR_PROVIDER`
- `OCR_LANGUAGE`
- `OCR_USE_GPU`
- `OCR_FALLBACK_TO_MOCK`
- `ASR_PROVIDER`
- `ASR_MODEL`
- `ASR_LANGUAGE`
- `ASR_DEVICE`
- `ASR_FALLBACK_TO_MOCK`
- `CAPTIONING_PROVIDER`
- `CAPTIONING_MODEL`
- `CAPTIONING_DEVICE`
- `CAPTIONING_FALLBACK_TO_MOCK`
- `CAPTIONING_MAX_NEW_TOKENS`
- `OBJECT_DETECTION_PROVIDER`
- `OBJECT_DETECTION_MODEL`
- `OBJECT_DETECTION_DEVICE`
- `OBJECT_DETECTION_CONFIDENCE_THRESHOLD`
- `OBJECT_DETECTION_FALLBACK_TO_MOCK`
- `RERANKER_PROVIDER`
- `RERANKER_MODEL`
- `RERANKER_DEVICE`
- `RERANKER_TOP_K`
- `RERANKER_FALLBACK_TO_MOCK`
- `VIDEO_EXTRACT_AUDIO`
- `VIDEO_AUDIO_ASR_ENABLED`
- `VIDEO_AUDIO_SAMPLE_RATE`
- `VIDEO_AUDIO_OUTPUT_FORMAT`
- `IMAGE_EMBEDDING_PROVIDER`
- `TEXT_EMBEDDING_PROVIDER`
- `IMAGE_EMBEDDING_MODEL`
- `TEXT_EMBEDDING_MODEL`
- `EMBEDDING_DEVICE`
- `EMBEDDING_FALLBACK_TO_MOCK`
- `NEXT_PUBLIC_API_BASE_URL`
- `DATA_SOURCE_MODE`
- `OFFICIAL_DATA_ROOT`
- `DEMO_DATA_ROOT`

No API keys are hard-coded.

## Data Sources

### Primary data source

The intended primary dataset is the official AI Challenge 2026 multimedia dataset released by the organizers.

Current status:
- Dataset name: **NEED_CONFIRMATION**
- Download URL: **NEED_CONFIRMATION**
- Access method: **NEED_CONFIRMATION**
- Expected modalities: image, video, audio, text
- Used for final evaluation/demo: YES, when available

When the official dataset is provided, place it under `data/official/` and set:

```text
DATA_SOURCE_MODE=official
OFFICIAL_DATA_ROOT=data/official
```

### Local demo data source

Used only for local smoke/demo testing:

- `data/demo/` — sample manifest and queries
- `data/demo_live/` — generated demo data for UI testing

This data is **not** a replacement for the official contest dataset.

Set in `.env`:

```text
DATA_SOURCE_MODE=demo
DEMO_DATA_ROOT=data/demo_live
```

## Run With Docker Compose

```bash
docker compose up --build
```

Services:

- Backend API: http://localhost:8000/api/v1/health
- Frontend: http://localhost:3000
- Qdrant dashboard: http://localhost:6333/dashboard
- MinIO console: http://localhost:9001

## Local Development

Backend:

```bash
cd backend
python -m pip install -e ".[dev]"
pytest
alembic upgrade head --sql
```

Frontend:

```bash
cd frontend
npm install
npm run lint
npm run build
```

Repo-level verification used for this MVP:

```bash
pytest
cd backend && alembic upgrade head --sql
cd .. && docker compose config --quiet
cd frontend && npm run lint && npm run build && npm audit --omit=dev
```

## Upload Media

```bash
curl -X POST "http://localhost:8000/api/v1/assets/upload" \
  -F "file=@sample.jpg" \
  -F "language_hint=vi" \
  -F "source=local_test"
```

Uploaded files are stored under:

```text
data/raw/{asset_id}/{safe_filename}
```

Supported upload extensions:

- Images: `.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`
- Videos: `.mp4`, `.avi`, `.mov`, `.mkv`, `.webm`
- Audio: `.wav`, `.mp3`, `.m4a`, `.flac`, `.ogg`
- Text/documents: `.txt`, `.json`, `.csv`, `.md`, `.pdf`, `.docx`

`.pdf` and `.docx` uploads are accepted as assets, but ingestion returns `not_supported_yet` in this MVP.

## Ingest Media

Image/video/audio/text ingestion uses one endpoint:

```bash
curl -X POST "http://localhost:8000/api/v1/assets/{asset_id}/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "extract_keyframes": true,
    "run_ocr": true,
    "run_asr": true,
    "run_captioning": true,
    "run_object_detection": true,
    "index_after_processing": true
  }'
```

Implemented ingestion:

- Image: width/height, one image segment, mock OCR/caption evidence, deterministic image embedding.
- Video: OpenCV metadata, interval keyframes under `data/processed/{asset_id}/keyframes`, timestamped `video_frame` segments, mock OCR/caption/transcript evidence.
- Audio: one audio segment with deterministic mock ASR transcript.
- Text: `.txt`, `.md`, `.json`, `.csv` parsing, deterministic chunking, `text_chunk` evidence.

Qdrant indexing is attempted when enabled. If Qdrant is unavailable, ingestion returns `completed_with_warnings` instead of crashing.

## OCR Provider

Default OCR remains deterministic mock:

```bash
OCR_PROVIDER=mock
```

Optional PaddleOCR support can be enabled without changing ingestion APIs:

```bash
cd backend
python -m pip install -e ".[ocr]"
OCR_PROVIDER=paddleocr
OCR_LANGUAGE=vi
OCR_USE_GPU=false
OCR_FALLBACK_TO_MOCK=true
```

Behavior:

- `OCR_PROVIDER=mock`: uses `MockOCRModel`, the default deterministic filename-based OCR.
- `OCR_PROVIDER=paddleocr`: tries to import and run PaddleOCR.
- If PaddleOCR is missing and `OCR_FALLBACK_TO_MOCK=true`, ingestion falls back to `MockOCRModel`.
- If PaddleOCR is missing and `OCR_FALLBACK_TO_MOCK=false`, startup/model creation raises a controlled configuration error.
- `OCR_USE_GPU=true` is only useful when PaddleOCR and GPU runtime dependencies are installed on the host/container.

## ASR Provider

Default ASR remains deterministic mock:

```bash
ASR_PROVIDER=mock
```

Optional Whisper support can be enabled without changing ingestion APIs:

```bash
cd backend
python -m pip install -e ".[asr]"
ASR_PROVIDER=whisper
ASR_MODEL=base
ASR_LANGUAGE=vi
ASR_DEVICE=cpu
ASR_FALLBACK_TO_MOCK=true
```

Behavior:

- `ASR_PROVIDER=mock`: uses `MockASRModel`, the default deterministic filename-based ASR.
- `ASR_PROVIDER=whisper`: tries to import and run OpenAI Whisper.
- If Whisper is missing and `ASR_FALLBACK_TO_MOCK=true`, ingestion falls back to `MockASRModel`.
- If Whisper is missing and `ASR_FALLBACK_TO_MOCK=false`, startup/model creation raises a controlled configuration error.
- `ASR_MODEL` accepts any Whisper model name: `tiny`, `base`, `small`, `medium`, `large`.
- `ASR_LANGUAGE=vi` forces Vietnamese transcription. Leave empty for auto-detection.
- `ASR_DEVICE=cpu` is the safest default. GPU use requires a compatible PyTorch/CUDA runtime.
- First run downloads Whisper model weights (~140MB for `base`).

Smoke test real ASR without Docker or Qdrant:

```bash
python scripts/smoke_real_asr.py
python scripts/smoke_real_asr.py --audio path/to/sample.wav
```

The smoke script requires Python 3.11+ and `backend[asr]`.

## Captioning Provider

Default captioning remains deterministic mock:

```bash
CAPTIONING_PROVIDER=mock
```

Optional BLIP/Transformers VLM support can be enabled without changing ingestion APIs:

```bash
cd backend
python -m pip install -e ".[captioning]"
CAPTIONING_PROVIDER=transformers_vlm
CAPTIONING_MODEL=Salesforce/blip-image-captioning-base
CAPTIONING_DEVICE=cpu
CAPTIONING_FALLBACK_TO_MOCK=true
CAPTIONING_MAX_NEW_TOKENS=64
```

Behavior:

- `CAPTIONING_PROVIDER=mock`: uses `MockCaptioningModel`, the default deterministic filename-based captioning.
- `CAPTIONING_PROVIDER=transformers_vlm`: tries to import and run Transformers VLM (BLIP).
- If Transformers/Torch is missing and `CAPTIONING_FALLBACK_TO_MOCK=true`, ingestion falls back to `MockCaptioningModel`.
- If Transformers/Torch is missing and `CAPTIONING_FALLBACK_TO_MOCK=false`, startup/model creation raises a controlled configuration error.
- `CAPTIONING_MODEL` accepts any HuggingFace image captioning model name.
- `CAPTIONING_DEVICE=cpu` is the safest default. GPU use requires a compatible PyTorch/CUDA runtime.
- `CAPTIONING_MAX_NEW_TOKENS` controls caption length. Default 64 is sufficient for most images.
- First run downloads model weights (~990MB for `Salesforce/blip-image-captioning-base`).

Smoke test real captioning without Docker or Qdrant:

```bash
python scripts/smoke_real_captioning.py
python scripts/smoke_real_captioning.py --image path/to/sample.jpg
```

The smoke script requires Python 3.11+ and `backend[captioning]`.

## Object Detection Provider

Default object detection remains deterministic mock:

```bash
OBJECT_DETECTION_PROVIDER=mock
```

Optional YOLO support can be enabled without changing ingestion APIs:

```bash
cd backend
python -m pip install -e ".[object-detection]"
OBJECT_DETECTION_PROVIDER=yolo
OBJECT_DETECTION_MODEL=yolov8n.pt
OBJECT_DETECTION_DEVICE=cpu
OBJECT_DETECTION_CONFIDENCE_THRESHOLD=0.25
OBJECT_DETECTION_FALLBACK_TO_MOCK=true
```

Behavior:

- `OBJECT_DETECTION_PROVIDER=mock`: uses `MockObjectDetectionModel`, the default deterministic filename-based detection.
- `OBJECT_DETECTION_PROVIDER=yolo`: tries to import and run Ultralytics YOLO.
- If YOLO is missing and `OBJECT_DETECTION_FALLBACK_TO_MOCK=true`, ingestion falls back to `MockObjectDetectionModel`.
- If YOLO is missing and `OBJECT_DETECTION_FALLBACK_TO_MOCK=false`, startup/model creation raises a controlled configuration error.
- `OBJECT_DETECTION_MODEL` accepts any Ultralytics YOLO model name: `yolov8n.pt`, `yolov8s.pt`, `yolov8m.pt`, etc.
- `OBJECT_DETECTION_CONFIDENCE_THRESHOLD` filters low-confidence detections. Default 0.25.
- `OBJECT_DETECTION_DEVICE=cpu` is the safest default. GPU use requires a compatible PyTorch/CUDA runtime.
- First run downloads model weights (~6MB for `yolov8n.pt`).
- Detected objects are stored in `Segment.objects` and used by `ObjectRetriever` for search.
- Mock model extracts labels from filenames containing tokens like `person`, `motorbike`, `car`, `dog`, `cat`, `signboard`.

Smoke test real object detection without Docker or Qdrant:

```bash
python scripts/smoke_real_object_detection.py
python scripts/smoke_real_object_detection.py --image path/to/sample.jpg
```

The smoke script requires Python 3.11+ and `backend[object-detection]`.

## Reranker Provider

Default reranker is no-op (pass-through):

```bash
RERANKER_PROVIDER=none
```

Optional CrossEncoder reranker can be enabled to improve ranking after hybrid retrieval:

```bash
cd backend
python -m pip install -e ".[reranker]"
RERANKER_PROVIDER=cross_encoder
RERANKER_MODEL=cross-encoder/ms-marco-MiniLM-L-6-v2
RERANKER_DEVICE=cpu
RERANKER_TOP_K=50
RERANKER_FALLBACK_TO_MOCK=true
```

Behavior:

- `RERANKER_PROVIDER=none`: uses `NoOpReranker`, returns candidates unchanged.
- `RERANKER_PROVIDER=mock`: uses `MockReranker`, deterministic term-overlap boosting.
- `RERANKER_PROVIDER=cross_encoder`: tries to import and run sentence-transformers CrossEncoder.
- If CrossEncoder is missing and `RERANKER_FALLBACK_TO_MOCK=true`, search falls back to `MockReranker`.
- If CrossEncoder is missing and `RERANKER_FALLBACK_TO_MOCK=false`, raises a controlled configuration error.
- `RERANKER_MODEL` accepts any sentence-transformers CrossEncoder model name.
- `RERANKER_TOP_K` controls how many candidates are sent to the reranker.
- `RERANKER_DEVICE=cpu` is the safest default. GPU use requires a compatible PyTorch/CUDA runtime.
- First run downloads model weights (~80MB for `ms-marco-MiniLM-L-6-v2`).
- Reranker preserves `component_scores` from fusion; only final ranking order changes.

Smoke test real reranker without Docker or Qdrant:

```bash
python scripts/smoke_real_reranker.py
python scripts/smoke_real_reranker.py --query "person riding a motorbike"
```

The smoke script requires Python 3.11+ and `backend[reranker]`.

## Embedding Providers

Default embeddings remain deterministic mocks:

```bash
IMAGE_EMBEDDING_PROVIDER=mock
TEXT_EMBEDDING_PROVIDER=mock
```

Optional real providers use `sentence-transformers`:

```bash
cd backend
python -m pip install -e ".[embeddings]"

IMAGE_EMBEDDING_PROVIDER=clip
IMAGE_EMBEDDING_MODEL=sentence-transformers/clip-ViT-B-32
TEXT_EMBEDDING_PROVIDER=sentence_transformers
TEXT_EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
EMBEDDING_DEVICE=cpu
EMBEDDING_FALLBACK_TO_MOCK=true
```

Notes:

- First run can be slow because model weights may download.
- `EMBEDDING_DEVICE=cpu` is the safest default. GPU use requires a compatible PyTorch/CUDA runtime.
- Real model vector dimensions are read from the loaded model output; mock dimensions still use `IMAGE_EMBEDDING_DIM` and `TEXT_EMBEDDING_DIM`.
- Keep Qdrant collection names aligned with provider and dimension. If an existing collection was created with a different vector size, create a new collection name or recreate the old collection before indexing.
- If `sentence-transformers` is missing and `EMBEDDING_FALLBACK_TO_MOCK=true`, VietMIRA falls back to deterministic mock embeddings. With fallback disabled, provider creation raises a controlled configuration error.

Smoke test real providers without Docker or Qdrant:

```bash
python scripts/smoke_real_embeddings.py
```

The smoke script requires Python 3.11+, `backend[embeddings]`, and internet access on first run so Hugging Face model weights can be downloaded into the local model cache.

## Interactive Search

```bash
curl -X POST "http://localhost:8000/api/v1/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tim canh nguoi mac ao do dung gan xe may",
    "mode": "interactive",
    "top_k": 10,
    "filters": {"asset_type": ["image", "video"]}
  }'
```

Search response includes:

- `parsed_query`: rule-based planner output.
- `component_scores`: retriever-level scores.
- `matched_evidence`: caption, OCR, transcript, objects, audio events, and text evidence.
- `validation`: modality evidence checks, missing conditions, validation score.
- `explanation`: evidence-based explanation without hallucinated fields.

Retrievers:

- `TextSparseRetriever`
- `OCRRetriever`
- `TranscriptRetriever`
- `ObjectRetriever`
- `ImageTextRetriever`
- `MetadataRetriever`
- `AudioEventRetriever`
- `TemporalRetriever`

Fusion uses Reciprocal Rank Fusion. Search logs persist parsed query, retriever outputs, final results, and latency.

## Frontend UI

Set:

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
```

The UI provides:

- Backend health and local asset list.
- Search input, top-k, asset type, and modality focus controls.
- Parsed query viewer.
- Result grid with score, timestamps, validation score, and missing evidence badges.
- Evidence panel with captions, OCR, transcript, text, objects, audio events, validation, and explanation.
- Video player that opens `/api/v1/assets/{asset_id}/media` and seeks to `timestamp_start`.
- Auto mode panel for `/api/v1/auto/search`.

## Auto Challenge Mode

```bash
curl -X POST "http://localhost:8000/api/v1/auto/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query_id": "q_001",
    "query": "Find a person in a red shirt near a motorbike.",
    "top_k": 10,
    "return_format": "challenge_json",
    "speed_mode": "balanced"
  }'
```

Batch and export:

```bash
python scripts/batch_search.py --queries data/queries.sample.json --api-url http://localhost:8000 --output reports/answers.json
python scripts/export_submission.py --answers reports/answers.json --output reports/challenge_submission.json
```

## Evaluation

```bash
python scripts/run_eval.py --queries data/eval.sample.json --api-url http://localhost:8000 --top-k 10 --output-dir reports
```

Metrics:

- `Recall@1`
- `Recall@5`
- `Recall@10`
- `MRR`
- `latency_avg`
- `latency_p50`
- `latency_p95`

Reports:

- `reports/eval_report.json`
- `reports/eval_report.csv`
- `reports/eval_predictions.json`

## Known Limitations

- Docker end-to-end runtime remains pending until the Docker daemon is available.
- OCR defaults to deterministic mock; PaddleOCR is optional and not installed by default.
- ASR defaults to deterministic mock; Whisper is optional and not installed by default.
- Captioning defaults to deterministic mock; Transformers VLM (BLIP) is optional and not installed by default.
- Object detection defaults to deterministic mock; YOLO is optional and not installed by default.
- Reranker defaults to no-op; CrossEncoder is optional and not installed by default.
- Embeddings default to deterministic mocks; sentence-transformers providers are optional and not installed by default.
- Video audio extraction is MVP-level; real audio extraction requires ffmpeg/moviepy.
- Vietnamese captions may require a different model or translation step; default BLIP generates English captions.
- Mock object detection only recognizes objects from filename tokens; real images without descriptive filenames will get empty objects.
- Qdrant indexing/search degrades safely when Qdrant is unavailable.
- Video ingestion uses fixed-interval keyframes, not scene-boundary detection.
- Temporal reasoning is MVP rule-based.
- Upload size limits are not enforced by application-level config yet.
- `.pdf` and `.docx` ingestion is intentionally `not_supported_yet`.
- Evaluation validates API/metric plumbing, not real model quality.

## Documentation

- `docs/architecture.md`
- `docs/api.md`
- `docs/data_schema.md`
- `docs/evaluation.md`
- `KNOWN_LIMITATIONS.md`
- `NOTICE.md`
