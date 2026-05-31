import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smoke test VietMIRA real captioning provider.")
    parser.add_argument("--model", default="Salesforce/blip-image-captioning-base", help="HuggingFace model name")
    parser.add_argument("--device", default="cpu", help="Device to use (cpu, cuda)")
    parser.add_argument("--max-new-tokens", type=int, default=64, help="Max new tokens for generation")
    parser.add_argument("--image", default=None, help="Path to image file for captioning test")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if sys.version_info < (3, 11):
        raise SystemExit(
            "Real captioning smoke requires Python 3.11+ because the backend package metadata "
            f"requires >=3.11. Current Python: {sys.version.split()[0]}"
        )

    try:
        import transformers  # noqa: F401
        import torch  # noqa: F401
    except Exception as exc:
        raise SystemExit(
            "Missing real captioning dependencies. Install with: "
            "cd backend && python -m pip install -e \".[captioning]\". "
            f"Import error: {exc.__class__.__name__}: {exc}"
        ) from exc

    from app.core.config import Settings
    from app.models.captioning import get_captioning_model

    settings = Settings(
        captioning_provider="transformers_vlm",
        captioning_model=args.model,
        captioning_device=args.device,
        captioning_fallback_to_mock=False,
        captioning_max_new_tokens=args.max_new_tokens,
    )

    model = get_captioning_model(settings)

    print("real captioning smoke OK")
    print(f"provider: {settings.captioning_provider}")
    print(f"model: {settings.captioning_model}")
    print(f"device: {settings.captioning_device}")
    print(f"max_new_tokens: {settings.captioning_max_new_tokens}")
    print(f"model class: {model.__class__.__name__}")

    if args.image:
        image_path = Path(args.image)
        if not image_path.is_file():
            raise SystemExit(f"Image file not found: {args.image}")

        print(f"\nCaptioning: {args.image}")
        result = model.generate_caption(str(image_path))
        print(f"caption: {result.caption[:200]}{'...' if len(result.caption) > 200 else ''}")
        print(f"confidence: {result.confidence:.4f}")
        print(f"model_name: {result.model_name}")
    else:
        from PIL import Image
        import tempfile

        with tempfile.TemporaryDirectory() as tmp_dir:
            test_image = Path(tmp_dir) / "smoke_test.jpg"
            Image.new("RGB", (32, 24), color=(180, 30, 30)).save(test_image)

            print(f"\nNo image provided. Testing with generated image: {test_image}")
            result = model.generate_caption(str(test_image))
            print(f"caption: {result.caption[:200]}{'...' if len(result.caption) > 200 else ''}")
            print(f"confidence: {result.confidence:.4f}")
            print(f"model_name: {result.model_name}")


if __name__ == "__main__":
    main()
