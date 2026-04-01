import json
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class BlenderResult:
    status:      str         # "ok" | "error"
    output_path: Path | None
    stdout:      str
    returncode:  int


def run_blender(
    blender_exe:  Path,
    script:       Path,
    command_file: Path,
) -> BlenderResult:
    cmd = [
        str(blender_exe),
        "--background",
        "--python", str(script),
        "--",
        str(command_file),
    ]

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        return BlenderResult(
            status="error",
            output_path=None,
            stdout=f"Blender executable not found: {blender_exe}",
            returncode=-1,
        )

    result_file = command_file.parent / "result.json"

    if not result_file.exists():
        return BlenderResult(
            status="error",
            output_path=None,
            stdout=proc.stdout + proc.stderr,
            returncode=proc.returncode,
        )

    with result_file.open("r", encoding="utf-8") as f:
        data = json.load(f)

    output_path = Path(data["output_path"]) if data.get("output_path") else None

    return BlenderResult(
        status=data.get("status", "error"),
        output_path=output_path,
        stdout=proc.stdout + proc.stderr,
        returncode=proc.returncode,
    )
