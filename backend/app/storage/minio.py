from __future__ import annotations

from importlib import import_module

from app.storage.base import StorageBackend


class MinIOStorageConfigurationError(RuntimeError):
    pass


class MinIOStorage(StorageBackend):
    """MinIO/S3-compatible storage backend."""

    def __init__(
        self,
        *,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket: str,
        secure: bool = False,
    ) -> None:
        self.endpoint = endpoint
        self.bucket = bucket

        minio_module = import_module("minio")
        minio_class = getattr(minio_module, "Minio")
        self._client = minio_class(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure,
        )

        # Ensure bucket exists
        if not self._client.bucket_exists(bucket):
            self._client.make_bucket(bucket)

    def save_file(self, path: str, data: bytes) -> str:
        from io import BytesIO

        self._client.put_object(
            bucket_name=self.bucket,
            object_name=path,
            data=BytesIO(data),
            length=len(data),
        )
        return path

    def open_file(self, path: str) -> bytes:
        response = self._client.get_object(self.bucket, path)
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()

    def exists(self, path: str) -> bool:
        try:
            self._client.stat_object(self.bucket, path)
            return True
        except Exception:
            return False

    def get_media_url(self, path: str) -> str:
        # For MVP, return a URL that goes through the backend proxy
        return f"/api/v1/assets/media/{path}"

    def delete_file(self, path: str) -> bool:
        try:
            self._client.remove_object(self.bucket, path)
            return True
        except Exception:
            return False


def get_minio_storage(
    *,
    endpoint: str,
    access_key: str,
    secret_key: str,
    bucket: str,
    secure: bool = False,
) -> MinIOStorage:
    """Factory for MinIO storage with dependency check."""
    try:
        return MinIOStorage(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            bucket=bucket,
            secure=secure,
        )
    except ImportError as exc:
        raise MinIOStorageConfigurationError(
            "MinIO storage requires the minio package. Install with: pip install minio"
        ) from exc
