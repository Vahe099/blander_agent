from abc import ABC, abstractmethod
from pathlib import Path


class INotifier(ABC):

    @abstractmethod
    def send_message(self, user_id: int, text: str) -> None: ...

    @abstractmethod
    def send_image(self, user_id: int, image_path: Path, caption: str = "") -> None: ...
