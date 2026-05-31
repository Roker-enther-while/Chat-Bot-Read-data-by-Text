import pytest

from app.core.config import Settings
from app.models.asr import ASRConfigurationError, ASRRuntimeError, MockASRModel, WhisperASRModel, get_asr_model


def test_asr_factory_returns_mock_by_default():
    model = get_asr_model(Settings())

    assert isinstance(model, MockASRModel)
    result = model.transcribe("sample_audio.mp3")
    assert "Mock transcript" in result.text
    assert result.model_name == "mock_asr"


def test_asr_factory_returns_mock_for_explicit_mock_provider():
    model = get_asr_model(Settings(asr_provider="mock"))

    assert isinstance(model, MockASRModel)


def test_asr_factory_rejects_unknown_provider():
    with pytest.raises(ASRConfigurationError, match="Unsupported ASR_PROVIDER"):
        get_asr_model(Settings(asr_provider="unknown"))


def test_whisper_missing_dependency_falls_back_to_mock(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing whisper")

    monkeypatch.setattr("app.models.asr.import_module", fail_import)

    model = get_asr_model(Settings(asr_provider="whisper", asr_fallback_to_mock=True))

    assert isinstance(model, MockASRModel)


def test_whisper_missing_dependency_raises_when_fallback_disabled(monkeypatch):
    def fail_import(_name):
        raise ImportError("missing whisper")

    monkeypatch.setattr("app.models.asr.import_module", fail_import)

    with pytest.raises(ASRConfigurationError, match="requires installing"):
        get_asr_model(Settings(asr_provider="whisper", asr_fallback_to_mock=False))


def test_whisper_model_parses_result(monkeypatch):
    class FakeWhisperModel:
        def transcribe(self, _audio_path, **_kwargs):
            return {
                "text": "Xin chao cac ban",
                "language": "vi",
                "segments": [
                    {
                        "start": 0.0,
                        "end": 2.5,
                        "text": "Xin chao",
                        "avg_logprob": -0.3,
                        "no_speech_prob": 0.1,
                    },
                    {
                        "start": 2.5,
                        "end": 5.0,
                        "text": "cac ban",
                        "avg_logprob": -0.2,
                        "no_speech_prob": 0.05,
                    },
                ],
            }

    class FakeWhisper:
        def load_model(self, _name, device="cpu"):
            return FakeWhisperModel()

    class FakeModule:
        load_model = FakeWhisper().load_model

    monkeypatch.setattr("app.models.asr.import_module", lambda _name: FakeModule)

    model = WhisperASRModel(model_name="base", device="cpu", language="vi")
    result = model.transcribe("audio.wav")

    assert result.text == "Xin chao cac ban"
    assert result.language == "vi"
    assert result.model_name == "whisper-base"
    assert len(result.segments) == 2
    assert result.confidence > 0.8


def test_whisper_model_handles_empty_transcript(monkeypatch):
    class FakeWhisperModel:
        def transcribe(self, _audio_path, **_kwargs):
            return {"text": "", "language": None, "segments": []}

    class FakeWhisper:
        def load_model(self, _name, device="cpu"):
            return FakeWhisperModel()

    class FakeModule:
        load_model = FakeWhisper().load_model

    monkeypatch.setattr("app.models.asr.import_module", lambda _name: FakeModule)

    model = WhisperASRModel(model_name="base", device="cpu")
    result = model.transcribe("silence.wav")

    assert result.text == ""
    assert result.confidence == 0.0
    assert result.segments == []


def test_whisper_model_falls_back_on_runtime_error(monkeypatch):
    class FailingWhisperModel:
        def transcribe(self, _audio_path, **_kwargs):
            raise RuntimeError("CUDA out of memory")

    class FakeWhisper:
        def load_model(self, _name, device="cpu"):
            return FailingWhisperModel()

    class FakeModule:
        load_model = FakeWhisper().load_model

    monkeypatch.setattr("app.models.asr.import_module", lambda _name: FakeModule)

    fallback = MockASRModel()
    model = WhisperASRModel(model_name="base", device="cpu", fallback_model=fallback)
    result = model.transcribe("audio.wav")

    assert "Mock transcript" in result.text
    assert result.model_name == "mock_asr"


def test_whisper_model_raises_when_fallback_disabled(monkeypatch):
    class FailingWhisperModel:
        def transcribe(self, _audio_path, **_kwargs):
            raise RuntimeError("CUDA out of memory")

    class FakeWhisper:
        def load_model(self, _name, device="cpu"):
            return FailingWhisperModel()

    class FakeModule:
        load_model = FakeWhisper().load_model

    monkeypatch.setattr("app.models.asr.import_module", lambda _name: FakeModule)

    model = WhisperASRModel(model_name="base", device="cpu", fallback_model=None)

    with pytest.raises(ASRRuntimeError, match="Whisper transcription failed"):
        model.transcribe("audio.wav")


def test_mock_asr_model_is_deterministic():
    model = MockASRModel()

    result1 = model.transcribe("test_audio.mp3")
    result2 = model.transcribe("test_audio.mp3")

    assert result1.text == result2.text
    assert result1.confidence == result2.confidence
    assert result1.model_name == result2.model_name


def test_mock_asr_model_extracts_filename():
    model = MockASRModel()

    result = model.transcribe("path/to/meeting_notes.wav")

    assert "meeting notes" in result.text
    assert result.model_name == "mock_asr"
