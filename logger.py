import logging
import sys


_FORMATTER = logging.Formatter(
    fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

_configured = False


def setup_logging(log_level: str = "INFO") -> None:
    """
    Configure the root logger.  Call once from main.py after load_settings().
    """
    global _configured
    if _configured:
        return

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(_FORMATTER)

    root = logging.getLogger()
    root.setLevel(log_level)
    root.addHandler(handler)

    _configured = True


def get_logger(name: str) -> logging.Logger:
    """Return a named logger.  Call at module level: log = get_logger(__name__)"""
    return logging.getLogger(name)
