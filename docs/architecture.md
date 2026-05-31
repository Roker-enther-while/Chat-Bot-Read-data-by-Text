# Architecture

VietMIRA is a local-first multimedia retrieval assistant for images, videos, audio, and text.

## System Diagram

```text
Frontend Next.js
  -> FastAPI /api/v1
      -> PostgreSQL metadata and evidence
      -> Local media storage
      -> Qdrant vector collections
      -> Redis queue/cache scaffold
      -> MinIO optional object storage

Search request
  -> QueryPlanner
  -> modality retrievers
  -> Reciprocal Rank Fusion
  -> EvidenceValidator
  -> AnswerComposer
  -> SearchLog
  -> UI response or auto challenge response
```

## Component Responsibilities

- `backend/app/api`: HTTP routes for health, assets, ingestion, search, auto mode, and eval scaffold.
- `backend/app/db`: SQLAlchemy models, PostgreSQL session, CRUD helpers, Qdrant client wrapper.
- `backend/app/ingestion`: image, video, audio, and text processors.
- `backend/app/models`: replaceable model interfaces and deterministic mock implementations.
- `backend/app/search`: query planner, retrievers, fusion, validation, answer composition, and shared search service.
- `frontend/src`: interactive retrieval console.
- `scripts`: ingestion/evaluation/submission helper CLIs.

## Data Flow

1. Upload creates an `assets` row and stores the original file under `STORAGE_ROOT`.
2. Ingestion reads the file, creates `segments`, creates `evidence_items`, and attempts vector indexing.
3. Search uses a rule-based planner to select target modalities and retrievers.
4. Retriever outputs are fused with Reciprocal Rank Fusion.
5. Evidence validation marks missing modality conditions.
6. Answer composition returns evidence-first results and stores a `search_logs` row.

## Ingestion Flow

Image:

```text
asset image -> Pillow metadata -> image segment -> OCR/caption evidence -> image embedding -> image_frames_clip
```

Video:

```text
asset video -> OpenCV metadata -> interval keyframes -> video_frame segments -> OCR/caption/transcript evidence -> image_frames_clip
```

Audio:

```text
asset audio -> ASR transcript (mock or Whisper) -> audio segment -> transcript evidence -> audio_text_dense
```

Video audio extraction (when `VIDEO_EXTRACT_AUDIO=true` and `VIDEO_AUDIO_ASR_ENABLED=true`):

```text
asset video -> extract audio -> ASR transcript -> map to video_frame segments -> transcript evidence
```

Text:

```text
asset text -> parse txt/md/json/csv -> chunks -> text_chunk segments -> text_chunk evidence -> text_chunks_dense
```

If Qdrant is unavailable, processors return warnings and continue.

## Search Flow

1. `QueryPlanner` detects language, intent, target modalities, object filters, temporal hints, and metadata filters.
2. `SearchService` selects retrievers:
   - visual: image-text and object retrievers
   - OCR: OCR retriever
   - audio: transcript and audio-event retrievers
   - text: sparse text retriever
   - temporal: temporal retriever
   - metadata: metadata retriever
3. `TextSparseRetriever` is always included as fallback.
4. `reciprocal_rank_fusion` produces final ranked candidates with `component_scores`.
5. `EvidenceValidator` computes required evidence checks and missing conditions.
6. `AnswerComposer` returns `matched_evidence`, `validation`, and `explanation`.

## Auto Mode Flow

`POST /api/v1/auto/search` uses the same `SearchService` as interactive search and maps results to challenge JSON:

```text
query_id + query -> SearchService -> top-k SearchResult -> ranked answers
```

Speed modes:

- `fast`: fewer candidate retrievers.
- `balanced`: standard hybrid pipeline.
- `accurate`: larger candidate set with the same deterministic MVP models.

## Model Replacement Points

Current default implementations are deterministic mocks, except OCR now has an optional PaddleOCR provider, ASR has an optional Whisper provider, captioning has an optional Transformers VLM provider, and object detection has an optional YOLO provider:

- OCR: `backend/app/models/ocr.py`
  - `MockOCRModel`: default deterministic fallback.
  - `PaddleOCRModel`: optional real OCR provider selected with `OCR_PROVIDER=paddleocr`.
  - `get_ocr_model(settings)`: provider factory with fallback and configuration validation.
- ASR: `backend/app/models/asr.py`
  - `MockASRModel`: default deterministic fallback.
  - `WhisperASRModel`: optional real ASR provider selected with `ASR_PROVIDER=whisper`.
  - `get_asr_model(settings)`: provider factory with fallback and configuration validation.
- Captioning: `backend/app/models/captioning.py`
  - `MockCaptioningModel`: default deterministic fallback.
  - `TransformersCaptioningModel`: optional real captioning provider selected with `CAPTIONING_PROVIDER=transformers_vlm`.
  - `get_captioning_model(settings)`: provider factory with fallback and configuration validation.
- Object detection: `backend/app/models/object_detection.py`
  - `MockObjectDetectionModel`: default deterministic fallback (filename-based label extraction).
  - `YOLOObjectDetectionModel`: optional real object detection provider selected with `OBJECT_DETECTION_PROVIDER=yolo`.
  - `get_object_detection_model(settings)`: provider factory with fallback and configuration validation.
