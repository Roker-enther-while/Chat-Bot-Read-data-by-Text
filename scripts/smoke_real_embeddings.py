import argparse
import math
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smoke test VietMIRA real embedding providers.")
    parser.add_argument("--image-model", default="sentence-transformers/clip-ViT-B-32")
    parser.add_argument("--text-model", default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--text", default="a person standing near a motorbike")
    return parser.parse_args()


def vector_norm(vector: list[float]) -> float:
    return math.sqrt(sum(value * value for value in vector))


def preview(vector: list[float], count: int = 5) -> list[float]:
    return [round(value, 6) for value in vector[:count]]


def main() -> None:
    args = parse_args()
    if sys.version_info < (3, 11):
        raise SystemExit(
            "Real embedding smoke requires Python 3.11+ because the backend package metadata "
            f"requires >=3.11. Current Python: {sys.version.split()[0]}"
        )

    try:
        from PIL import Image
        from sentence_transformers import SentenceTransformer  # noqa: F401
    except Exception as exc:
        raise SystemExit(
            "Missing real embedding dependencies. Install with: "
            "cd backend && python -m pip install -e \".[embeddings]\". "
            f"Import error: {exc.__class__.__name__}: {exc}"
        ) from exc

    from app.core.config import Settings
    from app.models.embedding import get_image_embedding_model, get_text_embedding_model

    settings = Settings(
        image_embedding_provider="clip",
        text_embedding_provider="sentence_transformers",
        image_embedding_model=args.image_model,
        text_embedding_model=args.text_model,
        embedding_device=args.device,
        embedding_fallback_to_mock=False,
    )

    image_model = get_image_embedding_model(settings)
    text_model = get_text_embedding_model(settings)

    with tempfile.TemporaryDirectory() as tmp_dir:
        image_path = Path(tmp_dir) / "smoke_motorbike.png"
        Image.new("RGB", (32, 24), color=(180, 30, 30)).save(image_path)

        query_vector = image_model.embed_text(args.text)
        image_vector = image_model.embed_image(str(image_path))
        text_vector = text_model.embed_text(args.text)

    print("real embedding smoke OK")
    print(f"image provider: {settings.image_embedding_provider}")
    print(f"image model: {settings.image_embedding_model}")
    print(f"image vector dimension: {image_model.dimension}")
    print(f"image-text vector length: {len(query_vector)} norm: {vector_norm(query_vector):.6f}")
    print(f"image vector length: {len(image_vector)} norm: {vector_norm(image_vector):.6f}")
    print(f"image vector preview: {preview(image_vector)}")
    print(f"text provider: {settings.text_embedding_provider}")
    print(f"text model: {settings.text_embedding_model}")
    print(f"text vector dimension: {text_model.dimension}")
    print(f"text vector length: {len(text_vector)} norm: {vector_norm(text_vector):.6f}")
    print(f"text vector preview: {preview(text_vector)}")


if __name__ == "__main__":
    main()
