# Known Limitations

- Docker runtime verification is blocked when Docker Desktop/daemon is unavailable.
- OCR defaults to deterministic mock behavior. PaddleOCR is optional and not installed in the default dependency set.
- `OCR_USE_GPU=true` requires a GPU-capable PaddleOCR/PaddlePaddle runtime installed outside the default MVP setup.
- Image/text embeddings default to deterministic mock behavior. sentence-transformers providers are optional and not installed in the default dependency set.
- Real embedding first run can be slow because model weights may download.
- Real embedding smoke requires Python 3.11+ and `backend[embeddings]`; the current Windows local shell used during development had Python 3.10.6, which blocks editable optional install by package metadata.
- Switching embedding providers can change vector dimensions; use a new Qdrant collection name or recreate the old collection if dimensions differ.
- Captioning, ASR, object detection, and reranking remain deterministic mock or placeholder implementations.
- Qdrant indexing and search degrade safely when Qdrant is unavailable.
- Video ingestion extracts fixed-interval keyframes rather than scene boundaries.
- Temporal reasoning is rule-based MVP logic.
- Upload size limits are not enforced by application-level config yet.
- `.pdf` and `.docx` ingestion is intentionally `not_supported_yet`.
- Evaluation validates API/metric plumbing, not real model quality.
