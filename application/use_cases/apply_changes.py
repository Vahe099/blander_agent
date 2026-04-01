from pathlib import Path

from application.services.session_manager import SessionManager
from domain.ports.i_llm_gateway import ILLMGateway
from domain.value_objects.blender_command import BlenderCommand
from infrastructure.blender.command_writer import write_command_file
from infrastructure.blender.subprocess_runner import run_blender


def apply_changes(
    user_message:  str,
    manager:       SessionManager,
    gateway:       ILLMGateway,
    blender_exe:   Path,
    scene_runner:  Path,
    command_file:  Path,
) -> Path | None:
    """
    Full workflow: user message -> LLM -> Blender -> rendered image path.
    Returns the output image path, or None if rendering failed.
    """
    # 1. LLM -> commands
    commands = gateway.interpret(user_message, context={})

    # Inject explicit output_path into render commands that lack one
    render_path = command_file.parent / f"{manager.session.id}_render.png"
    commands = [
        BlenderCommand(type=cmd.type, parameters={**cmd.parameters, "output_path": str(render_path)})
        if cmd.type == "render" and "output_path" not in cmd.parameters
        else cmd
        for cmd in commands
    ]

    # 2. Stage commands on session
    manager.set_commands(commands)

    # 3. Write command.json
    write_command_file(commands, command_file)

    # 4. Run Blender
    manager.mark_rendering()
    result = run_blender(
        blender_exe=blender_exe,
        script=scene_runner,
        command_file=command_file,
    )

    # 5. Update session
    if result.status == "ok" and result.output_path:
        manager.mark_done(result.output_path)
    else:
        manager.mark_failed()

    # 6. Clear staged commands
    manager.clear_commands()

    return result.output_path if result.status == "ok" else None
