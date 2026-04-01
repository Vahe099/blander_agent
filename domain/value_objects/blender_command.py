from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class BlenderCommand:
    type:       str
    parameters: dict[str, object] = field(default_factory=dict)

    def __str__(self) -> str:
        return f"BlenderCommand({self.type}, {self.parameters})"

    @staticmethod
    def set_material(name: str) -> BlenderCommand:
        return BlenderCommand(type="set_material", parameters={"name": name})

    @staticmethod
    def rotate(axis: str, angle: float) -> BlenderCommand:
        return BlenderCommand(type="rotate", parameters={"axis": axis, "angle": angle})

    @staticmethod
    def set_camera(name: str) -> BlenderCommand:
        return BlenderCommand(type="set_camera", parameters={"name": name})

    @staticmethod
    def render() -> BlenderCommand:
        return BlenderCommand(type="render")