- Image/text embeddings: `backend/app/models/embedding.py`
  - `MockImageEmbeddingModel` and `MockTextEmbeddingModel`: default deterministic providers.
  - `SentenceTransformerImageEmbeddingModel`: optional CLIP-compatible image/text provider.
  - `SentenceTransformerTextEmbeddingModel`: optional text embedding provider.
  - `get_image_embedding_model(settings)` and `get_text_embedding_model(settings)`: provider factories with fallback and configuration validation.
- Reranking: `backend/app/models/reranker.py`
  - `NoOpReranker`: default pass-through (no reranking).
  - `MockReranker`: deterministic term-overlap boosting.
  - `CrossEncoderReranker`: optional real reranker selected with `RERANKER_PROVIDER=cross_encoder`.
  - `get_reranker_model(settings)`: provider factory with fallback and configuration validation.

Real VietOCR, Whisper/PhoWhisper, CLIP/SigLIP, BGE/e5, YOLO, or CrossEncoder integrations should replace these interfaces without changing route contracts. PaddleOCR, Whisper, Transformers VLM, YOLO, and CrossEncoder can already be enabled via optional dependency installation and environment variables.

## OCR Provider Configuration

```text
OCR_PROVIDER=mock|paddleocr
OCR_LANGUAGE=vi
OCR_USE_GPU=false
OCR_FALLBACK_TO_MOCK=true
```

Image and video processors resolve OCR through `get_ocr_model(settings)`. This keeps default tests and local development on mock OCR while allowing a real provider in configured environments.

## ASR Provider Configuration

```text
ASR_PROVIDER=mock|whisper
ASR_MODEL=base
ASR_LANGUAGE=vi
ASR_DEVICE=cpu
ASR_FALLBACK_TO_MOCK=true
```

Audio processor resolves ASR through `get_asr_model(settings)`. This keeps default tests and local development on mock ASR while allowing a real Whisper provider in configured environments.

## Captioning Provider Configuration

```text
CAPTIONING_PROVIDER=mock|transformers_vlm
CAPTIONING_MODEL=Salesforce/blip-image-captioning-base
CAPTIONING_DEVICE=cpu
CAPTIONING_FALLBACK_TO_MOCK=true
CAPTIONING_MAX_NEW_TOKENS=64
```

Image and video processors resolve captioning through `get_captioning_model(settings)`. This keeps default tests and local development on mock captioning while allowing a real Transformers VLM provider in configured environments.

## Object Detection Provider Configuration

```text
OBJECT_DETECTION_PROVIDER=mock|yolo
OBJECT_DETECTION_MODEL=yolov8n.pt
OBJECT_DETECTION_DEVICE=cpu
OBJECT_DETECTION_CONFIDENCE_THRESHOLD=0.25
OBJECT_DETECTION_FALLBACK_TO_MOCK=true
```

Image and video processors resolve object detection through `get_object_detection_model(settings)`. This keeps default tests and local development on mock object detection while allowing a real YOLO provider in configured environments. Detected objects are stored in `Segment.objects` and used by `ObjectRetriever` during search.

## Reranker Provider Configuration

```text
RERANKER_PROVIDER=none|mock|cross_encoder
RERANKER_MODEL=cross-encoder/ms-marco-MiniLM-L-6-v2
RERANKER_DEVICE=cpu
RERANKER_TOP_K=50
RERANKER_FALLBACK_TO_MOCK=true
```

Search service resolves reranker through `get_reranker_model(settings)`. This keeps default tests and local development on no-op reranking while allowing a real CrossEncoder provider in configured environments. Reranking runs after fusion and before result composition; `component_scores` from fusion are preserved.

## Embedding Provider Configuration

```text
IMAGE_EMBEDDING_PROVIDER=mock|clip
TEXT_EMBEDDING_PROVIDER=mock|sentence_transformers
IMAGE_EMBEDDING_MODEL=sentence-transformers/clip-ViT-B-32
TEXT_EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
EMBEDDING_DEVICE=cpu
EMBEDDING_FALLBACK_TO_MOCK=true
```

Image and video processors use the image embedding provider for images/keyframes. Audio and text processors use the text embedding provider. `ImageTextRetriever` embeds text with the image provider so visual text queries stay in the same vector space as image/keyframe vectors.

Mock vector dimensions are controlled by `IMAGE_EMBEDDING_DIM` and `TEXT_EMBEDDING_DIM`. Real provider dimensions are discovered from model output. Qdrant collection names should be changed or recreated if switching to a provider with a different dimension from an existing collection.

Local smoke testing for real providers:

```bash
python scripts/smoke_real_embeddings.py
```

This script instantiates both real embedding factories, embeds a short query and a generated Pillow image, and prints provider names, vector dimensions, vector previews, and vector norms. It does not require Qdrant or Docker. It does require Python 3.11+, optional `backend[embeddings]`, and model download access on first run.

## Operational Notes

- Unit tests use SQLite and temporary storage; they do not require Docker, PostgreSQL, Redis, Qdrant, or MinIO.
- Docker Compose config is valid, but full runtime requires Docker daemon.
- No API keys are hard-coded.
