# VietMIRA Demo Guide

## Data Sources

### Primary data source

The intended primary dataset is the official AI Challenge 2026 multimedia dataset released by the organizers.

Current status:
- Dataset name: **NEED_CONFIRMATION**
- Download URL: **NEED_CONFIRMATION**
- Access method: **NEED_CONFIRMATION**
- Expected modalities: image, video, audio, text
- Used for final evaluation/demo: YES, when available

When the official dataset is provided, place it under:

```text
data/official/
├── images/
├── videos/
├── audio/
├── text/
└── manifest.json (if provided)
```

Set in `.env`:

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

## Running the Demo

### With Docker Compose

```bash
docker compose up --build
```

Services:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Health: http://localhost:8000/api/v1/health

### Load demo data

```bash
# Upload and ingest demo assets via API
curl -X POST "http://localhost:8000/api/v1/assets/upload" \
  -F "file=@data/demo_live/images/person_motorbike_signboard.png" \
  -F "language_hint=vi"

curl -X POST "http://localhost:8000/api/v1/assets/{asset_id}/ingest" \
  -H "Content-Type: application/json" \
  -d '{"run_ocr": true, "run_captioning": true, "run_object_detection": true}'
```

### Search queries

Try these in the frontend UI or via API:

1. `Find a person near a motorbike` — returns image with detected objects
2. `Tim nguoi dung canh xe may` — Vietnamese variant
3. `Tim anh co bien hieu sua xe may` — signboard query
4. `Tim noi dung tai lieu noi ve doanh thu cua hang xe may` — text search

### Auto search (challenge mode)

```bash
curl -X POST "http://localhost:8000/api/v1/auto/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query_id": "q_001",
    "query": "Find a person near a motorbike",
    "top_k": 5,
    "return_format": "challenge_json",
    "speed_mode": "balanced"
  }'
```

## Notes

- Demo data is generated for local UI testing only
- Official AI Challenge 2026 dataset is the primary data source for final evaluation
- Do not commit large media files to the repository
- Mock providers are used by default; real providers require Python 3.11+ and optional dependencies
