import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smoke test VietMIRA real object detection provider.")
    parser.add_argument("--model", default="yolov8n.pt", help="YOLO model name")
    parser.add_argument("--device", default="cpu", help="Device to use (cpu, cuda)")
    parser.add_argument("--confidence", type=float, default=0.25, help="Confidence threshold")
    parser.add_argument("--image", default=None, help="Path to image file for detection test")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if sys.version_info < (3, 11):
        raise SystemExit(
            "Real object detection smoke requires Python 3.11+ because the backend package metadata "
            f"requires >=3.11. Current Python: {sys.version.split()[0]}"
        )

    try:
        import ultralytics  # noqa: F401
    except Exception as exc:
        raise SystemExit(
            "Missing real object detection dependencies. Install with: "
            "cd backend && python -m pip install -e \".[object-detection]\". "
            f"Import error: {exc.__class__.__name__}: {exc}"
        ) from exc

    from app.core.config import Settings
    from app.models.object_detection import get_object_detection_model

    settings = Settings(
        object_detection_provider="yolo",
        object_detection_model=args.model,
        object_detection_device=args.device,
        object_detection_confidence_threshold=args.confidence,
        object_detection_fallback_to_mock=False,
    )

    model = get_object_detection_model(settings)

    print("real object detection smoke OK")
    print(f"provider: {settings.object_detection_provider}")
    print(f"model: {settings.object_detection_model}")
    print(f"device: {settings.object_detection_device}")
    print(f"confidence_threshold: {settings.object_detection_confidence_threshold}")
    print(f"model class: {model.__class__.__name__}")

    if args.image:
        image_path = Path(args.image)
        if not image_path.is_file():
            raise SystemExit(f"Image file not found: {args.image}")

        print(f"\nDetecting objects in: {args.image}")
        result = model.detect(str(image_path))
        print(f"objects found: {len(result.objects)}")
        print(f"model_name: {result.model_name}")
        for i, obj in enumerate(result.objects):
            print(f"  [{i+1}] {obj.label} (confidence: {obj.confidence:.4f}, bbox: {obj.bbox})")
    else:
        from PIL import Image
        import tempfile

        with tempfile.TemporaryDirectory() as tmp_dir:
            test_image = Path(tmp_dir) / "smoke_test.jpg"
            Image.new("RGB", (320, 240), color=(100, 100, 100)).save(test_image)

            print(f"\nNo image provided. Testing with generated image: {test_image}")
            result = model.detect(str(test_image))
            print(f"objects found: {len(result.objects)}")
            print(f"model_name: {result.model_name}")
            if result.objects:
                for i, obj in enumerate(result.objects):
                    print(f"  [{i+1}] {obj.label} (confidence: {obj.confidence:.4f}, bbox: {obj.bbox})")
            else:
                print("  (no objects detected in generated test image — expected)")


if __name__ == "__main__":
    main()
