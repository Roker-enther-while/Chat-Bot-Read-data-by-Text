from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path
from re import sub
from typing import Any

from app.core.config import Settings


class OCRConfigurationError(RuntimeError):
    pass


class OCRRuntimeError(RuntimeError):
    pass


@dataclass(frozen=True)
class OCRResult:
    text: str
    confidence: float
    model_name: str = "mock-ocr"
    boxes: list[Any] = field(default_factory=list)


class OCRModel:
    def extract_text(self, image_path: str) -> OCRResult:
        raise NotImplementedError


class MockOCRModel(OCRModel):
    def extract_text(self, image_path: str) -> OCRResult:
        stem = Path(image_path).stem
        text = sub(r"[_-]+", " ", stem)
        text = "".join(character if character.isalnum() or character.isspace() else " " for character in text)
        text = " ".join(part for part in text.split() if not part.lower().startswith("image"))
        confidence = 0.35 if text else 0.0
        return OCRResult(text=text, confidence=confidence, model_name="mock-ocr")


class PaddleOCRModel(OCRModel):
    def __init__(
        self,
        *,
        language: str = "vi",
        use_gpu: bool = False,
        fallback_model: OCRModel | None = None,
    ) -> None:
        self.fallback_model = fallback_model
        module = import_module("paddleocr")
        paddle_ocr = getattr(module, "PaddleOCR")
        self._ocr = paddle_ocr(use_angle_cls=True, lang=language, use_gpu=use_gpu)

    def extract_text(self, image_path: str) -> OCRResult:
        try:
            raw_result = self._ocr.ocr(image_path, cls=True)
            return self._parse_result(raw_result)
        except Exception as exc:
            if self.fallback_model is not None:
                return self.fallback_model.extract_text(image_path)
            raise OCRRuntimeError(f"PaddleOCR extraction failed: {exc}") from exc

    def _parse_result(self, raw_result: Any) -> OCRResult:
        if not raw_result:
            return OCRResult(text="", confidence=0.0, model_name="paddleocr")

        lines: list[str] = []
        confidences: list[float] = []
        boxes: list[Any] = []

        pages = raw_result if isinstance(raw_result, list) else [raw_result]
        for page in pages:
            if not page:
                continue
            for item in page:
                if not item or len(item) < 2:
                    continue
                box, text_score = item[0], item[1]
                if not isinstance(text_score, (list, tuple)) or len(text_score) < 2:
                    continue
                text, score = text_score[0], text_score[1]
                if text:
                    lines.append(str(text))
                    boxes.append(box)
                    try:
                        confidences.append(float(score))
                    except (TypeError, ValueError):
                        pass

        confidence = sum(confidences) / len(confidences) if confidences else 0.0
        return OCRResult(
            text=" ".join(lines).strip(),
            confidence=confidence,
            model_name="paddleocr",
            boxes=boxes,
        )


def get_ocr_model(settings: Settings) -> OCRModel:
    provider = settings.ocr_provider.lower().strip()
    if provider == "mock":
        return MockOCRModel()
    if provider == "paddleocr":
        try:
            fallback_model = MockOCRModel() if settings.ocr_fallback_to_mock else None
            return PaddleOCRModel(
                language=settings.ocr_language,
                use_gpu=settings.ocr_use_gpu,
                fallback_model=fallback_model,
            )
        except ImportError as exc:
            if settings.ocr_fallback_to_mock:
                return MockOCRModel()
            raise OCRConfigurationError(
                "OCR_PROVIDER=paddleocr requires installing the optional OCR dependencies."
            ) from exc
    raise OCRConfigurationError(f"Unsupported OCR_PROVIDER: {settings.ocr_provider}")
