"""
Local integration test for apply_changes().

Verifies the full workflow without Telegram or a real API call.

Usage:
    python scripts/test_apply_changes.py
"""

from pathlib import Path
from unittest.mock import MagicMock, patch

import config.settings as settings_module
from config.settings import load_settings
from logger import setup_logging, get_logger
from domain.entities.material_spec import MaterialSpec
from domain.entities.scene_spec import SceneSpec
from domain.entities.render_session import RenderSession
from domain.enums import SessionStatus, MaterialFamily
from domain.value_objects.blender_command import BlenderCommand
from application.services.session_manager import SessionManager
from application.use_cases.apply_changes import apply_changes
from infrastructure.blender.subprocess_runner import BlenderResult

FAKE_RENDER_PATH = Path("/tmp/test_preview.png")


def make_session() -> RenderSession:
    mat = MaterialSpec(name="gold_yellow", family=MaterialFamily.METAL)
    scene = SceneSpec(material=mat)
    return RenderSession(user_id=99, obj_path=Path("ring.obj"), scene_spec=scene)


def make_gateway(commands: list[BlenderCommand]) -> MagicMock:
    gateway = MagicMock()
    gateway.interpret.return_value = commands
    return gateway


def run_test(label: str, user_message: str, blender_status: str) -> None:
    log = get_logger(__name__)
    log.info("--- %s ---", label)

    commands = [BlenderCommand.set_material("silver"), BlenderCommand.render()]
    gateway = make_gateway(commands)
    manager = SessionManager(make_session())

    fake_result = BlenderResult(
        status=blender_status,
        output_path=FAKE_RENDER_PATH if blender_status == "ok" else None,
        stdout="",
        returncode=0 if blender_status == "ok" else 1,
    )

    with patch("application.use_cases.apply_changes.write_command_file"), \
         patch("application.use_cases.apply_changes.run_blender", return_value=fake_result):
        output = apply_changes(
            user_message=user_message,
            manager=manager,
            gateway=gateway,
            blender_exe=Path("blender"),
            scene_runner=Path("scene_runner.py"),
            command_file=Path("/tmp/command.json"),
        )

    log.info("  output_path           : %s", output)
    log.info("  session.status        : %s", manager.session.status)
    log.info("  last_render           : %s", manager.last_render)
    log.info("  pending_commands count: %d", len(manager.pending_commands))

    assert manager.pending_commands == [], "commands not cleared after execution"
    if blender_status == "ok":
        assert output == FAKE_RENDER_PATH
        assert manager.session.status == SessionStatus.DONE
        assert manager.last_render == FAKE_RENDER_PATH
        log.info("  PASS")
    else:
        assert output is None
        assert manager.session.status == SessionStatus.FAILED
        log.info("  PASS")


def main() -> None:
    settings = load_settings()
    settings_module.settings = settings
    setup_logging(settings.app.log_level)

    run_test("Success path", "make it silver", blender_status="ok")
    run_test("Failure path", "make it gold",   blender_status="error")


if __name__ == "__main__":
    main()
