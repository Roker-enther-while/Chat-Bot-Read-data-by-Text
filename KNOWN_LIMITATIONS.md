# Known Limitations

- Docker runtime verification is blocked when Docker Desktop/daemon is unavailable.
- OCR defaults to deterministic mock behavior. PaddleOCR is optional and not installed in the default dependency set.
- `OCR_USE_GPU=true` requires a GPU-capable PaddleOCR/PaddlePaddle runtime installed outside the default MVP setup.
- Captioning, image/text embeddings, ASR, object detection, and reranking remain deterministic mock or placeholder implementations.
- Qdrant indexing and search degrade safely when Qdrant is unavailable.
- Video ingestion extracts fixed-interval keyframes rather than scene boundaries.
- Temporal reasoning is rule-based MVP logic.
- Upload size limits are not enforced by application-level config yet.
- `.pdf` and `.docx` ingestion is intentionally `not_supported_yet`.
- Evaluation validates API/metric plumbing, not real model quality.
