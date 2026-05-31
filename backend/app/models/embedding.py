from __future__ import annotations

from hashlib import sha256
from importlib import import_module
from math import sqrt
from pathlib import Path
from typing import Any

from PIL import Image

from app.core.config import Settings


class EmbeddingConfigurationError(RuntimeError):
    pass


class EmbeddingRuntimeError(RuntimeError):
    pass


class ImageEmbeddingModel:
    def __init__(self, dimension: int = 64) -> None:
        if dimension <= 0:
            raise ValueError("Embedding dimension must be positive")
        self._dimension = dimension

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed_image(self, image_path: str) -> list[float]:
        return self._embed(f"image:{image_path}")

    def embed_text(self, text: str) -> list[float]:
        return self._embed(f"text:{text}")

    def _embed(self, value: str) -> list[float]:
        numbers: list[float] = []
        counter = 0
        while len(numbers) < self.dimension:
            digest = sha256(f"{value}:{counter}".encode("utf-8")).digest()
            numbers.extend((byte / 127.5) - 1.0 for byte in digest)
            counter += 1

        vector = numbers[: self.dimension]
        return _normalize(vector)


class TextEmbeddingModel(ImageEmbeddingModel):
    def embed_text(self, text: str) -> list[float]:
        return self._embed(f"text:{text}")


class MockImageEmbeddingModel(ImageEmbeddingModel):
    pass


class MockTextEmbeddingModel(TextEmbeddingModel):
    pass


class SentenceTransformerTextEmbeddingModel(TextEmbeddingModel):
    def __init__(
        self,
        *,
        model_name: str,
        device: str = "cpu",
        fallback_model: TextEmbeddingModel | None = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self.fallback_model = fallback_model
        module = import_module("sentence_transformers")
        sentence_transformer = getattr(module, "SentenceTransformer")
        self._model = sentence_transformer(model_name, device=device)
        super().__init__(dimension=self._resolve_dimension())

    def embed_text(self, text: str) -> list[float]:
        try:
            return _normalize(_to_float_list(self._model.encode(text, normalize_embeddings=True)))
        except Exception as exc:
            if self.fallback_model is not None:
                return self.fallback_model.embed_text(text)
            raise EmbeddingRuntimeError(f"SentenceTransformer text embedding failed: {exc}") from exc

    def _resolve_dimension(self) -> int:
        for attr in ("get_embedding_dimension", "get_sentence_embedding_dimension"):
            getter = getattr(self._model, attr, None)
            if callable(getter):
                dimension = getter()
                if dimension:
                    return int(dimension)
        sample = _to_float_list(self._model.encode("dimension probe", normalize_embeddings=True))
        return len(sample)


class SentenceTransformerImageEmbeddingModel(ImageEmbeddingModel):
    def __init__(
        self,
        *,
        model_name: str,
        device: str = "cpu",
        fallback_model: ImageEmbeddingModel | None = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self.fallback_model = fallback_model
        module = import_module("sentence_transformers")
        sentence_transformer = getattr(module, "SentenceTransformer")
        self._model = sentence_transformer(model_name, device=device)
        super().__init__(dimension=self._resolve_dimension())

    def embed_image(self, image_path: str) -> list[float]:
        try:
            with Image.open(image_path) as image:
                return _normalize(_to_float_list(self._model.encode(image, normalize_embeddings=True)))
        except Exception as exc:
            if self.fallback_model is not None:
                return self.fallback_model.embed_image(image_path)
            raise EmbeddingRuntimeError(f"SentenceTransformer image embedding failed: {exc}") from exc

    def embed_text(self, text: str) -> list[float]:
        try:
            return _normalize(_to_float_list(self._model.encode(text, normalize_embeddings=True)))
        except Exception as exc:
            if self.fallback_model is not None:
                return self.fallback_model.embed_text(text)
            raise EmbeddingRuntimeError(f"SentenceTransformer image-text embedding failed: {exc}") from exc

    def _resolve_dimension(self) -> int:
        for attr in ("get_embedding_dimension", "get_sentence_embedding_dimension"):
            getter = getattr(self._model, attr, None)
            if callable(getter):
                dimension = getter()
                if dimension:
                    return int(dimension)
        sample = _to_float_list(self._model.encode("dimension probe", normalize_embeddings=True))
        return len(sample)


CLIPImageEmbeddingModel = SentenceTransformerImageEmbeddingModel
EmbeddingModel = ImageEmbeddingModel


def get_image_embedding_model(settings: Settings) -> ImageEmbeddingModel:
    provider = settings.image_embedding_provider.lower().strip()
    if provider == "mock":
        return MockImageEmbeddingModel(settings.image_embedding_dim)
    if provider == "clip":
        try:
            fallback_model = MockImageEmbeddingModel(settings.image_embedding_dim) if settings.embedding_fallback_to_mock else None
            return SentenceTransformerImageEmbeddingModel(
                model_name=settings.image_embedding_model,
                device=settings.embedding_device,
                fallback_model=fallback_model,
            )
        except ImportError as exc:
            if settings.embedding_fallback_to_mock:
                return MockImageEmbeddingModel(settings.image_embedding_dim)
            raise EmbeddingConfigurationError(
                "IMAGE_EMBEDDING_PROVIDER=clip requires installing backend[embeddings]."
            ) from exc
    raise EmbeddingConfigurationError(f"Unsupported IMAGE_EMBEDDING_PROVIDER: {settings.image_embedding_provider}")


def get_text_embedding_model(settings: Settings) -> TextEmbeddingModel:
    provider = settings.text_embedding_provider.lower().strip()
    if provider == "mock":
        return MockTextEmbeddingModel(settings.text_embedding_dim)
    if provider == "sentence_transformers":
        try:
            fallback_model = MockTextEmbeddingModel(settings.text_embedding_dim) if settings.embedding_fallback_to_mock else None
            return SentenceTransformerTextEmbeddingModel(
                model_name=settings.text_embedding_model,
                device=settings.embedding_device,
                fallback_model=fallback_model,
            )
        except ImportError as exc:
            if settings.embedding_fallback_to_mock:
                return MockTextEmbeddingModel(settings.text_embedding_dim)
            raise EmbeddingConfigurationError(
                "TEXT_EMBEDDING_PROVIDER=sentence_transformers requires installing backend[embeddings]."
            ) from exc
    raise EmbeddingConfigurationError(f"Unsupported TEXT_EMBEDDING_PROVIDER: {settings.text_embedding_provider}")


def _to_float_list(vector: Any) -> list[float]:
    if hasattr(vector, "tolist"):
        vector = vector.tolist()
    return [float(item) for item in vector]


def _normalize(vector: list[float]) -> list[float]:
    norm = sqrt(sum(item * item for item in vector)) or 1.0
    return [item / norm for item in vector]
