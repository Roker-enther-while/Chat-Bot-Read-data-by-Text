import pytest

from app.core.config import Settings
from app.models.captioning import (
    CaptioningConfigurationError,
    CaptioningRuntimeError,
    MockCaptioningModel,
    TransformersCaptioningModel,
    get_captioning_model,
)


def test_captioning_factory_returns_mock_by_default():
    model = get_captioning_model(Settings())

    assert isinstance(model, MockCaptioningModel)
    result = model.generate_caption("red_motorbike.jpg")
    assert result.caption == "Image file red_motorbike.jpg"
    assert result.model_name == "mock-captioning"


def test_captioning_factory_returns_mock_for_explicit_mock_provider():
    model = get_captioning_model(Settings(captioning_provider="mock"))

    assert isinstance(model, MockCaptioningModel)


def test_captioning_factory_rejects_unknown_provider():
    with pytest.raises(CaptioningConfigurationError, match="Unsupported CAPTIONING_PROVIDER"):
        get_captioning_model(Settings(captioning_provider="unknown"))


def test_transformers_vlm_missing_dependency_falls_back_to_mock(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing transformers")

    monkeypatch.setattr("app.models.captioning.import_module", fail_import)

    model = get_captioning_model(Settings(captioning_provider="transformers_vlm", captioning_fallback_to_mock=True))

    assert isinstance(model, MockCaptioningModel)


def test_transformers_vlm_missing_dependency_raises_when_fallback_disabled(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing transformers")

    monkeypatch.setattr("app.models.captioning.import_module", fail_import)

    with pytest.raises(CaptioningConfigurationError, match="requires installing"):
        get_captioning_model(Settings(captioning_provider="transformers_vlm", captioning_fallback_to_mock=False))


def test_transformers_vlm_model_generates_caption(monkeypatch, tmp_path):
    from PIL import Image

    image_path = tmp_path / "test.jpg"
    Image.new("RGB", (32, 24), color=(180, 30, 30)).save(image_path)

    class FakeTensor:
        def to(self, _device):
            return self

    class FakeAutoProcessor:
        @staticmethod
        def from_pretrained(_model_name):
            class FakeProcessor:
                def __call__(self, images=None, return_tensors=None):
                    return {"pixel_values": FakeTensor()}

                def batch_decode(self, _ids, skip_special_tokens=True):
                    return ["a red square on a white background"]
            return FakeProcessor()

    class FakeAutoModel:
        @staticmethod
        def from_pretrained(_model_name):
            class FakeModel:
                def to(self, _device):
                    return self

                def eval(self):
                    return self

                def generate(self, **_kwargs):
                    return [[0]]
            return FakeModel()

    class FakeTransformersModule:
        AutoProcessor = FakeAutoProcessor
        AutoModelForVision2Seq = FakeAutoModel

    monkeypatch.setattr("app.models.captioning.import_module", lambda _name: FakeTransformersModule)

    model = TransformersCaptioningModel(model_name="test-model", device="cpu")
    result = model.generate_caption(str(image_path))

    assert result.caption == "a red square on a white background"
    assert result.confidence == 1.0
    assert result.model_name == "transformers_vlm"


def test_transformers_vlm_model_handles_empty_caption(monkeypatch, tmp_path):
    from PIL import Image

    image_path = tmp_path / "test.jpg"
    Image.new("RGB", (32, 24), color=(180, 30, 30)).save(image_path)

    class FakeTensor:
        def to(self, _device):
            return self

    class FakeAutoProcessor:
        @staticmethod
        def from_pretrained(_model_name):
            class FakeProcessor:
                def __call__(self, images=None, return_tensors=None):
                    return {"pixel_values": FakeTensor()}

                def batch_decode(self, _ids, skip_special_tokens=True):
                    return [""]
            return FakeProcessor()

    class FakeAutoModel:
        @staticmethod
        def from_pretrained(_model_name):
            class FakeModel:
                def to(self, _device):
                    return self

                def eval(self):
                    return self

                def generate(self, **_kwargs):
                    return [[0]]
            return FakeModel()

    class FakeTransformersModule:
        AutoProcessor = FakeAutoProcessor
        AutoModelForVision2Seq = FakeAutoModel

    monkeypatch.setattr("app.models.captioning.import_module", lambda _name: FakeTransformersModule)

    model = TransformersCaptioningModel(model_name="test-model", device="cpu")
    result = model.generate_caption(str(image_path))

    assert result.caption == ""
    assert result.confidence == 0.0


def test_transformers_vlm_model_falls_back_on_runtime_error(monkeypatch, tmp_path):
    from PIL import Image

    image_path = tmp_path / "test.jpg"
    Image.new("RGB", (32, 24), color=(180, 30, 30)).save(image_path)

    class FakeAutoProcessor:
        @staticmethod
        def from_pretrained(_model_name):
            class FakeProcessor:
                def __call__(self, images=None, return_tensors=None):
                    raise RuntimeError("CUDA out of memory")
            return FakeProcessor()

    class FakeAutoModel:
        @staticmethod
        def from_pretrained(_model_name):
            class FakeModel:
                def to(self, _device):
                    return self

                def eval(self):
                    return self
            return FakeModel()

    class FakeTransformersModule:
        AutoProcessor = FakeAutoProcessor
        AutoModelForVision2Seq = FakeAutoModel

    monkeypatch.setattr("app.models.captioning.import_module", lambda _name: FakeTransformersModule)

    fallback = MockCaptioningModel()
    model = TransformersCaptioningModel(model_name="test-model", device="cpu", fallback_model=fallback)
    result = model.generate_caption(str(image_path))

    assert result.caption == f"Image file {image_path.name}"
    assert result.model_name == "mock-captioning"


def test_transformers_vlm_model_raises_when_fallback_disabled(monkeypatch, tmp_path):
    from PIL import Image

    image_path = tmp_path / "test.jpg"
    Image.new("RGB", (32, 24), color=(180, 30, 30)).save(image_path)

    class FakeAutoProcessor:
        @staticmethod
        def from_pretrained(_model_name):
            class FakeProcessor:
                def __call__(self, images=None, return_tensors=None):
                    raise RuntimeError("CUDA out of memory")
            return FakeProcessor()

    class FakeAutoModel:
        @staticmethod
        def from_pretrained(_model_name):
            class FakeModel:
                def to(self, _device):
                    return self

                def eval(self):
                    return self
            return FakeModel()

    class FakeTransformersModule:
        AutoProcessor = FakeAutoProcessor
        AutoModelForVision2Seq = FakeAutoModel

    monkeypatch.setattr("app.models.captioning.import_module", lambda _name: FakeTransformersModule)

    model = TransformersCaptioningModel(model_name="test-model", device="cpu", fallback_model=None)

    with pytest.raises(CaptioningRuntimeError, match="Transformers captioning failed"):
        model.generate_caption(str(image_path))


def test_mock_captioning_model_is_deterministic():
    model = MockCaptioningModel()

    result1 = model.generate_caption("test_image.jpg")
    result2 = model.generate_caption("test_image.jpg")

    assert result1.caption == result2.caption
    assert result1.confidence == result2.confidence
    assert result1.model_name == result2.model_name


def test_mock_captioning_model_extracts_filename():
    model = MockCaptioningModel()

    result = model.generate_caption("path/to/meeting_notes.png")

    assert result.caption == "Image file meeting_notes.png"
    assert result.model_name == "mock-captioning"
