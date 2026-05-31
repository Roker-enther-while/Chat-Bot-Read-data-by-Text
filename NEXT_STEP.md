# NEXT_STEP.md — What the agent must do next

## PROJECT GOAL SNAPSHOT

VietMIRA must become an evidence-based multimedia retrieval assistant.

The product is successful only if it can do this:

```text
User asks a natural language query
→ system searches image/video/audio/text
→ system returns ranked results
→ each result contains concrete evidence from the data
```

The system should not merely answer like a chatbot. It must retrieve actual multimedia evidence.

Example target query:

```text
Tìm đoạn video có người mặc áo đỏ đứng cạnh xe máy, sau đó có tiếng còi.
```

Expected useful output:

- asset_id
- segment_id
- timestamp_start
- timestamp_end
- preview frame
- caption evidence
- OCR evidence
- transcript/audio evidence
- object evidence
- validation
- explanation

## DATA SOURCE

### Primary data source

The intended primary dataset is the official AI Challenge 2026 multimedia dataset released by the organizers.

Current status:
- Dataset name: **NEED_CONFIRMATION**
- Download URL: **NEED_CONFIRMATION**
- Access method: **NEED_CONFIRMATION**
- Expected modalities: image, video, audio, text
- Used for final evaluation/demo: YES, when available

When the official dataset is provided, place it under `data/official/` and set `DATA_SOURCE_MODE=official`.

### Local demo data source

Used only for local smoke/demo testing:
- `data/demo/` — sample manifest and queries
- `data/demo_live/` — generated demo data for UI testing

This data is **not** a replacement for the official contest dataset.

## CURRENT EXECUTION OBJECTIVE

All implementation phases (2.5 through 2.15) are DONE.

The next meaningful step is to run the Final Phase — Project Completion Audit.

Current status:

- Phase 2.5 — Object Detection: DONE (`db63f92`)
- Phase 2.6 — Reranker: DONE (`e624966`, `7cdd3ee`)
- Phase 2.7 — Video Audio Extraction + ASR: DONE (`2773a0b`)
- Phase 2.8 — Real Model Smoke Pack: DONE (`61ec706`)
- Phase 2.9 — Demo Dataset Pack: DONE (`ee13ab8`)
- Phase 2.10 — Benchmark + Ablation Report: DONE (`a800469`)
- Phase 2.11 — Similar Search: DONE (`f91e996`)
- Phase 2.12 — Timeline Navigation: DONE (`af74ca8`)
- Phase 2.13 — Background Ingestion Jobs: DONE (`d83bb5c`)
- Phase 2.14 — Upload Security + Limits: DONE (`cce9134`)
- Phase 2.15 — MinIO Storage: DONE (`089cbc4`)

## NEXT PHASE

**Final Phase — Project Completion Audit**

## WHY THIS PHASE EXISTS

All features are implemented. The project needs a final verification pass to confirm everything works together and documentation is complete.

## VERIFICATION REQUIRED

Run:

```bash
pytest
alembic upgrade head --sql
docker compose config --quiet
npm run lint
npm run build
npm audit --omit=dev
python scripts/smoke_models.py --help
python scripts/run_benchmark.py --help
python scripts/load_demo_dataset.py --help
```

## DONE CONDITION

Only report DONE if:

- all required verification passes
- docs are updated and honest
- KNOWN_LIMITATIONS.md is honest
- AGENT_REPORT.md is final
- PHASE_LOG.md is final
- working tree is clean
- final commit exists

Expected commit:

```bash
git commit -m "docs: finalize project completion audit"
```

## BLOCKER CONDITION

Acceptable non-blocking cases:

- Docker daemon unavailable
- Python < 3.11 for real model smoke

These are only blockers for real runtime smoke, not for the Final Phase audit.

## AFTER THIS PHASE

After the Final Phase is DONE, the project is complete.

No more implementation phases are required unless the user requests new features.

Each phase must:

- stay scoped
- preserve mock/default/fallback behavior
- add tests
- update docs if behavior changes
- run verification
- update AGENT_REPORT.md
- update PHASE_LOG.md
- commit after verification passes

The agent may stop only when:

- the current phase is DONE and the user requested stop
- a real BLOCKER is documented
- the Final Phase is complete

## FINAL PROJECT DONE CONDITION

The project is DONE only when all required phases through the Final Phase are complete.

Final completion requires:

```text
pytest passes
alembic upgrade head --sql passes
docker compose config --quiet passes
frontend lint/build passes
npm audit has no critical issue
all CLI scripts have --help working
upload → ingest → search flow documented
auto search flow documented
evaluation flow documented
benchmark/ablation report generated or sample generation verified
docs are updated
KNOWN_LIMITATIONS.md is honest
AGENT_REPORT.md is final
PHASE_LOG.md is final
working tree is clean
final commit exists
```

If Docker daemon is unavailable, Docker runtime verification may remain documented as BLOCKED, but the agent must not falsely claim runtime pass.
