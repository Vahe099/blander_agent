from pathlib import Path

from domain.entities.render_session import RenderSession
from domain.entities.scene_spec import SceneSpec
from domain.enums import SessionStatus
from domain.value_objects.blender_command import BlenderCommand


class SessionManager:
    """
    Manages the lifecycle of a single render session.
    Holds current commands and tracks the last rendered image.
    """

    def __init__(self, session: RenderSession) -> None:
        self._session = session
        self._pending_commands: list[BlenderCommand] = []

    # ── read ──────────────────────────────────────────────────────────────────

    @property
    def session(self) -> RenderSession:
        return self._session

    @property
    def pending_commands(self) -> list[BlenderCommand]:
        return list(self._pending_commands)

    @property
    def last_render(self) -> Path | None:
        return self._session.latest_render

    # ── write ─────────────────────────────────────────────────────────────────

    def set_commands(self, commands: list[BlenderCommand]) -> None:
        """Replace pending commands with a new list from the LLM."""
        self._pending_commands = list(commands)

    def clear_commands(self) -> None:
        """Consume pending commands after execution to prevent reuse."""
        self._pending_commands = []

    def mark_rendering(self) -> None:
        self._session.set_status(SessionStatus.RENDERING)

    def mark_done(self, render_path: Path) -> None:
        self._session.add_render(render_path)
        self._session.set_status(SessionStatus.DONE)

    def mark_failed(self) -> None:
        self._session.set_status(SessionStatus.FAILED)
