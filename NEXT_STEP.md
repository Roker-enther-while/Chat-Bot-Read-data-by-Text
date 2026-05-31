# NEXT_STEP.md — VietMIRA Next Execution Context

## PROJECT GOAL SNAPSHOT

VietMIRA is a multimedia retrieval MVP. Its final goal is to provide a working, Dockerized system where users can upload media/documents, ingest content into evidence segments, index/search it, run auto-search, evaluate retrieval, and export results.

The project must remain runnable with default mock providers while supporting optional real AI providers. Each real-model integration must be added safely through a provider/fallback pattern.

The current accepted project direction is not just to add models, but to preserve a reliable MVP and extend it phase by phase without breaking the upload → ingest → search → auto-search → eval → export flow.

## Current state

Latest confirmed state:

- Docker runtime verification: DONE.
- Object Detection provider: DONE.
- Branch: `phase-2-real-model-baseline`.
- Latest known object detection commit: `db63f92 feat: add configurable object detection provider`.
- Docker verification commit: `34abf5b fix: Docker runtime verification - CORS JSON format and alembic.ini in Dockerfile`.
- Earlier MVP commit: `0d7b0e8 feat: complete VietMIRA multimedia retrieval MVP`.
- Backend tests after object detection: `119 passed`.
- Frontend lint/build after object detection: OK.
- Docker compose config after object detection: OK.
- Object detection real smoke: clean exit because Python 3.10.6 is below Python 3.11+ requirement.
- Working tree after object detection was reported clean.
- Reranker work exists in stash and must be audited before applying.

Known stashes:

```text
stash@{0}: wip: reranker implementation
stash@{1}: wip: reranker provider config
Next phase
PHASE 3 — Reranker Provider

The next smallest safe step is to implement a configurable reranker provider.

This phase supports the final project goal by improving retrieval ranking after vector search while preserving the default MVP behavior when reranking is disabled.

Why this phase is next

The MVP and Docker runtime are verified. Object detection provider is already complete. Reranker is the next missing model/provider integration and is already partially present in stash. It should be completed as a separate, clean phase rather than mixed into previous verification commits.

Requirements
Audit first

Run:

git status
git stash list
git stash show --stat stash@{0}
git stash show --stat stash@{1}
git stash show -p stash@{0}
git stash show -p stash@{1}

Determine:

which stash contains reranker config
which stash contains reranker implementation
whether either stash contains out-of-scope changes
whether applying either stash conflicts with object detection commit

Do not apply stash blindly.

Config requirements

Add or verify these backend settings:

RERANKER_ENABLED
RERANKER_PROVIDER
RERANKER_MODEL
RERANKER_DEVICE
RERANKER_TOP_K
RERANKER_FALLBACK_TO_MOCK

Safe default intent:

RERANKER_ENABLED=false
RERANKER_PROVIDER=mock
RERANKER_FALLBACK_TO_MOCK=true

RERANKER_ENABLED=false is preferred so existing search behavior remains unchanged unless explicitly enabled.

Provider requirements

Implement or complete:

MockRerankerModel
CrossEncoderRerankerModel
get_reranker_model(settings)
deterministic mock output
fallback to mock if real provider dependency is missing and fallback is enabled
clear error if real provider dependency is missing and fallback is disabled
optional dependency group, likely backend[reranker]
no model download in tests
Search integration requirements

Integrate reranker only after the initial vector search candidate retrieval.

Rules:

rerank only top-K candidates
preserve all existing result fields
preserve existing search behavior when reranker disabled
do not remove evidence/metadata/snippet fields
add reranking data safely, preferably:
original_score or vector_score
rerank_score
final_score
reranker_provider
rank_before
rank_after

If schema changes are risky, place reranking fields inside metadata.

Smoke script requirement

Create:

scripts/smoke_real_reranker.py

Expected behavior:

python scripts/smoke_real_reranker.py
exits 0 in non-strict mode if optional dependency/model is missing
prints a clear reason
does not download real models by default
python scripts/smoke_real_reranker.py --strict
exits non-zero if real runtime dependency/model is missing
Tests required

Add/update tests for:

reranker config defaults
mock reranker deterministic behavior
mock reranker preserves items/metadata
reranker factory mock provider
cross-encoder missing dependency with fallback enabled
cross-encoder missing dependency with fallback disabled
search unchanged when reranker disabled
search with mock reranker adds rerank fields or metadata
regression: existing upload/ingest/search tests still pass
Verification required

Run all:

cd backend && python -m pytest -q
alembic upgrade head --sql
docker compose config --quiet
cd frontend && npm run lint
cd frontend && npm run build
python scripts/smoke_real_reranker.py

If one command fails:

inspect error
fix minimal root cause
rerun failed command
update AGENT_REPORT.md
Restrictions

Do not:

change Docker runtime verification scope
change object detection provider behavior
enable reranker by default if that changes existing search behavior
require real reranker dependencies by default
download models in tests
rewrite search pipeline broadly
apply unrelated stash changes
edit frontend unless backend/API schema compatibility requires it
modify previous commits
commit if verification fails
Done condition

Phase 3 is DONE only when:

reranker config exists
mock provider exists
cross-encoder provider exists or a clear optional stub exists
factory works
search integration is optional and disabled by default
tests pass
lint/build pass
compose config passes
smoke script exits cleanly
docs are updated
commit is created
push to origin/phase-2-real-model-baseline succeeds
AGENT_REPORT.md and PHASE_LOG.md are updated
Fallback / blocker conditions

Report BLOCKER if:

reranker stash conflicts cannot be safely resolved
stash contains mixed out-of-scope changes that cannot be separated
search expected behavior is ambiguous
existing search schema cannot safely carry rerank metadata
backend tests fail for unrelated causes that cannot be fixed safely
optional dependency strategy conflicts with project dependency policy

If blocked, do not commit partial work. Update AGENT_REPORT.md with exact evidence.
