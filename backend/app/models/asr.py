from __future__ import annotations

from dataclasses import dataclass, field
from importlib import import_module
from pathlib import Path
from re import sub
from typing import Any

from app.core.config import Settings


class ASRConfigurationError(RuntimeError):
    pass


class ASRRuntimeError(RuntimeError):
    pass


@dataclass(frozen=True)
class ASRResult:
    text: str
    language: str | None = None
    confidence: float = 0.45
    segments: list[dict] = field(default_factory=list)
    model_name: str = "mock_asr"


class ASRModel:
    def transcribe(self, audio_path: str) -> ASRResult:
        raise NotImplementedError


class MockASRModel(ASRModel):
    def transcribe(self, audio_path: str) -> ASRResult:
        filename = Path(audio_path).name
        stem = Path(audio_path).stem
        readable = sub(r"[_-]+", " ", stem)
        readable = sub(r"[^0-9A-Za-zÀ-ỹ ]+", " ", readable).strip()
        suffix = f" containing {readable}" if readable else ""
        return ASRResult(
            text=f"Mock transcript for audio file {filename}{suffix}",
            language=None,
            confidence=0.45,
            segments=[],
            model_name="mock_asr",
        )


class WhisperASRModel(ASRModel):
    def __init__(
        self,
        *,
        model_name: str = "base",
        device: str = "cpu",
        language: str | None = None,
        fallback_model: ASRModel | None = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self.language = language
        self.fallback_model = fallback_model
        module = import_module("whisper")
        self._load_model = getattr(module, "load_model")
        self._model = self._load_model(model_name, device=device)

    def transcribe(self, audio_path: str) -> ASRResult:
        try:
            options: dict[str, Any] = {}
            if self.language:
                options["language"] = self.language
            result = self._model.transcribe(audio_path, **options)
            return self._parse_result(result)
        except Exception as exc:
            if self.fallback_model is not None:
                return self.fallback_model.transcribe(audio_path)
            raise ASRRuntimeError(f"Whisper transcription failed: {exc}") from exc

    def _parse_result(self, result: dict[str, Any]) -> ASRResult:
        text = str(result.get("text", "")).strip()
        language = result.get("language")
        segments_raw = result.get("segments", [])
        segments: list[dict] = []
        confidences: list[float] = []

        for segment in segments_raw:
            seg: dict[str, Any] = {
                "start": float(segment.get("start", 0.0)),
                "end": float(segment.get("end", 0.0)),
                "text": str(segment.get("text", "")).strip(),
            }
            if "avg_logprob" in segment:
                seg["avg_logprob"] = float(segment["avg_logprob"])
            if "no_speech_prob" in segment:
                seg["no_speech_prob"] = float(segment["no_speech_prob"])
                confidences.append(1.0 - seg["no_speech_prob"])
            segments.append(seg)

        confidence = sum(confidences) / len(confidences) if confidences else (1.0 if text else 0.0)

        return ASRResult(
            text=text,
            language=language,
            confidence=confidence,
            segments=segments,
            model_name=f"whisper-{self.model_name}",
        )


def get_asr_model(settings: Settings) -> ASRModel:
    provider = settings.asr_provider.lower().strip()
    if provider == "mock":
        return MockASRModel()
    if provider == "whisper":
        try:
            fallback_model = MockASRModel() if settings.asr_fallback_to_mock else None
            return WhisperASRModel(
                model_name=settings.asr_model,
                device=settings.asr_device,
                language=settings.asr_language or None,
                fallback_model=fallback_model,
            )
        except ImportError as exc:
            if settings.asr_fallback_to_mock:
                return MockASRModel()
            raise ASRConfigurationError(
                "ASR_PROVIDER=whisper requires installing the optional ASR dependencies (backend[asr])."
            ) from exc
    raise ASRConfigurationError(f"Unsupported ASR_PROVIDER: {settings.asr_provider}")
