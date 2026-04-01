import json
import re

import anthropic

from domain.ports.i_llm_gateway import ILLMGateway
from domain.value_objects.blender_command import BlenderCommand


_SYSTEM_PROMPT = """\
You are a Blender scene controller for a jewelry rendering system.

Respond with ONLY a valid JSON array. No explanation. No markdown. No code blocks. Raw JSON only.

## Commands

set_material  {"type": "set_material", "parameters": {"name": "<material>"}}
set_camera    {"type": "set_camera",   "parameters": {"name": "<camera>"}}
rotate        {"type": "rotate",       "parameters": {"axis": "X"|"Y"|"Z", "angle": <float>}}
render        {"type": "render",       "parameters": {}}

## Valid values

Materials: gold_yellow, gold_rose, silver, platinum, diamond
Cameras:   ring_front, ring_top, ring_side

## Rules

- Output ONLY a JSON array, nothing else.
- The last command MUST always be render.
- Use only the command types listed above.
- If the request is unclear, output only a render command.

## Examples

User: make it silver
[
  {"type": "set_material", "parameters": {"name": "silver"}},
  {"type": "render", "parameters": {}}
]

User: rotate 30 degrees on Z
[
  {"type": "rotate", "parameters": {"axis": "Z", "angle": 30.0}},
  {"type": "render", "parameters": {}}
]

User: make it gold and rotate 45 degrees
[
  {"type": "set_material", "parameters": {"name": "gold_yellow"}},
  {"type": "rotate", "parameters": {"axis": "Z", "angle": 45.0}},
  {"type": "render", "parameters": {}}
]

User: show from the top
[
  {"type": "set_camera", "parameters": {"name": "ring_top"}},
  {"type": "render", "parameters": {}}
]
"""

_KNOWN_TYPES = {"set_material", "set_camera", "rotate", "render"}


def _extract_text(content: list) -> str:
    return "\n".join(
        block.text for block in content
        if hasattr(block, "text")
    )


def _parse_commands(text: str) -> list[BlenderCommand]:
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if not match:
        return [BlenderCommand.render()]

    try:
        items = json.loads(match.group())
    except json.JSONDecodeError:
        return [BlenderCommand.render()]

    commands = []
    for item in items:
        if not isinstance(item, dict):
            continue
        cmd_type = item.get("type")
        if cmd_type not in _KNOWN_TYPES:
            continue
        params = item.get("parameters")
        if not isinstance(params, dict):
            params = {}
        commands.append(BlenderCommand(type=cmd_type, parameters=params))

    # Guarantee the list always ends with render
    if not commands or commands[-1].type != "render":
        commands.append(BlenderCommand.render())

    return commands


class AnthropicGateway(ILLMGateway):

    def __init__(self, api_key: str, model: str = "claude-3-5-haiku-latest") -> None:
        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model

    def interpret(self, user_message: str, context: dict[str, object]) -> list[BlenderCommand]:
        message = self._client.messages.create(
            model=self._model,
            max_tokens=512,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )
        text = _extract_text(message.content)
        return _parse_commands(text)
