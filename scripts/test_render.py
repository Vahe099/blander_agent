"""
End-to-end smoke test: user text -> LLM gateway -> command.json -> Blender -> result.

Usage:
    python scripts/test_render.py
    python scripts/test_render.py "make it silver and rotate"

Requires:
    - BLENDER_EXECUTABLE set in .env, or blender on PATH
    - .env with APP_WORKING_DIR configured
"""

import sys
from pathlib import Path

import config.settings as settings_module
from config.settings import load_settings
from logger import setup_logging, get_logger
from adapters.llm.anthropic_gateway import AnthropicGateway
from infrastructure.blender.command_writer import write_command_file
from infrastructure.blender.subprocess_runner import run_blender

SCENE_RUNNER = (
    Path(__file__).parent.parent / "infrastructure" / "blender" / "scripts" / "scene_runner.py"
)

DEFAULT_MESSAGE = "make it gold"


def main() -> None:
    settings = load_settings()
    settings_module.settings = settings
    setup_logging(settings.app.log_level)
    log = get_logger(__name__)

    user_message = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MESSAGE
    log.info("User message: %r", user_message)

    # 1. Interpret message -> commands
    gateway = AnthropicGateway()
    commands = gateway.interpret(user_message, context={})
    log.info("Commands from gateway: %d", len(commands))
    for cmd in commands:
        log.info("  %s", cmd)

    # 2. Write command.json
    session_dir = settings.app.working_dir / "sessions" / "test_session"
    command_file = session_dir / "command.json"
    write_command_file(commands, command_file)
    log.info("command.json written: %s", command_file)

    # 3. Run Blender
    log.info("Launching Blender...")
    result = run_blender(
        blender_exe=settings.blender.executable,
        script=SCENE_RUNNER,
        command_file=command_file,
    )

    # 4. Print result
    log.info("status     : %s", result.status)
    log.info("output_path: %s", result.output_path)
    log.info("returncode : %s", result.returncode)

    if result.stdout.strip():
        log.info("--- Blender stdout ---\n%s", result.stdout.strip())


if __name__ == "__main__":
    main()
