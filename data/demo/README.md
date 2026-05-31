# Demo Dataset

This directory contains sample data for testing VietMIRA.

## Structure

- `images/` — Sample images for testing
- `videos/` — Sample videos for testing
- `audio/` — Sample audio files for testing
- `text/` — Sample text files for testing
- `manifest.sample.json` — Sample manifest for loading demo data
- `queries.sample.json` — Sample queries for testing search

## Usage

1. Add your media files to the appropriate directories
2. Update `manifest.sample.json` with your file paths
3. Run the loader:

```bash
python scripts/load_demo_dataset.py --manifest data/demo/manifest.sample.json --api-url http://localhost:8000 --ingest
```

## Notes

- Do not commit large media files to the repository
- Use `.gitkeep` files to preserve empty directories
- The manifest format supports `expected_content` for validation
