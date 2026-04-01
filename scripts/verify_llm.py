"""
Verify the text-to-command pipeline using the real Anthropic gateway.

Usage:
    python scripts/verify_llm.py

Requires:
    - LLM_API_KEY set in .env
    - pip install anthropic
"""

import config.settings as settings_module
from config.settings import load_settings
from logger import setup_logging, get_logger
from adapters.llm.anthropic_gateway import AnthropicGateway

MESSAGES = [
    "make it silver",
    "rotate 30 degrees on Z",
    "make it gold and rotate 45 degrees",
    "show from the top",
]


def main() -> None:
    settings = load_settings()
    settings_module.settings = settings
    setup_logging(settings.app.log_level)
    log = get_logger(__name__)

    gateway = AnthropicGateway(
        api_key=settings.llm.api_key,
        model=settings.llm.main_model,
    )

    for message in MESSAGES:
        log.info("Input : %r", message)
        commands = gateway.interpret(message, context={})
        for cmd in commands:
            log.info("  -> %s", cmd)
        log.info("")


if __name__ == "__main__":
    main()
