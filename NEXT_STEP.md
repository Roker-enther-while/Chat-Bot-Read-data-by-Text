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
Phase 2.6 — Configurable Reranker Provider is DONE.

The next meaningful improvement is to allow video speech/audio content to be searched through transcript evidence.

Current problem:

- Video ingestion creates mock transcripts.
- Real audio from video is not extracted or transcribed.
- This limits search quality for speech-based video queries.

## NEXT PHASE

**Phase 2.7 — Video Audio Extraction + ASR**

## WHY THIS PHASE EXISTS

Video audio extraction directly supports the core project goal:

**find multimedia evidence based on speech/audio content**

It enables queries like:

- "Tìm đoạn video có người nói về du lịch"
- "Find video where someone mentions motorbike"
- "Video có tiếng còi"

It improves:

- transcript evidence quality
- TranscriptRetriever for video
- search for speech-based queries
- benchmark quality

## IMPLEMENTATION TARGET

Add config:

```text
VIDEO_EXTRACT_AUDIO=true
VIDEO_AUDIO_ASR_ENABLED=true
VIDEO_AUDIO_SAMPLE_RATE=16000
VIDEO_AUDIO_OUTPUT_FORMAT=wav
```

## REQUIRED CODE OUTCOME

After this phase:

- VideoProcessor can extract audio from video.
- VideoProcessor runs ASR on extracted audio.
- Transcript evidence is stored for video segments.
- Search can find video by transcript content.
- Tests prove the flow works.

## VERIFICATION REQUIRED

Run:

```bash
pytest
alembic upgrade head --sql
docker compose config --quiet
```

## DONE CONDITION

Only report DONE if:

- all required verification passes
- video ingestion produces transcript evidence
- search can find video by transcript
- docs are updated
- commit is created

Expected commit:

```bash
git commit -m "feat: add video audio extraction and ASR ingestion"
```

## BLOCKER CONDITION

Acceptable non-blocking cases:

- Docker daemon unavailable
- Python < 3.11 for real ASR smoke
- ffmpeg not installed

These are only blockers for real runtime smoke, not for Phase 2.7 implementation.

## AFTER THIS PHASE

Do not stop permanently after Phase 2.5.

After Phase 2.7 is DONE, continue to the next phase in this order unless the user instructs otherwise:

1. Phase 2.8 — Real Model Runtime Smoke Pack
2. Phase 2.9 — Demo Dataset Pack
3. Phase 2.10 — Benchmark + Ablation Report
4. Phase 2.11 — Similar Search
5. Phase 2.12 — Timeline Navigation + Before/After Search
6. Phase 2.13 — Background Ingestion Jobs
7. Phase 2.14 — Upload Security + Limits
8. Phase 2.15 — Production Storage Mode with MinIO
9. Final Phase — Project Completion Audit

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
