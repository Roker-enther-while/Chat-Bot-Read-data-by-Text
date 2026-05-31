import argparse
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = REPO_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

PROVIDERS = ["ocr", "embedding", "asr", "captioning", "object_detection", "reranker"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Unified smoke test for VietMIRA model providers.")
    parser.add_argument(
        "--providers",
        default=None,
        help=f"Comma-separated list of providers to test. Options: {','.join(PROVIDERS)}",
    )
    parser.add_argument("--all", action="store_true", help="Test all providers")
    parser.add_argument("--quick", action="store_true", help="Quick mode: only check instantiation")
    parser.add_argument("--output", default=None, help="Output JSON report path")
    return parser.parse_args()


def check_python_version() -> dict:
    version = sys.version_info
    return {
        "check": "python_version",
        "version": f"{version.major}.{version.minor}.{version.micro}",
        "passed": version >= (3, 11),
        "message": "Python 3.11+ required for real providers" if version < (3, 11) else "OK",
    }


def check_dependency(module_name: str) -> dict:
    try:
        __import__(module_name)
        return {"available": True, "message": "OK"}
    except ImportError:
        return {"available": False, "message": f"{module_name} not installed"}


def test_ocr_provider(quick: bool = False) -> dict:
    start = time.time()
    result = {"provider": "ocr", "check": "instantiation"}

    try:
        from app.core.config import Settings
        from app.models.ocr import get_ocr_model

        settings = Settings()
        model = get_ocr_model(settings)
        result["model_class"] = model.__class__.__name__
        result["instantiated"] = True

        if not quick:
            from PIL import Image
            import tempfile

            with tempfile.TemporaryDirectory() as tmp:
                img_path = Path(tmp) / "test_ocr.jpg"
                Image.new("RGB", (32, 24), color=(0, 0, 0)).save(img_path)
                ocr_result = model.extract_text(str(img_path))
                result["output_preview"] = ocr_result.text[:100]
                result["model_name"] = ocr_result.model_name

        result["passed"] = True
        result["message"] = "OK"
    except Exception as exc:
        result["passed"] = False
        result["message"] = f"{exc.__class__.__name__}: {exc}"

    result["latency_ms"] = int((time.time() - start) * 1000)
    return result


def test_embedding_provider(quick: bool = False) -> dict:
    start = time.time()
    result = {"provider": "embedding", "check": "instantiation"}

    try:
        from app.core.config import Settings
        from app.models.embedding import get_text_embedding_model

        settings = Settings()
        model = get_text_embedding_model(settings)
        result["model_class"] = model.__class__.__name__
        result["instantiated"] = True

        if not quick:
            vector = model.embed_text("test query")
            result["dimension"] = len(vector)
            result["norm"] = round(sum(v * v for v in vector) ** 0.5, 4)

        result["passed"] = True
        result["message"] = "OK"
    except Exception as exc:
        result["passed"] = False
        result["message"] = f"{exc.__class__.__name__}: {exc}"

    result["latency_ms"] = int((time.time() - start) * 1000)
    return result


def test_asr_provider(quick: bool = False) -> dict:
    start = time.time()
    result = {"provider": "asr", "check": "instantiation"}

    try:
        from app.core.config import Settings
        from app.models.asr import get_asr_model

        settings = Settings()
        model = get_asr_model(settings)
        result["model_class"] = model.__class__.__name__
        result["instantiated"] = True
        result["passed"] = True
        result["message"] = "OK"
    except Exception as exc:
        result["passed"] = False
        result["message"] = f"{exc.__class__.__name__}: {exc}"

    result["latency_ms"] = int((time.time() - start) * 1000)
    return result


def test_captioning_provider(quick: bool = False) -> dict:
    start = time.time()
    result = {"provider": "captioning", "check": "instantiation"}

    try:
        from app.core.config import Settings
        from app.models.captioning import get_captioning_model

        settings = Settings()
        model = get_captioning_model(settings)
        result["model_class"] = model.__class__.__name__
        result["instantiated"] = True

        if not quick:
            from PIL import Image
            import tempfile

            with tempfile.TemporaryDirectory() as tmp:
                img_path = Path(tmp) / "test_caption.jpg"
                Image.new("RGB", (32, 24), color=(100, 100, 100)).save(img_path)
                caption_result = model.generate_caption(str(img_path))
                result["output_preview"] = caption_result.caption[:100]
                result["model_name"] = caption_result.model_name

        result["passed"] = True
        result["message"] = "OK"
    except Exception as exc:
        result["passed"] = False
        result["message"] = f"{exc.__class__.__name__}: {exc}"

    result["latency_ms"] = int((time.time() - start) * 1000)
    return result


def test_object_detection_provider(quick: bool = False) -> dict:
    start = time.time()
    result = {"provider": "object_detection", "check": "instantiation"}

    try:
        from app.core.config import Settings
        from app.models.object_detection import get_object_detection_model

        settings = Settings()
        model = get_object_detection_model(settings)
        result["model_class"] = model.__class__.__name__
        result["instantiated"] = True

        if not quick:
            from PIL import Image
            import tempfile

            with tempfile.TemporaryDirectory() as tmp:
                img_path = Path(tmp) / "person_motorbike.jpg"
                Image.new("RGB", (32, 24), color=(100, 100, 100)).save(img_path)
                det_result = model.detect(str(img_path))
                result["objects_found"] = len(det_result.objects)
                result["model_name"] = det_result.model_name

        result["passed"] = True
        result["message"] = "OK"
    except Exception as exc:
        result["passed"] = False
        result["message"] = f"{exc.__class__.__name__}: {exc}"

    result["latency_ms"] = int((time.time() - start) * 1000)
    return result


def test_reranker_provider(quick: bool = False) -> dict:
    start = time.time()
    result = {"provider": "reranker", "check": "instantiation"}

    try:
        from app.core.config import Settings
        from app.models.reranker import get_reranker_model

        settings = Settings()
        model = get_reranker_model(settings)
        result["model_class"] = model.__class__.__name__
        result["instantiated"] = True

        if not quick:
            candidates = [
                {"segment_id": "seg1", "text": "test text", "score": 0.5},
            ]
            rerank_result = model.rerank("test", candidates)
            result["results_count"] = len(rerank_result)

        result["passed"] = True
        result["message"] = "OK"
    except Exception as exc:
        result["passed"] = False
        result["message"] = f"{exc.__class__.__name__}: {exc}"

    result["latency_ms"] = int((time.time() - start) * 1000)
    return result


PROVIDER_TESTS = {
    "ocr": test_ocr_provider,
    "embedding": test_embedding_provider,
    "asr": test_asr_provider,
    "captioning": test_captioning_provider,
    "object_detection": test_object_detection_provider,
    "reranker": test_reranker_provider,
}


def main() -> None:
    args = parse_args()

    # Determine which providers to test
    if args.all:
        providers_to_test = PROVIDERS
    elif args.providers:
        providers_to_test = [p.strip() for p in args.providers.split(",")]
        invalid = [p for p in providers_to_test if p not in PROVIDERS]
        if invalid:
            print(f"Error: Unknown providers: {', '.join(invalid)}")
            print(f"Available providers: {', '.join(PROVIDERS)}")
            sys.exit(1)
    else:
        providers_to_test = PROVIDERS

    # Check Python version
    python_check = check_python_version()
    print(f"Python version: {python_check['version']} - {'PASS' if python_check['passed'] else 'FAIL'}")
    if not python_check["passed"]:
        print(f"  {python_check['message']}")

    print(f"\nTesting providers: {', '.join(providers_to_test)}")
    print(f"Mode: {'quick' if args.quick else 'full'}")
    print("-" * 60)

    results = []
    for provider_name in providers_to_test:
        test_func = PROVIDER_TESTS[provider_name]
        result = test_func(quick=args.quick)
        results.append(result)

        status = "PASS" if result["passed"] else "FAIL"
        latency = result.get("latency_ms", 0)
        print(f"\n{provider_name}: {status} ({latency}ms)")
        print(f"  class: {result.get('model_class', 'N/A')}")
        if result.get("output_preview"):
            print(f"  preview: {result['output_preview']}")
        if not result["passed"]:
            print(f"  error: {result['message']}")

    # Summary
    print("\n" + "=" * 60)
    passed = sum(1 for r in results if r["passed"])
    total = len(results)
    print(f"Summary: {passed}/{total} providers passed")

    # Output JSON if requested
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        report = {
            "python_check": python_check,
            "results": results,
            "summary": {"passed": passed, "total": total},
        }
        with open(output_path, "w") as f:
            json.dump(report, f, indent=2)
        print(f"\nReport saved to: {args.output}")

    if passed < total:
        sys.exit(1)


if __name__ == "__main__":
    main()
