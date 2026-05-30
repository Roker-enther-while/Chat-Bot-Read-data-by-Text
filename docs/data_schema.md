# Data Schema

Milestone 2 implements the PostgreSQL schema with SQLAlchemy models and Alembic migration `0001_initial_schema`.

## assets

| Column | Type | Notes |
|---|---|---|
| asset_id | TEXT | Primary key |
| asset_type | TEXT | Required |
| original_path | TEXT | Required |
| media_path | TEXT | Optional stored/served path |
| duration_seconds | DOUBLE PRECISION | Optional |
| width | INT | Optional |
| height | INT | Optional |
| fps | DOUBLE PRECISION | Optional |
| language_hint | TEXT | Optional |
| source | TEXT | Optional |
| created_at | TIMESTAMP | Defaults to now |
| metadata | JSONB | Defaults to `{}`; mapped in Python as `metadata_json` |

## segments

| Column | Type | Notes |
|---|---|---|
| segment_id | TEXT | Primary key |
| asset_id | TEXT | References `assets.asset_id` |
| segment_type | TEXT | Required |
| start_time | DOUBLE PRECISION | Optional |
| end_time | DOUBLE PRECISION | Optional |
| representative_frame_path | TEXT | Optional |
| caption_vi | TEXT | Optional |
| caption_en | TEXT | Optional |
| transcript | TEXT | Optional |
| ocr_text | TEXT | Optional |
| objects | JSONB | Defaults to `[]` |
| audio_events | JSONB | Defaults to `[]` |
| metadata | JSONB | Defaults to `{}`; mapped in Python as `metadata_json` |
| created_at | TIMESTAMP | Defaults to now |

## evidence_items

| Column | Type | Notes |
|---|---|---|
| evidence_id | TEXT | Primary key |
| segment_id | TEXT | References `segments.segment_id` |
| evidence_type | TEXT | Required |
| content | TEXT | Optional |
| confidence | DOUBLE PRECISION | Optional |
| bbox | JSONB | Optional |
| timestamp_start | DOUBLE PRECISION | Optional |
| timestamp_end | DOUBLE PRECISION | Optional |
| model_name | TEXT | Optional |
| created_at | TIMESTAMP | Defaults to now |

## search_logs

| Column | Type | Notes |
|---|---|---|
| search_id | TEXT | Primary key |
| query | TEXT | Required |
| parsed_query | JSONB | Optional |
| retriever_outputs | JSONB | Optional |
| final_results | JSONB | Optional |
| latency_ms | INT | Optional |
| mode | TEXT | Optional |
| created_at | TIMESTAMP | Defaults to now |
