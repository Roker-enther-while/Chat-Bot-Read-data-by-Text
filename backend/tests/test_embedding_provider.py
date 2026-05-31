import pytest

from app.core.config import Settings
from app.models.embedding import (
    EmbeddingConfigurationError,
    MockImageEmbeddingModel,
    MockTextEmbeddingModel,
    SentenceTransformerImageEmbeddingModel,
    SentenceTransformerTextEmbeddingModel,
    get_image_embedding_model,
    get_text_embedding_model,
)


def test_default_image_embedding_provider_returns_mock():
    model = get_image_embedding_model(Settings())

    assert isinstance(model, MockImageEmbeddingModel)
    assert model.dimension == 64


def test_default_text_embedding_provider_returns_mock():
    model = get_text_embedding_model(Settings())

    assert isinstance(model, MockTextEmbeddingModel)
    assert model.dimension == 64


def test_unknown_image_provider_raises_controlled_error():
    with pytest.raises(EmbeddingConfigurationError, match="Unsupported IMAGE_EMBEDDING_PROVIDER"):
        get_image_embedding_model(Settings(image_embedding_provider="unknown"))


def test_unknown_text_provider_raises_controlled_error():
    with pytest.raises(EmbeddingConfigurationError, match="Unsupported TEXT_EMBEDDING_PROVIDER"):
        get_text_embedding_model(Settings(text_embedding_provider="unknown"))


def test_missing_sentence_transformers_image_provider_falls_back_to_mock(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing sentence-transformers")

    monkeypatch.setattr("app.models.embedding.import_module", fail_import)

    model = get_image_embedding_model(
        Settings(image_embedding_provider="clip", embedding_fallback_to_mock=True)
    )

    assert isinstance(model, MockImageEmbeddingModel)


def test_missing_sentence_transformers_text_provider_falls_back_to_mock(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing sentence-transformers")

    monkeypatch.setattr("app.models.embedding.import_module", fail_import)

    model = get_text_embedding_model(
        Settings(text_embedding_provider="sentence_transformers", embedding_fallback_to_mock=True)
    )

    assert isinstance(model, MockTextEmbeddingModel)


def test_missing_sentence_transformers_image_provider_raises_when_fallback_disabled(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing sentence-transformers")

    monkeypatch.setattr("app.models.embedding.import_module", fail_import)

    with pytest.raises(EmbeddingConfigurationError, match="requires installing"):
        get_image_embedding_model(Settings(image_embedding_provider="clip", embedding_fallback_to_mock=False))


def test_missing_sentence_transformers_text_provider_raises_when_fallback_disabled(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing sentence-transformers")

    monkeypatch.setattr("app.models.embedding.import_module", fail_import)

    with pytest.raises(EmbeddingConfigurationError, match="requires installing"):
        get_text_embedding_model(
            Settings(text_embedding_provider="sentence_transformers", embedding_fallback_to_mock=False)
        )


def test_mock_embedding_is_deterministic():
    model = MockTextEmbeddingModel(dimension=16)

    first = model.embed_text("xin chao")
    second = model.embed_text("xin chao")
    other = model.embed_text("tam biet")

    assert first == second
    assert first != other
    assert len(first) == 16
    assert abs(sum(value * value for value in first) - 1.0) < 1e-9


def test_sentence_transformer_text_provider_uses_model_dimension(monkeypatch):
    class FakeSentenceTransformer:
        def __init__(self, model_name, device="cpu"):
            self.model_name = model_name
            self.device = device

        def get_sentence_embedding_dimension(self):
            return 3

        def encode(self, _value, normalize_embeddings=True):
            return [1.0, 2.0, 2.0]

    class FakeModule:
        SentenceTransformer = FakeSentenceTransformer

    monkeypatch.setattr("app.models.embedding.import_module", lambda _name: FakeModule)

    model = SentenceTransformerTextEmbeddingModel(model_name="fake-text", device="cpu")

    assert model.dimension == 3
    assert len(model.embed_text("query")) == 3


def test_sentence_transformer_image_provider_uses_model_dimension(monkeypatch, tmp_path):
    from PIL import Image

    class FakeSentenceTransformer:
        def __init__(self, model_name, device="cpu"):
            self.model_name = model_name
            self.device = device

        def get_sentence_embedding_dimension(self):
            return 4

        def encode(self, _value, normalize_embeddings=True):
            return [1.0, 0.0, 0.0, 0.0]

    class FakeModule:
        SentenceTransformer = FakeSentenceTransformer

    monkeypatch.setattr("app.models.embedding.import_module", lambda _name: FakeModule)
    image_path = tmp_path / "image.png"
    Image.new("RGB", (2, 2), color=(255, 0, 0)).save(image_path)

    model = SentenceTransformerImageEmbeddingModel(model_name="fake-clip", device="cpu")

    assert model.dimension == 4
    assert model.embed_image(str(image_path)) == [1.0, 0.0, 0.0, 0.0]
    assert len(model.embed_text("red image")) == 4
