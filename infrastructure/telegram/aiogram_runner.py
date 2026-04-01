import asyncio
from pathlib import Path

from aiogram import Bot, Dispatcher

from adapters.telegram.bot_controller import make_handler, router
from domain.ports.i_llm_gateway import ILLMGateway


async def _run(token: str) -> None:
    bot = Bot(token=token)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)


def run_bot(
    token:            str,
    gateway:          ILLMGateway,
    blender_exe:      Path,
    scene_runner:     Path,
    command_base_dir: Path,
    obj_path:         Path,
) -> None:
    make_handler(
        gateway=gateway,
        blender_exe=blender_exe,
        scene_runner=scene_runner,
        command_base_dir=command_base_dir,
        obj_path=obj_path,
    )
    asyncio.run(_run(token))
