# CLAUDE.md — VietMIRA Agent Charter

## TRUE PROJECT PURPOSE

VietMIRA is not a generic chatbot and not a CRUD demo.

VietMIRA is an evidence-based multimedia retrieval assistant for AI Challenge-style search tasks.

The system must help a user search large multimedia data using natural language and return concrete evidence from the dataset.

The core job is:

```text
natural language query
→ understand intent and modalities
→ retrieve from image/video/audio/text
→ rank candidates
→ validate evidence
→ return asset/segment/timestamp/evidence/explanation
```

A result is only useful if it points back to actual data evidence:

- image/frame preview
- video timestamp
- OCR text
- speech transcript
- caption
- detected objects
- text chunk
- validation result
- explanation

## FINAL PRODUCT GOAL

The final product should become a working Vietnamese-aware multimedia search assistant that supports:

- Interactive search through frontend UI.
- Automatic challenge API through `/api/v1/auto/search`.
- Image/video/audio/text ingestion.
- Query planning from Vietnamese/English natural language.
- Hybrid retrieval across visual, OCR, transcript, object, text, metadata, and temporal signals.
- Evidence-first answers.
- Evaluation and benchmark reports.

## WHAT MATTERS MOST

Do not optimize for looking complete.

Optimize for this:

**Can the system find the right multimedia moment and prove why it is right?**

Every phase must improve one of these:

- more real evidence extracted from data
- better retrieval quality
- better ranking
- better temporal/video browsing
- better benchmark measurement
- safer production execution

## FINAL PROJECT COMPLETION GOAL

The project is not considered finished after one provider or one phase.

VietMIRA is considered COMPLETE only when it can run as an evidence-based multimedia retrieval system with the following end-to-end capabilities:

1. Upload or load multimedia assets:
   - image
   - video
   - audio
   - text

2. Ingest and extract searchable evidence:
   - image captions
   - OCR text
   - detected objects
   - video keyframes
   - video timestamps
   - audio transcript
   - text chunks

3. Search with Vietnamese/English natural language queries.

4. Return ranked results with:
   - asset_id
   - segment_id
   - source_type
   - timestamp_start / timestamp_end when applicable
   - preview frame/image when applicable
   - matched_evidence
   - validation
   - explanation

5. Support both:
   - frontend interactive search
   - `/api/v1/auto/search` automatic challenge API

6. Provide evaluation:
   - Recall@K
   - MRR
   - latency
   - benchmark/ablation report

7. Provide production-ready basics:
   - safe upload limits
   - background ingestion jobs
   - storage abstraction
   - MinIO production storage mode
   - clear docs and known limitations

8. Pass final verification:
   - pytest
   - alembic SQL generation
   - docker compose config
   - frontend lint/build
   - npm audit
   - CLI help scripts
   - demo/evaluation flow
   - Docker runtime verification if daemon is available

The agent must not stop after Phase 2.5 unless instructed by the user or blocked by a real blocker.

After completing each phase, the agent must:
1. update AGENT_REPORT.md
2. update PHASE_LOG.md
3. commit if verification passes
4. move to the next required phase in PROJECT COMPLETION ROADMAP

## PROJECT COMPLETION ROADMAP

The required roadmap to finish the project is:

### Phase 2.5 — Configurable Object Detection Provider ✅
Purpose: populate object evidence for image/video search.

### Phase 2.6 — Configurable Reranker Provider ✅
Purpose: improve ranking quality after hybrid retrieval.

### Phase 2.7 — Video Audio Extraction + ASR ✅
Purpose: allow video speech/audio content to be searched through transcript evidence.

### Phase 2.8 — Real Model Runtime Smoke Pack ✅
Purpose: provide one command to check OCR, embeddings, ASR, captioning, object detection, and reranker providers.

### Phase 2.9 — Demo Dataset Pack ✅
Purpose: provide reproducible demo data structure and loader.

### Phase 2.10 — Benchmark + Ablation Report ✅
Purpose: measure retrieval quality by modality and prove improvements.

### Phase 2.11 — Similar Search ✅
Purpose: allow users to find visually/textually similar segments from a result.

### Phase 2.12 — Timeline Navigation + Before/After Search ✅
Purpose: improve video browsing and temporal search.

### Phase 2.13 — Background Ingestion Jobs ✅
Purpose: make ingestion robust for larger files and frontend polling.

### Phase 2.14 — Upload Security + Limits ✅
Purpose: harden file upload behavior for production-readiness.

### Phase 2.15 — Production Storage Mode with MinIO ✅
Purpose: support production object storage instead of only local filesystem.

### Final Phase — Project Completion Audit
Purpose: verify the entire system, docs, demo flow, benchmark, and commit/push final result.

The project is complete only after the Final Phase passes or has clearly documented blockers.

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

## CURRENT PRODUCT STATE

MVP is already complete.

The current phase is no longer about scaffolding. The system already has:

- backend
- frontend
- upload
- ingestion
- search
- auto API
- evaluation
- provider abstraction for OCR, embeddings, ASR, captioning

The current work is Phase 2: turning the mock-first system into a real-model-capable retrieval system.

## CURRENT NEXT PURPOSE

All implementation phases (2.5 through 2.15) are DONE.

The next concrete goal is:

**Run the Final Phase — Project Completion Audit to verify the entire system.**

Why this matters:

All features are implemented. The project needs a final verification pass to confirm everything works together and documentation is complete.

Therefore the next implementation target is:

**Final Phase — Project Completion Audit**

## SUCCESS CRITERIA FOR CURRENT NEXT PHASE

The Final Phase is successful when:

