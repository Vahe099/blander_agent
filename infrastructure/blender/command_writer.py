import json
from pathlib import Path

from domain.value_objects.blender_command import BlenderCommand


def write_command_file(commands: list[BlenderCommand], path: Path) -> None:
    payload = [
        {"type": cmd.type, "parameters": dict(cmd.parameters)}
        for cmd in commands
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
