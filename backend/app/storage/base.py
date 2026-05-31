from abc import ABC, abstractmethod
from pathlib import Path


class StorageBackend(ABC):
    """Abstract base class for storage backends."""

    @abstractmethod
    def save_file(self, path: str, data: bytes) -> str:
        """Save data to storage and return the storage path."""
        raise NotImplementedError

    @abstractmethod
    def open_file(self, path: str) -> bytes:
        """Read data from storage."""
        raise NotImplementedError

    @abstractmethod
    def exists(self, path: str) -> bool:
        """Check if file exists in storage."""
        raise NotImplementedError

    @abstractmethod
    def get_media_url(self, path: str) -> str:
        """Get URL for accessing the file."""
        raise NotImplementedError

    @abstractmethod
    def delete_file(self, path: str) -> bool:
        """Delete file from storage. Returns True if deleted."""
        raise NotImplementedError
