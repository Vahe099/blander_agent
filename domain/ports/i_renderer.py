from abc import ABC, abstractmethod
from pathlib import Path

from domain.entities.render_session import RenderSession
from domain.value_objects.blender_command import BlenderCommand


class IRenderer(ABC):

    @abstractmethod
    def execute(self, session: RenderSession, commands: list[BlenderCommand]) -> Path:
        """Apply commands to the scene and return the path of the rendered image."""
