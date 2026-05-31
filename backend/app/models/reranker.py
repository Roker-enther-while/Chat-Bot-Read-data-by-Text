from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from typing import Any

from app.core.config import Settings


class RerankerConfigurationError(RuntimeError):
    pass


class RerankerRuntimeError(RuntimeError):
    pass


@dataclass(frozen=True)
class RerankerResult:
    segment_id: str
    score: float
    original_score: float


class RerankerModel:
    def rerank(
        self,
        query: str,
        candidates: list[dict[str, Any]],
        top_k: int = 50,
    ) -> list[RerankerResult]:
        """Rerank candidates based on query relevance."""
        raise NotImplementedError


class NoOpReranker(RerankerModel):
    """Pass-through reranker that returns candidates unchanged."""

    def rerank(
        self,
        query: str,
        candidates: list[dict[str, Any]],
        top_k: int = 50,
    ) -> list[RerankerResult]:
        results = []
        for candidate in candidates[:top_k]:
            results.append(
                RerankerResult(
                    segment_id=candidate["segment_id"],
                    score=candidate.get("score", 0.0),
                    original_score=candidate.get("score", 0.0),
                )
            )
        return results


class MockReranker(RerankerModel):
    """Deterministic mock reranker that boosts scores based on term overlap."""

    def rerank(
        self,
        query: str,
        candidates: list[dict[str, Any]],
        top_k: int = 50,
    ) -> list[RerankerResult]:
        results = []
        query_lower = query.lower()
        for candidate in candidates[:top_k]:
            text = candidate.get("text", "").lower()
            original_score = candidate.get("score", 0.0)
            boost = 0.0
            for word in query_lower.split():
                if word in text:
                    boost += 0.05
            adjusted_score = min(original_score + boost, 1.0)
            results.append(
                RerankerResult(
                    segment_id=candidate["segment_id"],
                    score=round(adjusted_score, 4),
                    original_score=original_score,
                )
            )
        results.sort(key=lambda r: r.score, reverse=True)
        return results


class CrossEncoderReranker(RerankerModel):
    """Real reranker using sentence-transformers CrossEncoder."""

    def __init__(
        self,
        *,
        model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
        device: str = "cpu",
        fallback_model: RerankerModel | None = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self.fallback_model = fallback_model
        module = import_module("sentence_transformers")
        cross_encoder_class = getattr(module, "CrossEncoder")
        self._model = cross_encoder_class(model_name, device=device)

    def rerank(
        self,
        query: str,
        candidates: list[dict[str, Any]],
        top_k: int = 50,
    ) -> list[RerankerResult]:
        try:
            if not candidates:
                return []
            pairs = [[query, c.get("text", "")] for c in candidates]
            scores = self._model.predict(pairs)
            # Normalize scores using sigmoid: 1 / (1 + exp(-x))
            import math

            results = []
            for i, candidate in enumerate(candidates):
                raw_score = float(scores[i]) if i < len(scores) else 0.0
                normalized_score = 1.0 / (1.0 + math.exp(-raw_score))
                results.append(
                    RerankerResult(
                        segment_id=candidate["segment_id"],
                        score=round(normalized_score, 4),
                        original_score=candidate.get("score", 0.0),
                    )
                )
            results.sort(key=lambda r: r.score, reverse=True)
            return results[:top_k]
        except Exception as exc:
            if self.fallback_model is not None:
                return self.fallback_model.rerank(query, candidates, top_k)
            raise RerankerRuntimeError(f"CrossEncoder reranking failed: {exc}") from exc


def get_reranker_model(settings: Settings) -> RerankerModel:
    provider = settings.reranker_provider.lower().strip()
    if provider == "none":
        return NoOpReranker()
    if provider == "mock":
        return MockReranker()
    if provider == "cross_encoder":
        try:
            fallback_model = MockReranker() if settings.reranker_fallback_to_mock else None
            return CrossEncoderReranker(
                model_name=settings.reranker_model,
                device=settings.reranker_device,
                fallback_model=fallback_model,
            )
        except ImportError as exc:
            if settings.reranker_fallback_to_mock:
                return MockReranker()
            raise RerankerConfigurationError(
                "RERANKER_PROVIDER=cross_encoder requires installing backend[reranker]."
            ) from exc
    raise RerankerConfigurationError(f"Unsupported RERANKER_PROVIDER: {settings.reranker_provider}")
