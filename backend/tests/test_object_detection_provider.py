import pytest

from app.core.config import Settings
from app.models.object_detection import (
    DetectedObject,
    MockObjectDetectionModel,
    ObjectDetectionConfigurationError,
    ObjectDetectionResult,
    ObjectDetectionRuntimeError,
    YOLOObjectDetectionModel,
    get_object_detection_model,
    normalize_label,
)


def test_object_detection_factory_returns_mock_by_default():
    model = get_object_detection_model(Settings())

    assert isinstance(model, MockObjectDetectionModel)


def test_object_detection_factory_returns_mock_for_explicit_mock_provider():
    model = get_object_detection_model(Settings(object_detection_provider="mock"))

    assert isinstance(model, MockObjectDetectionModel)


def test_object_detection_factory_rejects_unknown_provider():
    with pytest.raises(ObjectDetectionConfigurationError, match="Unsupported OBJECT_DETECTION_PROVIDER"):
        get_object_detection_model(Settings(object_detection_provider="unknown"))


def test_yolo_missing_dependency_falls_back_to_mock(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing ultralytics")

    monkeypatch.setattr("app.models.object_detection.import_module", fail_import)

    model = get_object_detection_model(Settings(object_detection_provider="yolo", object_detection_fallback_to_mock=True))

    assert isinstance(model, MockObjectDetectionModel)


def test_yolo_missing_dependency_raises_when_fallback_disabled(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing ultralytics")

    monkeypatch.setattr("app.models.object_detection.import_module", fail_import)

    with pytest.raises(ObjectDetectionConfigurationError, match="requires installing"):
        get_object_detection_model(Settings(object_detection_provider="yolo", object_detection_fallback_to_mock=False))


def test_mock_object_detection_model_extracts_person_from_filename():
    model = MockObjectDetectionModel()

    result = model.detect("person_walking.jpg")

    assert len(result.objects) == 1
    assert result.objects[0].label == "person"
    assert result.objects[0].confidence == 0.85
    assert result.model_name == "mock_object_detection"


def test_mock_object_detection_model_extracts_motorbike_from_filename():
    model = MockObjectDetectionModel()

    result = model.detect("red_motorbike.png")

    assert len(result.objects) == 1
    assert result.objects[0].label == "motorbike"


def test_mock_object_detection_model_extracts_multiple_objects():
    model = MockObjectDetectionModel()

    result = model.detect("person_and_motorbike.jpg")

    labels = {obj.label for obj in result.objects}
    assert "person" in labels
    assert "motorbike" in labels


def test_mock_object_detection_model_returns_empty_for_unknown():
    model = MockObjectDetectionModel()

    result = model.detect("landscape.jpg")

    assert result.objects == []
    assert result.model_name == "mock_object_detection"


def test_mock_object_detection_model_is_deterministic():
    model = MockObjectDetectionModel()

    result1 = model.detect("person_motorbike.jpg")
    result2 = model.detect("person_motorbike.jpg")

    assert len(result1.objects) == len(result2.objects)
    assert [obj.label for obj in result1.objects] == [obj.label for obj in result2.objects]


def test_yolo_model_parses_results(monkeypatch):
    class FakeBox:
        def __init__(self, cls, conf, xyxy):
            self.cls = [cls]
            self.conf = [conf]
            self.xyxy = [xyxy]

    class FakeResult:
        def __init__(self):
            self.boxes = [FakeBox(0, 0.95, [10, 20, 100, 200]), FakeBox(2, 0.80, [50, 60, 150, 160])]
            self.names = {0: "person", 1: "bicycle", 2: "car"}

    class FakeYOLO:
        def __init__(self, _model_name):
            pass

        def to(self, _device):
            return self

        def predict(self, **_kwargs):
            return [FakeResult()]

    class FakeUltralyticsModule:
        YOLO = FakeYOLO

    monkeypatch.setattr("app.models.object_detection.import_module", lambda _name: FakeUltralyticsModule)

    model = YOLOObjectDetectionModel(model_name="yolov8n.pt", device="cpu")
    result = model.detect("test.jpg")

    assert len(result.objects) == 2
    assert result.objects[0].label == "person"
    assert result.objects[0].confidence == 0.95
    assert result.objects[0].bbox == [10, 20, 100, 200]
    assert result.objects[1].label == "car"
    assert result.model_name == "yolo-yolov8n.pt"


def test_yolo_model_handles_empty_results(monkeypatch):
    class FakeResult:
        def __init__(self):
            self.boxes = []
            self.names = {0: "person"}

    class FakeYOLO:
        def __init__(self, _model_name):
            pass

        def to(self, _device):
            return self

        def predict(self, **_kwargs):
            return [FakeResult()]

    class FakeUltralyticsModule:
        YOLO = FakeYOLO

    monkeypatch.setattr("app.models.object_detection.import_module", lambda _name: FakeUltralyticsModule)

    model = YOLOObjectDetectionModel(model_name="yolov8n.pt", device="cpu")
    result = model.detect("empty.jpg")

    assert result.objects == []


def test_yolo_model_falls_back_on_runtime_error(monkeypatch):
    class FailingYOLO:
        def __init__(self, _model_name):
            pass

        def to(self, _device):
            return self

        def predict(self, **_kwargs):
            raise RuntimeError("CUDA out of memory")

    class FakeUltralyticsModule:
        YOLO = FailingYOLO

    monkeypatch.setattr("app.models.object_detection.import_module", lambda _name: FakeUltralyticsModule)

    fallback = MockObjectDetectionModel()
    model = YOLOObjectDetectionModel(model_name="yolov8n.pt", device="cpu", fallback_model=fallback)
    result = model.detect("person.jpg")

    assert result.objects[0].label == "person"
    assert result.model_name == "mock_object_detection"


def test_yolo_model_raises_when_fallback_disabled(monkeypatch):
    class FailingYOLO:
        def __init__(self, _model_name):
            pass

        def to(self, _device):
            return self

        def predict(self, **_kwargs):
            raise RuntimeError("CUDA out of memory")

    class FakeUltralyticsModule:
        YOLO = FailingYOLO

    monkeypatch.setattr("app.models.object_detection.import_module", lambda _name: FakeUltralyticsModule)

    model = YOLOObjectDetectionModel(model_name="yolov8n.pt", device="cpu", fallback_model=None)

    with pytest.raises(ObjectDetectionRuntimeError, match="YOLO detection failed"):
        model.detect("test.jpg")


def test_normalize_label_maps_common_terms():
    assert normalize_label("person") == "person"
    assert normalize_label("Person") == "person"
    assert normalize_label("motorbike") == "motorbike"
    assert normalize_label("motorcycle") == "motorbike"
    assert normalize_label("car") == "car"
    assert normalize_label("automobile") == "car"
    assert normalize_label("dog") == "dog"
    assert normalize_label("cat") == "cat"
    assert normalize_label("signboard") == "signboard"


def test_normalize_label_passes_unknown_through():
    assert normalize_label("bicycle") == "bicycle"
    assert normalize_label("unknown_class") == "unknown_class"


def test_detected_object_dataclass():
    obj = DetectedObject(label="person", confidence=0.95, bbox=[10, 20, 100, 200])
    assert obj.label == "person"
    assert obj.confidence == 0.95
    assert obj.bbox == [10, 20, 100, 200]


def test_object_detection_result_dataclass():
    result = ObjectDetectionResult(
        objects=[DetectedObject(label="person", confidence=0.95, bbox=[10, 20, 100, 200])],
        model_name="test",
    )
    assert len(result.objects) == 1
    assert result.model_name == "test"
