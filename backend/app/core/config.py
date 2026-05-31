from functools import lru_cache
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    project_name: str = "VietMIRA"
    environment: str = "local"
    api_v1_prefix: str = "/api/v1"

    database_url: str = "postgresql+psycopg://vietmira:vietmira@localhost:5432/vietmira"
    qdrant_url: str = "http://localhost:6333"
    redis_url: str = "redis://localhost:6379/0"
    image_embedding_dim: int = 64
    text_embedding_dim: int = 64
    image_embedding_provider: str = "mock"
    text_embedding_provider: str = "mock"
    image_embedding_model: str = "sentence-transformers/clip-ViT-B-32"
    text_embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    embedding_device: str = "cpu"
    embedding_fallback_to_mock: bool = True
    image_collection_name: str = "image_frames_clip"
    text_collection_name: str = "text_chunks_dense"
    audio_collection_name: str = "audio_text_dense"
    enable_qdrant_indexing: bool = True
    ocr_provider: str = "mock"
    ocr_language: str = "vi"
    ocr_use_gpu: bool = False
    ocr_fallback_to_mock: bool = True

    asr_provider: str = "mock"
    asr_model: str = "base"
    asr_language: str = "vi"
    asr_device: str = "cpu"
    asr_fallback_to_mock: bool = True

    captioning_provider: str = "mock"
    captioning_model: str = "Salesforce/blip-image-captioning-base"
    captioning_device: str = "cpu"
    captioning_fallback_to_mock: bool = True
    captioning_max_new_tokens: int = 64

    object_detection_provider: str = "mock"
    object_detection_model: str = "yolov8n.pt"
    object_detection_device: str = "cpu"
    object_detection_confidence_threshold: float = 0.25
    object_detection_fallback_to_mock: bool = True

    reranker_provider: str = "none"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    reranker_device: str = "cpu"
    reranker_top_k: int = 50
    reranker_fallback_to_mock: bool = True

    video_extract_audio: bool = True
    video_audio_asr_enabled: bool = True
    video_audio_sample_rate: int = 16000
    video_audio_output_format: str = "wav"

    max_upload_size_mb: int = 200
    allowed_image_extensions: str = ".jpg,.jpeg,.png,.webp,.bmp"
    allowed_video_extensions: str = ".mp4,.avi,.mov,.mkv,.webm"
    allowed_audio_extensions: str = ".wav,.mp3,.m4a,.flac,.ogg"
    allowed_text_extensions: str = ".txt,.json,.csv,.md,.pdf,.docx"

    storage_backend: str = "local"
    minio_endpoint: str = "http://minio:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "vietmira-media"
    minio_secure: bool = False

    data_source_mode: str = "demo"
    official_data_root: Path = Path("./data/official")
    demo_data_root: Path = Path("./data/demo_live")

    media_root: Path = Path("./data/media")
    storage_root: Path = Path("./data/raw")
    processed_root: Path = Path("./data/processed")
    video_keyframe_interval_seconds: float = 5.0
    video_max_keyframes: int = 20
    text_chunk_size: int = 800
    text_chunk_overlap: int = 100
    max_text_ingest_chars: int = 200_000
    public_media_url: str = "/media"
    backend_cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    health_fail_on_dependency_error: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @field_validator("backend_cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            return [item.strip() for item in value.split(",") if item.strip()]
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
