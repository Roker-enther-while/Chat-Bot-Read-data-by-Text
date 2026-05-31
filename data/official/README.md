# Official AI Challenge 2026 Multimedia Dataset

Place the official AI Challenge 2026 multimedia dataset here when provided by the organizers.

Do not commit large official media files.

## Expected structure

When the official dataset is provided, place it under this directory:

```text
data/official/
├── images/
├── videos/
├── audio/
├── text/
└── manifest.json (if provided)
```

## Configuration

Set in `.env`:

```text
DATA_SOURCE_MODE=official
OFFICIAL_DATA_ROOT=data/official
```

## Notes

- This directory is the PRIMARY data source for final evaluation and demo.
- The generated demo data in `data/demo/` and `data/demo_live/` is only for local smoke testing.
- Do not replace official data with generated demo data.
