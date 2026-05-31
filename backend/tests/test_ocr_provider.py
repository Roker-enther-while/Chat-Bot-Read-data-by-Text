import pytest

from app.core.config import Settings
from app.models.ocr import OCRConfigurationError, MockOCRModel, PaddleOCRModel, get_ocr_model


def test_ocr_factory_returns_mock_by_default():
    model = get_ocr_model(Settings())

    assert isinstance(model, MockOCRModel)
    result = model.extract_text("red_motorbike_sign.png")
    assert result.text == "red motorbike sign"
    assert result.model_name == "mock-ocr"


def test_ocr_factory_returns_mock_for_explicit_mock_provider():
    model = get_ocr_model(Settings(ocr_provider="mock"))

    assert isinstance(model, MockOCRModel)


def test_ocr_factory_rejects_unknown_provider():
    with pytest.raises(OCRConfigurationError, match="Unsupported OCR_PROVIDER"):
        get_ocr_model(Settings(ocr_provider="unknown"))


def test_paddleocr_missing_dependency_falls_back_to_mock(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing paddleocr")

    monkeypatch.setattr("app.models.ocr.import_module", fail_import)

    model = get_ocr_model(Settings(ocr_provider="paddleocr", ocr_fallback_to_mock=True))

    assert isinstance(model, MockOCRModel)


def test_paddleocr_missing_dependency_raises_when_fallback_disabled(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing paddleocr")

    monkeypatch.setattr("app.models.ocr.import_module", fail_import)

    with pytest.raises(OCRConfigurationError, match="requires installing"):
        get_ocr_model(Settings(ocr_provider="paddleocr", ocr_fallback_to_mock=False))


def test_paddleocr_model_parses_result(monkeypatch):
    class FakePaddleOCR:
        def __init__(self, **_kwargs):
            pass

        def ocr(self, _image_path, cls=True):
            return [[[[[0, 0], [1, 0], [1, 1], [0, 1]], ("Xin chao", 0.9)]]]

    class FakeModule:
        PaddleOCR = FakePaddleOCR

    monkeypatch.setattr("app.models.ocr.import_module", lambda _name: FakeModule)

    model = PaddleOCRModel(language="vi", use_gpu=False)
    result = model.extract_text("image.png")

    assert result.text == "Xin chao"
    assert result.confidence == 0.9
    assert result.model_name == "paddleocr"
    assert result.boxes
