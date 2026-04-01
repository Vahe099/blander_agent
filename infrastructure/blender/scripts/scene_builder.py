# NOTE: This file runs inside Blender's embedded Python (bpy).
# Do NOT import anything from the main project venv here.

import bpy


def clear_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()

    for block in bpy.data.meshes:
        bpy.data.meshes.remove(block)


def add_placeholder(location: tuple = (0.0, 0.0, 0.0)) -> bpy.types.Object:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = "RingPlaceholder"
    return obj


def setup_camera(location: tuple = (0.0, -4.0, 1.5), rotation_deg: tuple = (80.0, 0.0, 0.0)) -> bpy.types.Object:
    bpy.ops.object.camera_add(location=location)
    cam = bpy.context.active_object
    cam.name = "StudioCamera"

    import math
    cam.rotation_euler = tuple(math.radians(a) for a in rotation_deg)

    bpy.context.scene.camera = cam
    return cam


def setup_lighting() -> None:
    # Key light
    bpy.ops.object.light_add(type="AREA", location=(3.0, -2.0, 4.0))
    key = bpy.context.active_object
    key.name = "KeyLight"
    key.data.energy = 500.0
    key.data.size = 2.0

    # Fill light
    bpy.ops.object.light_add(type="AREA", location=(-3.0, -1.0, 3.0))
    fill = bpy.context.active_object
    fill.name = "FillLight"
    fill.data.energy = 150.0
    fill.data.size = 2.0

    # Rim light
    bpy.ops.object.light_add(type="AREA", location=(0.0, 3.0, 3.0))
    rim = bpy.context.active_object
    rim.name = "RimLight"
    rim.data.energy = 200.0
    rim.data.size = 1.0


def build_scene() -> None:
    clear_scene()
    add_placeholder()
    setup_camera()
    setup_lighting()


if __name__ == "__main__":
    build_scene()
