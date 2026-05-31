import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smoke test VietMIRA real ASR provider.")
    parser.add_argument("--model", default="base", help="Whisper model name (tiny, base, small, medium, large)")
    parser.add_argument("--language", default="vi", help="Language code for transcription")
    parser.add_argument("--device", default="cpu", help="Device to use (cpu, cuda)")
    parser.add_argument("--audio", default=None, help="Path to audio file for transcription test")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if sys.version_info < (3, 11):
        raise SystemExit(
            "Real ASR smoke requires Python 3.11+ because the backend package metadata "
            f"requires >=3.11. Current Python: {sys.version.split()[0]}"
        )

    try:
        import whisper  # noqa: F401
    except Exception as exc:
        raise SystemExit(
            "Missing real ASR dependencies. Install with: "
            "cd backend && python -m pip install -e \".[asr]\". "
            f"Import error: {exc.__class__.__name__}: {exc}"
        ) from exc

    from app.core.config import Settings
    from app.models.asr import get_asr_model

    settings = Settings(
        asr_provider="whisper",
        asr_model=args.model,
        asr_language=args.language,
        asr_device=args.device,
        asr_fallback_to_mock=False,
    )

    model = get_asr_model(settings)

    print("real ASR smoke OK")
    print(f"provider: {settings.asr_provider}")
    print(f"model: {settings.asr_model}")
    print(f"language: {settings.asr_language}")
    print(f"device: {settings.asr_device}")
    print(f"model class: {model.__class__.__name__}")

    if args.audio:
        audio_path = Path(args.audio)
        if not audio_path.is_file():
            raise SystemExit(f"Audio file not found: {args.audio}")

        print(f"\nTranscribing: {args.audio}")
        result = model.transcribe(str(audio_path))
        print(f"transcript: {result.text[:200]}{'...' if len(result.text) > 200 else ''}")
        print(f"language: {result.language}")
        print(f"confidence: {result.confidence:.4f}")
        print(f"segments: {len(result.segments)}")
        print(f"model_name: {result.model_name}")
    else:
        print("\nNo audio file provided. Use --audio <path> to test transcription.")
        print("Provider instantiation succeeded.")


if __name__ == "__main__":
    main()
