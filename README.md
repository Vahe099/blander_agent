# AI Blender Jewelry Agent

A Telegram bot that controls Blender in plain language. You write what you want to change,
for example *"make it rose gold and show it from the top"*, and the bot answers with a new
render.

> **Status: MVP.** The whole loop (Telegram → LLM → Blender → render → Telegram) works, but
> renders a placeholder object. Uploading your own `.obj` model is on the roadmap below.

## How it works

```
Telegram message
      │
      ▼
Claude (Anthropic API) ── turns the text into a JSON list of commands
      │                   [{"type": "set_material", "parameters": {"name": "gold_rose"}},
      │                    {"type": "set_camera",   "parameters": {"name": "ring_top"}},
      │                    {"type": "render",       "parameters": {}}]
      ▼
command.json ──► blender --background --python scene_runner.py -- command.json
      │                   (studio scene: 3 area lights, camera, render)
      ▼
result.json + render.png ──► sent back to the chat as a photo
```

Supported commands:

| Command | Parameters |
|---|---|
| `set_material` | `gold_yellow`, `gold_rose`, `silver`, `platinum`, `diamond` |
| `set_camera` | `ring_front`, `ring_top`, `ring_side` |
| `rotate` | axis `X`/`Y`/`Z`, angle in degrees |
| `render` | always added as the last command |

The model reply is validated before Blender sees it: unknown command types are dropped, and
if the JSON can't be parsed the bot falls back to a plain render.

## Architecture

Clean Architecture / ports and adapters:

```
domain/           entities (RenderSession, SceneSpec, MaterialSpec), enums,
                  value objects (BlenderCommand), ports (ILLMGateway, IRenderer, ...)
application/      apply_changes use case, SessionManager (session state machine)
adapters/         Anthropic gateway, Telegram (aiogram) controller
infrastructure/   Blender subprocess runner, command writer,
                  scripts that run inside Blender's own Python (bpy)
config/           typed settings loaded from .env
```

Blender runs as a separate process with its own Python, so the bot and Blender only talk
through `command.json` / `result.json`.

## Setup

Requirements: Python 3.10+, Blender 4.x, a Telegram bot token and an Anthropic API key.

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows; use source .venv/bin/activate on Linux/macOS
pip install -r requirements.txt
cp .env.example .env
```

In `.env` set at least `TELEGRAM_BOT_TOKEN`, `LLM_API_KEY`, `BLENDER_EXECUTABLE` and
`APP_WORKING_DIR`. Every option is documented in `.env.example`.

```bash
python main.py
```

Helper scripts:

- `scripts/verify_llm.py` checks the API key and the command parsing.
- `scripts/test_render.py` runs one Blender render without Telegram.
- `scripts/test_apply_changes.py` runs the full use case from the command line.

## Roadmap

- Upload your own `.obj` / `.fbx` model through Telegram (validation, centering, scale
  normalization)
- Real material presets (PBR gold, platinum, diamond) and HDRI studio lighting
- Persist sessions to disk, preview vs. final render quality, approve step
- Necklaces, earrings and bracelets, plus a web interface

## Development

This project was built with AI-assisted development using
[Claude Code](https://claude.com/claude-code).
