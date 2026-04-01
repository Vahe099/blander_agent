from abc import ABC, abstractmethod

from domain.value_objects.blender_command import BlenderCommand


class ILLMGateway(ABC):

    @abstractmethod
    def interpret(self, user_message: str, context: dict[str, object]) -> list[BlenderCommand]:
        """Translate a user's natural-language message into a list of BlenderCommands."""
