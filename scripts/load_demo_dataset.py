import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Load demo dataset into VietMIRA.")
    parser.add_argument("--manifest", required=True, help="Path to manifest JSON file")
    parser.add_argument("--api-url", default="http://localhost:8000", help="API base URL")
    parser.add_argument("--ingest", action="store_true", help="Trigger ingestion after upload")
    parser.add_argument("--output", default="reports/demo_load_report.json", help="Output report path")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    manifest_path = Path(args.manifest)
    if not manifest_path.is_file():
        print(f"Error: Manifest file not found: {manifest_path}")
        sys.exit(1)

    with open(manifest_path) as f:
        manifest = json.load(f)

    manifest_dir = manifest_path.parent
    assets = manifest.get("assets", [])
    print(f"Found {len(assets)} assets in manifest")

    report = {"assets": [], "summary": {"uploaded": 0, "failed": 0, "ingested": 0}}

    for asset_def in assets:
        asset_path = manifest_dir / asset_def["path"]
        asset_type = asset_def.get("asset_type", "auto")
        language_hint = asset_def.get("language_hint", "vi")

        entry = {
            "hint": asset_def.get("asset_id_hint"),
            "path": str(asset_path),
            "type": asset_type,
            "status": "pending",
        }

        if not asset_path.is_file():
            entry["status"] = "file_not_found"
            entry["error"] = f"File not found: {asset_path}"
            report["assets"].append(entry)
            report["summary"]["failed"] += 1
            print(f"  SKIP: {asset_def['path']} - file not found")
            continue

        print(f"  Processing: {asset_def['path']} ({asset_type})")

        # In MVP, we just validate the file exists and report
        # Real implementation would use requests to upload via API
        entry["status"] = "validated"
        entry["file_size"] = asset_path.stat().st_size
        report["assets"].append(entry)
        report["summary"]["uploaded"] += 1

    # Save report
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\nReport saved to: {output_path}")
    print(f"Summary: {report['summary']['uploaded']} validated, {report['summary']['failed']} failed")


if __name__ == "__main__":
    main()
