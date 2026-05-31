# CLAUDE.md — VietMIRA Agent Rules

## PROJECT CHARTER

### Project name

VietMIRA

### Core problem

VietMIRA is built to solve a multimedia retrieval workflow problem: users need to upload media/documents, ingest them into searchable evidence segments, search across indexed content, run auto-search, evaluate retrieval results, and export submissions in a reproducible local/Docker environment.

The system must support a staged AI-provider architecture where expensive or optional real models can be enabled later, while the default MVP remains runnable with safe mock providers.

### Original goal

INFERRED from project history: build a complete VietMIRA multimedia retrieval MVP that can be cloned, run locally, verified through tests/builds, and demonstrated end-to-end.

Original required user-visible flow:

1. Upload asset.
2. Ingest asset.
3. Segment/evidence creation.
4. Vector indexing/search.
5. Auto search.
6. Evaluation.
7. Export submission.

### Current accepted goal

Deliver a Dockerized, verifiable VietMIRA MVP with:

- backend + frontend runtime
- database/cache/vector/object storage services
- upload → ingest → search → auto search → evaluation → export flow
- provider-based AI model architecture
- default mock behavior preserved
- optional real provider integrations added phase by phase
- reproducible verification evidence
- clean git commits and pushed branch

### Final product goal

The final product should be a working multimedia retrieval platform that can be run with Docker Compose and demonstrated end-to-end. It should let a user upload assets, ingest them into evidence, search/retrieve relevant content, run auto-search, evaluate results, and export outputs.

### Success criteria

The project is considered successful when:

- Docker runtime starts all required services.
- Frontend and backend run successfully.
- Upload → ingest → search → auto search → evaluation → export works end-to-end.
- Test suite passes.
- Frontend lint/build passes.
- Docker Compose config validates.
- Database migrations validate.
- Default mock/fallback providers work without optional heavy model dependencies.
- Real providers are configurable and optional.
- Evidence reports are generated for runtime verification.
- New phases are small, separately verified, committed, and pushed.

### Required deliverables

Required deliverables known from current project history:

- Backend service.
- Frontend application.
- Docker Compose runtime.
- Postgres service.
- Qdrant vector service.
- Redis service.
- MinIO service.
- Upload/ingest/search/auto-search/eval/export workflow.
- Provider pattern for model integrations.
- Runtime verification reports:
  - `outputs/reports/docker_runtime_verification.md`
  - `outputs/metrics/docker_runtime_verification.json`
- Documentation:
  - `README.md`
  - `KNOWN_LIMITATIONS.md`
  - `docs/architecture.md`
- Agent continuity files:
  - `CLAUDE.md`
  - `NEXT_STEP.md`
  - `AGENT_REPORT.md`
  - `PHASE_LOG.md`

### Mandatory technical milestones already accepted

- MVP source verification.
- Docker runtime verification.
- Object Detection provider.
- Next: Reranker provider.

### Auxiliary / experimental / extension work

These are useful but not core MVP blockers unless the active phase requires them:

- Real YOLO runtime test.
- Real model smoke tests requiring Python 3.11+.
- Reranker score tuning.
- Qdrant server/client version alignment.
- Production hardening.
- Better aligned evaluation sample dataset.
- Real large-model provider runtime tests.

### Deprecated / removed goals

UNKNOWN. No explicit deprecated VietMIRA goal is known from the current history.

### Non-goals / out-of-scope

Unless a phase explicitly requests it, do not:

- build unrelated UI features
- refactor the entire backend/frontend
- replace the provider architecture
- make real model dependencies mandatory
- download large models during tests
- require GPU/real model runtime for default MVP
- rewrite previous commits
- change Docker runtime verification scope after it has passed
- mix this project with TCN-Attention-BiLSTM, delivery routing, BBC GoodFood, Smart Scheduler, or other user projects

### Hard constraints

