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

## CURRENT EXECUTION OBJECTIVE

Phase 2.5 — Configurable Object Detection Provider is DONE.

The next meaningful improvement is to add reranker for better ranking after hybrid retrieval.

Current problem:

- Hybrid retrieval combines multiple retrievers via RRF.
- But there is no reranking step to refine the final order.
- A reranker can improve ranking quality by considering query-document relevance.

## NEXT PHASE

**Phase 2.6 — Configurable Reranker Provider**

## WHY THIS PHASE EXISTS

Reranking directly supports the core project goal:

**return better ranked results for natural language queries**

It improves:

- ranking quality after hybrid retrieval
- relevance of top-k results
- evidence quality shown to users
- benchmark metrics (Recall@K, MRR)

## IMPLEMENTATION TARGET

Add:

```text
RERANKER_PROVIDER=none|mock|cross_encoder
```

Default must remain:

```text
RERANKER_PROVIDER=none
```

Do not make cross_encoder mandatory.

## REQUIRED CODE OUTCOME

After this phase:

- `backend/app/models/reranker.py` exists.
- It defines:
  - RerankerResult
  - RerankerModel
  - NoOpReranker
  - MockReranker
  - CrossEncoderReranker
  - get_reranker_model(settings)
- Search pipeline optionally applies reranking.
- Tests prove fallback behavior.
- Smoke script exists.

## VERIFICATION REQUIRED

Run:

```bash
pytest
alembic upgrade head --sql
docker compose config --quiet
npm run lint
npm run build
npm audit --omit=dev
python scripts/smoke_real_reranker.py --help
```

## DONE CONDITION

Only report DONE if:

- all required verification passes
- reranker default no-op works
- cross_encoder missing dependency fallback works
- search pipeline can apply reranking
- docs are updated
- commit is created

Expected commit:

```bash
git commit -m "feat: add configurable reranker provider"
```

## BLOCKER CONDITION

Do not block just because sentence-transformers is not installed.

Acceptable non-blocking cases:

- Docker daemon unavailable
- Python < 3.11 for real smoke
- sentence-transformers not installed
- CrossEncoder model cannot download

These are only blockers for real runtime smoke, not for Phase 2.6 implementation.

## AFTER THIS PHASE

Do not stop permanently after Phase 2.5.

After Phase 2.6 is DONE, continue to the next phase in this order unless the user instructs otherwise:

1. Phase 2.7 — Video Audio Extraction + ASR
2. Phase 2.8 — Real Model Runtime Smoke Pack
3. Phase 2.9 — Demo Dataset Pack
4. Phase 2.10 — Benchmark + Ablation Report
5. Phase 2.11 — Similar Search
6. Phase 2.12 — Timeline Navigation + Before/After Search
7. Phase 2.13 — Background Ingestion Jobs
8. Phase 2.14 — Upload Security + Limits
9. Phase 2.15 — Production Storage Mode with MinIO
10. Final Phase — Project Completion Audit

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
