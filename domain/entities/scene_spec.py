from __future__ import annotations
from dataclasses import dataclass, replace
from domain.entities.material_spec import MaterialSpec


@dataclass(frozen=True)
class SceneSpec:
    material: MaterialSpec
    studio:   str = "ring_studio_v1"
    camera:   str = "ring_front"
    lighting: str = "three_point_soft"

    def with_material(self, material: MaterialSpec) -> SceneSpec:
        return replace(self, material=material)

    def with_camera(self, camera: str) -> SceneSpec:
        return replace(self, camera=camera)

    def with_lighting(self, lighting: str) -> SceneSpec:
        return replace(self, lighting=lighting)
