# NOTE: This file runs inside Blender's embedded Python (bpy).
# Do NOT import anything from the main project venv here.

import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

import bpy
import json
import math
import os
import sys

from scene_builder import build_scene


# ── command handlers ──────────────────────────────────────────────────────────

def cmd_set_material(name: str) -> None:
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.8, 0.7, 0.3, 1.0)

    obj = bpy.data.objects.get("RingPlaceholder")
    if obj:
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)


def cmd_rotate(axis: str, angle: float) -> None:
    obj = bpy.data.objects.get("RingPlaceholder")
    if obj is None:
        return
    rad = math.radians(angle)
    if axis == "X":
        obj.rotation_euler[0] += rad
    elif axis == "Y":
        obj.rotation_euler[1] += rad
    elif axis == "Z":
        obj.rotation_euler[2] += rad


def cmd_render(output_path: str) -> None:
    bpy.context.scene.render.filepath = output_path
    bpy.ops.render.render(write_still=True)


# ── dispatch ──────────────────────────────────────────────────────────────────

def run_command(command: dict) -> None:
    kind = command.get("type")
    params = command.get("parameters", {})

    if kind == "set_material":
        cmd_set_material(params["name"])
    elif kind == "rotate":
        cmd_rotate(params["axis"], params["angle"])
    elif kind == "render":
        cmd_render(params.get("output_path", "/tmp/render.png"))
    else:
        print(f"[scene_runner] Unknown command: {kind}")


# ── loaders ───────────────────────────────────────────────────────────────────

def load_commands_from_file(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_command_file_arg() -> str | None:
    if "--" in sys.argv:
        extra = sys.argv[sys.argv.index("--") + 1:]
        if extra:
            return extra[0]
    return None


# ── result output ─────────────────────────────────────────────────────────────

def write_result(result_path: str, status: str, output_path: str | None) -> None:
    result = {"status": status, "output_path": output_path}
    with open(result_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"[scene_runner] Result written to: {result_path}")


def get_render_output_path(commands: list[dict]) -> str | None:
    for cmd in reversed(commands):
        if cmd.get("type") == "render":
            return cmd.get("parameters", {}).get("output_path")
    return None


# ── hardcoded fallback ────────────────────────────────────────────────────────

COMMANDS = [
    {"type": "set_material", "parameters": {"name": "gold_yellow"}},
    {"type": "rotate",       "parameters": {"axis": "Z", "angle": 15.0}},
    {"type": "render",       "parameters": {"output_path": "/tmp/preview_01.png"}},
]


# ── entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    command_path = get_command_file_arg()

    if command_path:
        print(f"[scene_runner] Loading commands from: {command_path}")
        commands = load_commands_from_file(command_path)
        result_path = os.path.join(os.path.dirname(command_path), "result.json")
    else:
        print("[scene_runner] No command file given — using hardcoded commands")
        commands = COMMANDS
        result_path = "/tmp/result.json"

    try:
        build_scene()
        for command in commands:
            print(f"[scene_runner] Running: {command['type']}")
            run_command(command)
        output_path = get_render_output_path(commands)
        write_result(result_path, "ok", output_path)
    except Exception as e:
        print(f"[scene_runner] Error: {e}")
        write_result(result_path, "error", None)

    print("[scene_runner] Done.")
