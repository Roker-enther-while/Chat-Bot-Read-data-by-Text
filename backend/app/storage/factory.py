from __future__ import annotations

from app.core.config import Settings
from app.storage.base import StorageBackend
from app.storage.local import LocalStorage
from app.storage.minio import MinIOStorageConfigurationError, get_minio_storage


class StorageConfigurationError(RuntimeError):
    pass


def get_storage_backend(settings: Settings) -> StorageBackend:
    """Factory for storage backends based on configuration."""
    backend = getattr(settings, "storage_backend", "local")

    if backend == "local":
        return LocalStorage(settings.storage_root)

    if backend == "minio":
        try:
            return get_minio_storage(
                endpoint=settings.minio_endpoint,
                access_key=settings.minio_access_key,
                secret_key=settings.minio_secret_key,
                bucket=settings.minio_bucket,
                secure=settings.minio_secure,
            )
        except MinIOStorageConfigurationError as exc:
            raise StorageConfigurationError(str(exc)) from exc

    raise StorageConfigurationError(f"Unsupported storage backend: {backend}")
