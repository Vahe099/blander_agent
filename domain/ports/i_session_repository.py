from abc import ABC, abstractmethod

from domain.entities.render_session import RenderSession


class ISessionRepository(ABC):

    @abstractmethod
    def save(self, session: RenderSession) -> None: ...

    @abstractmethod
    def load(self, session_id: str) -> RenderSession | None: ...

    @abstractmethod
    def delete(self, session_id: str) -> None: ...
