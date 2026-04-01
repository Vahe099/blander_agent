import asyncio
from pathlib import Path

from aiogram import Router
from aiogram.types import FSInputFile, Message

from application.services.session_manager import SessionManager
from application.use_cases.apply_changes import apply_changes
from domain.entities.material_spec import MaterialSpec
from domain.entities.scene_spec import SceneSpec
from domain.entities.render_session import RenderSession
from domain.enums import MaterialFamily
from domain.ports.i_llm_gateway import ILLMGateway

router = Router()

# In-memory sessions keyed by user_id — no persistence yet
_sessions: dict[int, SessionManager] = {}


def _get_or_create_manager(user_id: int, obj_path: Path) -> SessionManager:
    if user_id not in _sessions:
        mat = MaterialSpec(name="gold_yellow", family=MaterialFamily.METAL)
        scene = SceneSpec(material=mat)
        session = RenderSession(user_id=user_id, obj_path=obj_path, scene_spec=scene)
        _sessions[user_id] = SessionManager(session)
    return _sessions[user_id]


def make_handler(
    gateway:          ILLMGateway,
    blender_exe:      Path,
    scene_runner:     Path,
    command_base_dir: Path,
    obj_path:         Path,
):
    @router.message()
    async def handle_message(message: Message) -> None:
        user_id = message.from_user.id
        text = message.text or ""

        await message.answer("Rendering...")

        manager = _get_or_create_manager(user_id, obj_path)
        command_base_dir.mkdir(parents=True, exist_ok=True)
        command_file = command_base_dir / f"{user_id}_command.json"

        output_path = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: apply_changes(
                user_message=text,
                manager=manager,
                gateway=gateway,
                blender_exe=blender_exe,
                scene_runner=scene_runner,
                command_file=command_file,
            ),
        )

        if output_path and output_path.exists():
            await message.answer_photo(FSInputFile(output_path))
        else:
            await message.answer("Rendering failed. Please try again.")