- Work only inside the current repository.
- Preserve default mock behavior.
- Preserve fallback behavior.
- Keep optional real model integrations optional.
- Do not break Docker default runtime.
- Do not break existing upload/ingest/search/eval/export flow.
- Do not claim real model runtime has been verified unless it actually ran.
- Do not claim evaluation quality is high if ground truth sample was not ingested.
- Do not commit unverified work.
- Do not apply stash blindly.
- Do not mix out-of-scope changes into phase commits.

### Quality bar

A phase is acceptable only when:

- scope is small and clear
- tests cover new behavior
- old behavior is preserved
- required verification commands pass
- docs are updated if behavior/config changes
- smoke scripts exit cleanly
- commit message is phase-appropriate
- `AGENT_REPORT.md` and `PHASE_LOG.md` are updated

## WORKFLOW RULES

### Required reading before work

Before making changes, always read:

1. `CLAUDE.md`
2. `NEXT_STEP.md`
3. `AGENT_REPORT.md`
4. `PHASE_LOG.md`
5. relevant source files
6. relevant tests

If any of these files are missing, recreate them from known project state before continuing.

### Repo inspection before edits

Always inspect current repo state first:

```bash
git status
git branch --show-current
git log -3 --oneline

If the next phase involves stashed work, inspect stash before applying:

git stash list
git stash show --stat stash@{0}
git stash show --stat stash@{1}

Use patch inspection before applying:

git stash show -p stash@{0}
git stash show -p stash@{1}
Change policy
Do not edit outside the active phase scope.
Keep changes minimal.
Prefer additive provider modules/config/tests over broad refactors.
Preserve existing behavior when a feature is disabled.
If a feature is optional, default should not require its dependency.
If applying stash, apply only relevant files/changes.
If conflict is unsafe, stop and report BLOCKER.
Verification policy

Do not report DONE unless phase-specific verification passes.

For backend/provider phases, required baseline verification is:

cd backend && python -m pytest -q
alembic upgrade head --sql
docker compose config --quiet
cd frontend && npm run lint
cd frontend && npm run build

For Reranker phase, also run:

python scripts/smoke_real_reranker.py

If a command fails:

read the error
identify the smallest root-cause fix
fix only that scope
rerun the failed command
update AGENT_REPORT.md
Provider pattern rules

Every AI/model provider must follow the established provider pattern:

config lives in backend settings/config
default mock/disabled behavior is safe
real provider is optional
missing optional dependency:
falls back to mock if fallback enabled
raises clear error if fallback disabled
tests must not download real models
smoke scripts must support clean non-strict exit when optional dependencies are missing

Known providers already following this direction:

OCR
ASR
embedding
captioning
object detection

Current next provider:

reranker
Commit policy

Only commit after verification passes.

Before commit:

git status
git diff --stat

Use phase-specific commit message. Current next expected commit:

git commit -m "feat: add configurable reranker provider"

Push target:

git push origin phase-2-real-model-baseline

After push:

git status
git log -1 --oneline
Report/log update policy

At the end of every work session, update:

AGENT_REPORT.md
PHASE_LOG.md

If DONE, record:

files changed
commands run
verification result
commit hash
push result
remaining issues
next small step

If blocked, record:

exact command
exact error
attempted fixes
why continuing is unsafe
required human action
KNOWN PROJECT FACTS
Branches and commits

Known branch:

phase-2-real-model-baseline

Known commits:

0d7b0e8 feat: complete VietMIRA multimedia retrieval MVP
34abf5b fix: Docker runtime verification - CORS JSON format and alembic.ini in Dockerfile
db63f92 feat: add configurable object detection provider
Current next phase

Phase 3 — Reranker Provider.

Known remaining issues
Reranker provider is pending.
Reranker implementation/config are currently in stash:
stash@{0}: wip: reranker implementation
stash@{1}: wip: reranker provider config
Real YOLO runtime not verified because current local Python was reported as 3.10.6 while real smoke requires Python 3.11+.
Qdrant warning: client 1.18.0 vs server 1.12.4.
Eval sample recall was 0 because sample ground truth asset video_00012 had not been ingested.
