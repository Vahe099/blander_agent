from abc import ABC, abstractmethod
from pathlib import Path


class IFileStorage(ABC):

    @abstractmethod
    def save(self, source: Path, destination: str) -> Path:
        """Persist a file and return its stored path."""

    @abstractmethod
    def delete(self, path: str) -> None: ...
