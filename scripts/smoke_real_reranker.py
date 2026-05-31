import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Smoke test VietMIRA real reranker provider.")
    parser.add_argument("--model", default="cross-encoder/ms-marco-MiniLM-L-6-v2", help="CrossEncoder model name")
    parser.add_argument("--device", default="cpu", help="Device to use (cpu, cuda)")
    parser.add_argument("--query", default="person riding a motorbike", help="Query text for reranking test")
    parser.add_argument("--top-k", type=int, default=5, help="Top-k results to return")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if sys.version_info < (3, 11):
        raise SystemExit(
            "Real reranker smoke requires Python 3.11+ because the backend package metadata "
            f"requires >=3.11. Current Python: {sys.version.split()[0]}"
        )

    try:
        import sentence_transformers  # noqa: F401
    except Exception as exc:
        raise SystemExit(
            "Missing real reranker dependencies. Install with: "
            "cd backend && python -m pip install -e \".[reranker]\". "
            f"Import error: {exc.__class__.__name__}: {exc}"
        ) from exc

    from app.core.config import Settings
    from app.models.reranker import get_reranker_model

    settings = Settings(
        reranker_provider="cross_encoder",
        reranker_model=args.model,
        reranker_device=args.device,
        reranker_fallback_to_mock=False,
    )

    model = get_reranker_model(settings)

    print("real reranker smoke OK")
    print(f"provider: {settings.reranker_provider}")
    print(f"model: {settings.reranker_model}")
    print(f"device: {settings.reranker_device}")
    print(f"model class: {model.__class__.__name__}")

    # Test with sample candidates
    candidates = [
        {"segment_id": "seg1", "text": "A person riding a red motorbike on the street", "score": 0.5},
        {"segment_id": "seg2", "text": "A beautiful sunset over the ocean", "score": 0.5},
        {"segment_id": "seg3", "text": "A motorbike parked near a person walking", "score": 0.5},
        {"segment_id": "seg4", "text": "A cat sleeping on a couch", "score": 0.5},
    ]

    print(f"\nReranking query: {args.query}")
    print(f"Candidates: {len(candidates)}")

    results = model.rerank(args.query, candidates, top_k=args.top_k)

    print(f"\nResults ({len(results)}):")
    for i, result in enumerate(results):
        print(f"  [{i+1}] {result.segment_id}: score={result.score:.4f} (original={result.original_score:.4f})")


if __name__ == "__main__":
    main()
