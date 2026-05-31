from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module
from pathlib import Path
from typing import Any

from PIL import Image

from app.core.config import Settings


class CaptioningConfigurationError(RuntimeError):
    pass


class CaptioningRuntimeError(RuntimeError):
    pass


@dataclass(frozen=True)
class CaptionResult:
    caption: str
    confidence: float
    language: str | None = None
    model_name: str = "mock-captioning"


class CaptioningModel:
    def generate_caption(self, image_path: str) -> CaptionResult:
        raise NotImplementedError


class MockCaptioningModel(CaptioningModel):
    def generate_caption(self, image_path: str) -> CaptionResult:
        filename = Path(image_path).name
        return CaptionResult(
            caption=f"Image file {filename}",
            confidence=0.5,
            language=None,
            model_name="mock-captioning",
        )


class TransformersCaptioningModel(CaptioningModel):
    def __init__(
        self,
        *,
        model_name: str = "Salesforce/blip-image-captioning-base",
        device: str = "cpu",
        max_new_tokens: int = 64,
        fallback_model: CaptioningModel | None = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self.max_new_tokens = max_new_tokens
        self.fallback_model = fallback_model
        transformers_module = import_module("transformers")
        self._AutoProcessor = getattr(transformers_module, "AutoProcessor")
        self._AutoModelForVision2Seq = getattr(transformers_module, "AutoModelForVision2Seq")
        self._processor = self._AutoProcessor.from_pretrained(model_name)
        self._model = self._AutoModelForVision2Seq.from_pretrained(model_name)
        self._model.to(device)
        self._model.eval()

    def generate_caption(self, image_path: str) -> CaptionResult:
        try:
            with Image.open(image_path) as image:
                image = image.convert("RGB")
            inputs = self._processor(images=image, return_tensors="pt")
            inputs = {k: v.to(self.device) for k, v in inputs.items()}
            output_ids = self._model.generate(**inputs, max_new_tokens=self.max_new_tokens)
            caption = self._processor.batch_decode(output_ids, skip_special_tokens=True)[0].strip()
            return CaptionResult(
                caption=caption,
                confidence=1.0 if caption else 0.0,
                language=None,
                model_name=f"transformers_vlm",
            )
        except Exception as exc:
            if self.fallback_model is not None:
                return self.fallback_model.generate_caption(image_path)
            raise CaptioningRuntimeError(f"Transformers captioning failed: {exc}") from exc


def get_captioning_model(settings: Settings) -> CaptioningModel:
    provider = settings.captioning_provider.lower().strip()
    if provider == "mock":
        return MockCaptioningModel()
    if provider == "transformers_vlm":
        try:
            fallback_model = MockCaptioningModel() if settings.captioning_fallback_to_mock else None
            return TransformersCaptioningModel(
                model_name=settings.captioning_model,
                device=settings.captioning_device,
                max_new_tokens=settings.captioning_max_new_tokens,
                fallback_model=fallback_model,
            )
        except ImportError as exc:
            if settings.captioning_fallback_to_mock:
                return MockCaptioningModel()
            raise CaptioningConfigurationError(
                "CAPTIONING_PROVIDER=transformers_vlm requires installing the optional captioning dependencies (backend[captioning])."
            ) from exc
    raise CaptioningConfigurationError(f"Unsupported CAPTIONING_PROVIDER: {settings.captioning_provider}")
