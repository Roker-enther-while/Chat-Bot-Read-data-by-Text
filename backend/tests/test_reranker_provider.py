import pytest

from app.core.config import Settings
from app.models.reranker import (
    CrossEncoderReranker,
    MockReranker,
    NoOpReranker,
    RerankerConfigurationError,
    RerankerRuntimeError,
    get_reranker_model,
)


def test_reranker_factory_returns_noop_by_default():
    model = get_reranker_model(Settings())

    assert isinstance(model, NoOpReranker)


def test_reranker_factory_returns_noop_for_explicit_none():
    model = get_reranker_model(Settings(reranker_provider="none"))

    assert isinstance(model, NoOpReranker)


def test_reranker_factory_returns_mock_for_explicit_mock():
    model = get_reranker_model(Settings(reranker_provider="mock"))

    assert isinstance(model, MockReranker)


def test_reranker_factory_rejects_unknown_provider():
    with pytest.raises(RerankerConfigurationError, match="Unsupported RERANKER_PROVIDER"):
        get_reranker_model(Settings(reranker_provider="unknown"))


def test_cross_encoder_missing_dependency_falls_back_to_mock(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing sentence_transformers")

    monkeypatch.setattr("app.models.reranker.import_module", fail_import)

    model = get_reranker_model(Settings(reranker_provider="cross_encoder", reranker_fallback_to_mock=True))

    assert isinstance(model, MockReranker)


def test_cross_encoder_missing_dependency_raises_when_fallback_disabled(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing sentence_transformers")

    monkeypatch.setattr("app.models.reranker.import_module", fail_import)

    with pytest.raises(RerankerConfigurationError, match="requires installing"):
        get_reranker_model(Settings(reranker_provider="cross_encoder", reranker_fallback_to_mock=False))


def test_noop_reranker_returns_candidates_unchanged():
    model = NoOpReranker()
    candidates = [
        {"segment_id": "seg1", "text": "hello world", "score": 0.8},
        {"segment_id": "seg2", "text": "foo bar", "score": 0.6},
    ]

    results = model.rerank("hello", candidates)

    assert len(results) == 2
    assert results[0].segment_id == "seg1"
    assert results[0].score == 0.8
    assert results[0].original_score == 0.8
    assert results[1].segment_id == "seg2"


def test_noop_reranker_respects_top_k():
    model = NoOpReranker()
    candidates = [
        {"segment_id": f"seg{i}", "text": f"text {i}", "score": 0.5}
        for i in range(10)
    ]

    results = model.rerank("query", candidates, top_k=3)

    assert len(results) == 3


def test_mock_reranker_boosts_matching_terms():
    model = MockReranker()
    candidates = [
        {"segment_id": "seg1", "text": "a person riding a motorbike", "score": 0.5},
        {"segment_id": "seg2", "text": "a beautiful sunset", "score": 0.5},
    ]

    results = model.rerank("person motorbike", candidates)

    assert len(results) == 2
    # seg1 should be boosted because it contains both "person" and "motorbike"
    assert results[0].segment_id == "seg1"
    assert results[0].score > results[1].score


def test_mock_reranker_is_deterministic():
    model = MockReranker()
    candidates = [
        {"segment_id": "seg1", "text": "hello world", "score": 0.8},
        {"segment_id": "seg2", "text": "foo bar", "score": 0.6},
    ]

    results1 = model.rerank("hello", candidates)
    results2 = model.rerank("hello", candidates)

    assert len(results1) == len(results2)
    for r1, r2 in zip(results1, results2):
        assert r1.segment_id == r2.segment_id
        assert r1.score == r2.score


def test_mock_reranker_handles_empty_candidates():
    model = MockReranker()

    results = model.rerank("hello", [])

    assert results == []


def test_cross_encoder_model_reranks(monkeypatch):
    class FakeCrossEncoder:
        def __init__(self, _model_name, device="cpu"):
            pass

        def predict(self, pairs):
            # Return scores: higher for first pair
            return [0.9, 0.1]

    class FakeSentenceTransformers:
        CrossEncoder = FakeCrossEncoder

    monkeypatch.setattr("app.models.reranker.import_module", lambda _name: FakeSentenceTransformers)

    model = CrossEncoderReranker(model_name="test-model", device="cpu")
    candidates = [
        {"segment_id": "seg1", "text": "relevant text", "score": 0.5},
        {"segment_id": "seg2", "text": "irrelevant text", "score": 0.5},
    ]

    results = model.rerank("relevant query", candidates)

    assert len(results) == 2
    assert results[0].segment_id == "seg1"
    assert results[0].score > results[1].score


def test_cross_encoder_model_handles_empty_candidates(monkeypatch):
    class FakeCrossEncoder:
        def __init__(self, _model_name, device="cpu"):
            pass

    class FakeSentenceTransformers:
        CrossEncoder = FakeCrossEncoder

    monkeypatch.setattr("app.models.reranker.import_module", lambda _name: FakeSentenceTransformers)

    model = CrossEncoderReranker(model_name="test-model", device="cpu")

    results = model.rerank("query", [])

    assert results == []


def test_cross_encoder_model_falls_back_on_runtime_error(monkeypatch):
    class FailingCrossEncoder:
        def __init__(self, _model_name, device="cpu"):
            pass

        def predict(self, _pairs):
            raise RuntimeError("CUDA out of memory")

    class FakeSentenceTransformers:
        CrossEncoder = FailingCrossEncoder

    monkeypatch.setattr("app.models.reranker.import_module", lambda _name: FakeSentenceTransformers)

    fallback = MockReranker()
    model = CrossEncoderReranker(model_name="test-model", device="cpu", fallback_model=fallback)
    candidates = [
        {"segment_id": "seg1", "text": "hello world", "score": 0.5},
    ]

    results = model.rerank("hello", candidates)

    assert len(results) == 1
    assert results[0].segment_id == "seg1"


def test_cross_encoder_model_raises_when_fallback_disabled(monkeypatch):
    class FailingCrossEncoder:
        def __init__(self, _model_name, device="cpu"):
            pass

        def predict(self, _pairs):
            raise RuntimeError("CUDA out of memory")

    class FakeSentenceTransformers:
        CrossEncoder = FailingCrossEncoder

    monkeypatch.setattr("app.models.reranker.import_module", lambda _name: FakeSentenceTransformers)

    model = CrossEncoderReranker(model_name="test-model", device="cpu", fallback_model=None)
    candidates = [
        {"segment_id": "seg1", "text": "hello world", "score": 0.5},
    ]

    with pytest.raises(RerankerRuntimeError, match="CrossEncoder reranking failed"):
        model.rerank("hello", candidates)
