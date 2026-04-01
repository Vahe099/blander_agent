import config.settings as settings_module
from config.settings import load_settings
from logger import setup_logging, get_logger
from pathlib import Path

from adapters.llm.anthropic_gateway import AnthropicGateway
from infrastructure.telegram.aiogram_runner import run_bot

SCENE_RUNNER = (
    Path(__file__).parent / "infrastructure" / "blender" / "scripts" / "scene_runner.py"
)


def main() -> None:
    settings = load_settings()
    settings_module.settings = settings

    setup_logging(settings.app.log_level)
    log = get_logger(__name__)

    log.info("Starting %s (env=%s, debug=%s)", settings.app.name, settings.app.env, settings.app.debug)

    gateway = AnthropicGateway(
        api_key=settings.llm.api_key,
        model=settings.llm.main_model,
    )

    command_base_dir = settings.app.working_dir / "sessions" / "commands"
    obj_path = settings.app.working_dir / "sessions" / "placeholder.obj"

    log.info("Blender  : %s", settings.blender.executable)
    log.info("Bot      : starting polling...")

    run_bot(
        token=settings.telegram.bot_token,
        gateway=gateway,
        blender_exe=settings.blender.executable,
        scene_runner=SCENE_RUNNER,
        command_base_dir=command_base_dir,
        obj_path=obj_path,
    )


if __name__ == "__main__":
    main()