- pytest passes
- alembic upgrade head --sql passes
- docker compose config --quiet passes
- frontend lint/build passes
- npm audit has no critical issue
- all CLI scripts have --help working
- docs are updated
- KNOWN_LIMITATIONS.md is honest
- AGENT_REPORT.md is final
- PHASE_LOG.md is final
- working tree is clean
- final commit exists

## PROJECT CHARTER

### Project name

VietMIRA — Vietnamese Multimedia Intelligent Retrieval Assistant

Repository: `Roker-enther-while/Chat-Bot-Read-data-by-Text`  
Expected active branch for Phase 2 work: `phase-2-real-model-baseline`

### Core problem

VietMIRA was created to solve the AI Challenge-style problem:

> Build an intelligent virtual assistant that can analyze and retrieve deep information from large multimedia datasets including images, audio, video, and text.

The original challenge context is similar to international multimedia retrieval competitions such as Lifelog Search Challenge and Video Browser Showdown. The system must help users search a multimedia collection using natural language queries and return evidence-backed results such as frames, timestamps, OCR text, transcript snippets, captions, objects, and explanations.

### Hard constraints

- Default behavior must remain deterministic mock/fallback.
- Optional real model dependencies must not be required for normal tests.
- Tests must not require Docker daemon.
- Tests must not require Qdrant runtime.
- Tests must not require GPU.
- Tests must not require downloading large models.
- If optional dependency is missing and fallback is enabled, use mock fallback.
- If fallback is disabled, raise a controlled configuration error.
- Do not hard-code secrets.
- Do not break existing API responses unless the phase explicitly requires migration.
- Do not claim Docker runtime pass unless `docker compose up --build` actually succeeded.

### Quality bar

Every change must be:

- small
- scoped to the current phase
- tested
- documented when user-visible
- backward compatible where possible
- safe under missing optional dependencies
- verified by commands before reporting DONE

### Non-goals / out-of-scope

Do not treat the following as required for the current immediate phase unless explicitly stated:

- Production authentication.
- Full multi-user authorization.
- Perfect temporal reasoning.
- Full-scale million-frame performance optimization.
- Mandatory GPU execution.
- Mandatory real model execution in unit tests.
- Mandatory Docker runtime success if Docker daemon is unavailable.
- Real model quality claims without real smoke/benchmark evidence.
- Copying external code without license review and NOTICE update.

## WORKFLOW RULES

### Your job

Your job is not to add random features. Your job is to make VietMIRA better at finding the correct multimedia evidence for natural language queries.

A phase is valuable only if it improves evidence extraction, retrieval quality, ranking, evaluation, or production reliability.

### Repo boundary

Work only inside the current repo. Do not edit unrelated projects or global machine state except installing dependencies explicitly required by the current phase.

### Required reading before work

Before modifying code, always inspect repo state and read:

- CLAUDE.md
- NEXT_STEP.md
- AGENT_REPORT.md
- PHASE_LOG.md
- README.md
- KNOWN_LIMITATIONS.md
- Relevant source files for the phase

Do not rely only on prior chat history. Inspect actual files.

### Scope discipline

- Do only the current phase/task in NEXT_STEP.md.
- Do not implement later planned phases early.
- Do not refactor broadly unless required by the current phase.
- Do not add new services or dependencies unless explicitly required.
- Do not remove existing mock providers or fallback logic.

### Mock/fallback contract

Preserve these patterns:

- default provider is mock/no-op
- real provider is optional
- optional dependencies are imported lazily
- fallback behavior is configurable
- missing dependency must not break default tests
- unknown provider should raise controlled configuration error

Existing providers follow this pattern:

```text
OCR_PROVIDER=mock|paddleocr
IMAGE_EMBEDDING_PROVIDER=mock|clip
TEXT_EMBEDDING_PROVIDER=mock|sentence_transformers
ASR_PROVIDER=mock|whisper
CAPTIONING_PROVIDER=mock|transformers_vlm
OBJECT_DETECTION_PROVIDER=mock|yolo
```

The next provider should follow the same pattern:

```text
RERANKER_PROVIDER=none|mock|cross_encoder
```

### Verification rules

Do not report DONE unless verification has run.

For backend changes:

```bash
pytest
alembic upgrade head --sql
docker compose config --quiet
```

For frontend changes:

```bash
npm run lint
npm run build
npm audit --omit=dev
```

For new scripts:

```bash
python scripts/<script_name>.py --help
```

If Docker daemon is unavailable, this is an environment blocker for runtime verification, not necessarily a code failure. Still run:

```bash
docker compose config --quiet
```

### Debug rules

If a command fails:

1. Capture exact command and error.
2. Classify failure:
   - dependency
   - import/module path
   - database/migration
   - Docker daemon/environment
   - Docker Compose config
   - frontend lint/build
   - backend runtime
   - schema/API validation
   - test expectation mismatch
3. Apply the smallest safe fix.
4. Rerun the failed command.
5. Continue until pass or a real blocker is proven.

### BLOCKER rules

Only declare BLOCKER when the issue cannot be fixed within the current phase scope.

Known possible blockers:

- Docker daemon unavailable.
- Python version below 3.11 for real model smoke.
- Optional real model dependency unavailable.
- Model download/network unavailable.
- GPU unavailable.
- External service not running.

Use this format:

```text
BLOCKER:
- Reason:
- Evidence:
- Tried:
- Required action:
```

### Reporting rules

At the end of every work session, update:

- AGENT_REPORT.md
- PHASE_LOG.md

Report must include:

- current state
- done items
- changed files
- commands run
- verification result
- commit hash if any
- remaining issues
- risks
- next small step
- blocker status

### Commit rules

Commit only if the current phase requests it or the user asks.

Before commit:

```bash
git status
```

Commit only after verification passes or a documented blocker is accepted.

Expected commit format for current next phase:

```bash
git commit -m "feat: add configurable object detection provider"
```
