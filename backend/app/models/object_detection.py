from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path
from typing import Any

from app.core.config import Settings


class ObjectDetectionConfigurationError(RuntimeError):
    pass


class ObjectDetectionRuntimeError(RuntimeError):
    pass


@dataclass(frozen=True)
class DetectedObject:
    label: str
    confidence: float
    bbox: list[float] = field(default_factory=list)


@dataclass(frozen=True)
class ObjectDetectionResult:
    objects: list[DetectedObject] = field(default_factory=list)
    model_name: str = "mock_object_detection"


# Canonical label mappings for common objects
_LABEL_ALIASES: dict[str, str] = {
    "person": "person",
    "people": "person",
    "người": "person",
    "motorbike": "motorbike",
    "motorcycle": "motorbike",
    "xe máy": "motorbike",
    "car": "car",
    "ô tô": "car",
    "oto": "car",
    "automobile": "car",
    "signboard": "signboard",
    "sign": "signboard",
    "biển hiệu": "signboard",
    "bảng hiệu": "signboard",
    "dog": "dog",
    "chó": "dog",
    "cat": "cat",
    "mèo": "cat",
}

# Filename tokens that map to known labels (ordered longest first for matching)
_FILENAME_TOKENS: list[tuple[str, str]] = [
    ("motorcycle", "motorbike"),
    ("motorbike", "motorbike"),
    ("signboard", "signboard"),
    ("xe_may", "motorbike"),
    ("people", "person"),
    ("person", "person"),
    ("nguoi", "person"),
    ("sign", "signboard"),
    ("dog", "dog"),
    ("cat", "cat"),
    ("oto", "car"),
    ("car", "car"),
]


def normalize_label(raw_label: str) -> str:
    """Normalize a raw label to a canonical form."""
    lower = raw_label.lower().strip()
    return _LABEL_ALIASES.get(lower, lower)


class ObjectDetectionModel:
    def detect(self, image_path: str) -> ObjectDetectionResult:
        raise NotImplementedError


class MockObjectDetectionModel(ObjectDetectionModel):
    def detect(self, image_path: str) -> ObjectDetectionResult:
        filename = Path(image_path).stem.lower()
        # Split on common separators to get word-like tokens
        parts = set(filename.replace("-", "_").replace(".", "_").split("_"))
        detected: list[DetectedObject] = []
        seen: set[str] = set()

        for token, label in _FILENAME_TOKENS:
            if token in parts and label not in seen:
                seen.add(label)
                detected.append(
                    DetectedObject(label=label, confidence=0.85, bbox=[0, 0, 100, 100])
                )

        return ObjectDetectionResult(
            objects=detected,
            model_name="mock_object_detection",
        )


class YOLOObjectDetectionModel(ObjectDetectionModel):
    def __init__(
        self,
        *,
        model_name: str = "yolov8n.pt",
        device: str = "cpu",
        confidence_threshold: float = 0.25,
        fallback_model: ObjectDetectionModel | None = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self.confidence_threshold = confidence_threshold
        self.fallback_model = fallback_model
        ultralytics_module = import_module("ultralytics")
        yolo_class = getattr(ultralytics_module, "YOLO")
        self._model = yolo_class(model_name)
        self._model.to(device)

    def detect(self, image_path: str) -> ObjectDetectionResult:
        try:
            results = self._model.predict(
                source=image_path,
                conf=self.confidence_threshold,
                device=self.device,
                verbose=False,
            )
            return self._parse_results(results)
        except Exception as exc:
            if self.fallback_model is not None:
                return self.fallback_model.detect(image_path)
            raise ObjectDetectionRuntimeError(f"YOLO detection failed: {exc}") from exc

    def _parse_results(self, results: Any) -> ObjectDetectionResult:
        detected: list[DetectedObject] = []
        for result in results:
            boxes = getattr(result, "boxes", None)
            if boxes is None:
                continue
            names = getattr(result, "names", {})
            for box in boxes:
                cls_id = int(box.cls[0]) if hasattr(box, "cls") and len(box.cls) > 0 else -1
                conf = float(box.conf[0]) if hasattr(box, "conf") and len(box.conf) > 0 else 0.0
                raw_xyxy = box.xyxy[0] if hasattr(box, "xyxy") and len(box.xyxy) > 0 else []
                xyxy = raw_xyxy.tolist() if hasattr(raw_xyxy, "tolist") else list(raw_xyxy)
                raw_label = names.get(cls_id, str(cls_id)) if isinstance(names, dict) else str(cls_id)
                label = normalize_label(raw_label)
                detected.append(
                    DetectedObject(
                        label=label,
                        confidence=round(conf, 4),
                        bbox=[round(v, 2) for v in xyxy],
                    )
                )
        return ObjectDetectionResult(
            objects=detected,
            model_name=f"yolo-{self.model_name}",
        )


def get_object_detection_model(settings: Settings) -> ObjectDetectionModel:
    provider = settings.object_detection_provider.lower().strip()
    if provider == "mock":
        return MockObjectDetectionModel()
    if provider == "yolo":
        try:
            fallback_model = MockObjectDetectionModel() if settings.object_detection_fallback_to_mock else None
            return YOLOObjectDetectionModel(
                model_name=settings.object_detection_model,
                device=settings.object_detection_device,
                confidence_threshold=settings.object_detection_confidence_threshold,
                fallback_model=fallback_model,
            )
        except ImportError as exc:
            if settings.object_detection_fallback_to_mock:
                return MockObjectDetectionModel()
            raise ObjectDetectionConfigurationError(
                "OBJECT_DETECTION_PROVIDER=yolo requires installing the optional object detection dependencies (backend[object-detection])."
            ) from exc
    raise ObjectDetectionConfigurationError(f"Unsupported OBJECT_DETECTION_PROVIDER: {settings.object_detection_provider}")
