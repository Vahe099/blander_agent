import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


# ── exception ─────────────────────────────────────────────────────────────────

class ConfigurationError(Exception):
    """Raised when required configuration is missing or invalid."""
    pass


# ── env reader helpers ────────────────────────────────────────────────────────

def _get_str(key: str, default: str | None = None, required: bool = False) -> str:
    value = os.environ.get(key, default)
    if required and not value:
        raise ConfigurationError(
            f"Required environment variable '{key}' is missing or empty.\n"
            f"  Check your .env file."
        )
    return value or ""


def _get_bool(key: str, default: bool = False) -> bool:
    raw = os.environ.get(key, str(default)).strip().lower()
    return raw in ("true", "1", "yes")


def _get_int(key: str, default: int = 0) -> int:
    raw = os.environ.get(key, str(default)).strip()
    try:
        return int(raw)
    except ValueError:
        raise ConfigurationError(
            f"Environment variable '{key}' must be an integer. Got: '{raw}'"
        )


def _get_path(key: str, default: str | None = None, required: bool = False) -> Path | None:
    raw = _get_str(key, default=default, required=required)
    if not raw:
        return None
    return Path(raw)


def _get_list(key: str, default: str = "") -> list[str]:
    raw = os.environ.get(key, default).strip()
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def _get_int_list(key: str, default: str = "") -> list[int]:
    items = _get_list(key, default=default)
    try:
        return [int(i) for i in items]
    except ValueError:
        raise ConfigurationError(
            f"Environment variable '{key}' must be a comma-separated list of integers."
        )


# ── config groups ─────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class AppConfig:
    name:        str
    env:         str   # "development" | "production"
    debug:       bool
    log_level:   str   # "DEBUG" | "INFO" | "WARNING" | "ERROR"
    working_dir: Path
    temp_dir:    Path


@dataclass(frozen=True)
class TelegramConfig:
    bot_token:        str
    allowed_user_ids: list[int]   # empty = allow all (dev only)
    mode:             str         # "polling" | "webhook"
    webhook_url:      str
    max_file_size_mb: int


@dataclass(frozen=True)
class LLMConfig:
    provider:            str   # "openai" | "anthropic"
    api_key:             str
    main_model:          str
    helper_model:        str
    max_tokens:          int
    timeout_seconds:     int
    max_retries:         int
    retry_delay_seconds: float


@dataclass(frozen=True)
class BlenderConfig:
    executable:             Path
    workspace_dir:          Path
    render_output_dir:      Path
    preview_output_dir:     Path
    final_output_dir:       Path
    script_timeout_seconds: int
    factory_startup:        bool


@dataclass(frozen=True)
class RenderConfig:
    engine:          str   # "CYCLES" | "EEVEE"
    device:          str   # "GPU" | "CPU"
    gpu_type:        str   # "OPTIX" | "CUDA" | "NONE"
    preview_samples: int
    final_samples:   int
    resolution_x:    int
    resolution_y:    int
    output_format:   str   # "PNG" | "JPEG" | "EXR"
    denoiser:        str   # "OPENIMAGEDENOISE" | "OPTIX" | "NONE"


@dataclass(frozen=True)
class SceneConfig:
    default_studio:   str
    default_material: str
    default_camera:   str
    default_lighting: str


@dataclass(frozen=True)
class FileProcessingConfig:
    allowed_types:         list[str]
    max_upload_size_mb:    int
    auto_center:           bool
    auto_normalize_scale:  bool
    auto_correct_rotation: bool
    obj_forward_axis:      str
    obj_up_axis:           str


@dataclass(frozen=True)
class StorageConfig:
    mode:                    str   # "local" | "s3"
    session_dir:             Path
    session_retention_days:  int
    render_retention_days:   int
    max_renders_per_session: int


@dataclass(frozen=True)
class SecurityConfig:
    allowed_user_ids:      list[int]
    admin_user_ids:        list[int]
    validate_file_headers: bool
    max_sessions_per_user: int


@dataclass(frozen=True)
class ExtensionsConfig:
    enable_necklaces:        bool
    enable_earrings:         bool
    enable_bracelets:        bool
    enable_pendants:         bool
    enable_whatsapp:         bool
    enable_web_interface:    bool
    enable_remote_rendering: bool
    enable_s3_storage:       bool


# ── root settings object ──────────────────────────────────────────────────────

@dataclass(frozen=True)
class Settings:
    app:             AppConfig
    telegram:        TelegramConfig
    llm:             LLMConfig
    blender:         BlenderConfig
    render:          RenderConfig
    scene:           SceneConfig
    file_processing: FileProcessingConfig
    storage:         StorageConfig
    security:        SecurityConfig
    extensions:      ExtensionsConfig


# ── validation ────────────────────────────────────────────────────────────────

def _validate_app(cfg: AppConfig) -> None:
    valid_envs = ("development", "production")
    if cfg.env not in valid_envs:
        raise ConfigurationError(
            f"APP_ENV must be one of {valid_envs}. Got: '{cfg.env}'"
        )
    valid_levels = ("DEBUG", "INFO", "WARNING", "ERROR")
    if cfg.log_level not in valid_levels:
        raise ConfigurationError(
            f"APP_LOG_LEVEL must be one of {valid_levels}. Got: '{cfg.log_level}'"
        )
    if not cfg.working_dir.exists():
        raise ConfigurationError(
            f"APP_WORKING_DIR does not exist: {cfg.working_dir}\n"
            f"  Check your .env file."
        )


def _validate_telegram(cfg: TelegramConfig, is_dev: bool) -> None:
    if not cfg.bot_token and not is_dev:
        raise ConfigurationError("TELEGRAM_BOT_TOKEN is required.")
    valid_modes = ("polling", "webhook")
    if cfg.mode not in valid_modes:
        raise ConfigurationError(
            f"TELEGRAM_MODE must be one of {valid_modes}. Got: '{cfg.mode}'"
        )
    if cfg.mode == "webhook" and not cfg.webhook_url:
        raise ConfigurationError(
            "TELEGRAM_WEBHOOK_URL is required when TELEGRAM_MODE=webhook."
        )


def _validate_llm(cfg: LLMConfig, is_dev: bool) -> None:
    if not cfg.api_key and not is_dev:
        raise ConfigurationError("LLM_API_KEY is required.")
    valid_providers = ("openai", "anthropic")
    if cfg.provider not in valid_providers:
        raise ConfigurationError(
            f"LLM_PROVIDER must be one of {valid_providers}. Got: '{cfg.provider}'"
        )


def _validate_blender(cfg: BlenderConfig, is_dev: bool) -> None:
    if not cfg.executable:
        raise ConfigurationError("BLENDER_EXECUTABLE is required.")
    if not cfg.executable.exists() and not is_dev:
        raise ConfigurationError(
            f"BLENDER_EXECUTABLE not found: {cfg.executable}\n"
            f"  Check your .env file."
        )


def _validate_render(cfg: RenderConfig) -> None:
    valid_engines = ("CYCLES", "EEVEE")
    if cfg.engine not in valid_engines:
        raise ConfigurationError(
            f"RENDER_ENGINE must be one of {valid_engines}. Got: '{cfg.engine}'"
        )
    valid_devices = ("GPU", "CPU")
    if cfg.device not in valid_devices:
        raise ConfigurationError(
            f"RENDER_DEVICE must be one of {valid_devices}. Got: '{cfg.device}'"
        )
    if not (16 <= cfg.preview_samples <= 4096):
        raise ConfigurationError(
            f"RENDER_PREVIEW_SAMPLES must be between 16 and 4096. Got: {cfg.preview_samples}"
        )
    if not (16 <= cfg.final_samples <= 4096):
        raise ConfigurationError(
            f"RENDER_FINAL_SAMPLES must be between 16 and 4096. Got: {cfg.final_samples}"
        )


# ── loader ────────────────────────────────────────────────────────────────────

def load_settings() -> Settings:
    """
    Load and validate configuration from the .env file.

    Call this once at the very start of main.py, before anything else.
    Raises ConfigurationError immediately if required values are missing or invalid.
    In development mode, credential and path checks are relaxed.
    """
    load_dotenv()

    working_dir = _get_path("APP_WORKING_DIR", required=True)

    app = AppConfig(
        name=_get_str("APP_NAME", default="BlenderJewelryAgent"),
        env=_get_str("APP_ENV", default="development"),
        debug=_get_bool("APP_DEBUG", default=False),
        log_level=_get_str("APP_LOG_LEVEL", default="INFO").upper(),
        working_dir=working_dir,
        temp_dir=_get_path("APP_TEMP_DIR") or working_dir / "temp",
    )

    telegram = TelegramConfig(
        bot_token=_get_str("TELEGRAM_BOT_TOKEN"),
        allowed_user_ids=_get_int_list("TELEGRAM_ALLOWED_USER_IDS"),
        mode=_get_str("TELEGRAM_MODE", default="polling"),
        webhook_url=_get_str("TELEGRAM_WEBHOOK_URL"),
        max_file_size_mb=_get_int("TELEGRAM_MAX_FILE_SIZE_MB", default=50),
    )

    llm = LLMConfig(
        provider=_get_str("LLM_PROVIDER", default="openai"),
        api_key=_get_str("LLM_API_KEY") or _get_str("ANTHROPIC_API_KEY"),
        main_model=_get_str("LLM_MAIN_MODEL", default="gpt-4o"),
        helper_model=_get_str("LLM_HELPER_MODEL", default="gpt-4o-mini"),
        max_tokens=_get_int("LLM_MAX_TOKENS", default=2048),
        timeout_seconds=_get_int("LLM_TIMEOUT_SECONDS", default=30),
        max_retries=_get_int("LLM_MAX_RETRIES", default=3),
        retry_delay_seconds=float(_get_str("LLM_RETRY_DELAY_SECONDS", default="2")),
    )

    blender = BlenderConfig(
        executable=_get_path("BLENDER_EXECUTABLE") or Path("blender"),
        workspace_dir=_get_path("BLENDER_WORKSPACE_DIR") or working_dir / "sessions",
        render_output_dir=_get_path("BLENDER_RENDER_OUTPUT_DIR") or working_dir / "renders",
        preview_output_dir=_get_path("BLENDER_PREVIEW_OUTPUT_DIR") or working_dir / "renders/previews",
        final_output_dir=_get_path("BLENDER_FINAL_OUTPUT_DIR") or working_dir / "renders/final",
        script_timeout_seconds=_get_int("BLENDER_SCRIPT_TIMEOUT_SECONDS", default=180),
        factory_startup=_get_bool("BLENDER_FACTORY_STARTUP", default=True),
    )

    render = RenderConfig(
        engine=_get_str("RENDER_ENGINE", default="CYCLES").upper(),
        device=_get_str("RENDER_DEVICE", default="GPU").upper(),
        gpu_type=_get_str("RENDER_GPU_TYPE", default="OPTIX").upper(),
        preview_samples=_get_int("RENDER_PREVIEW_SAMPLES", default=128),
        final_samples=_get_int("RENDER_FINAL_SAMPLES", default=512),
        resolution_x=_get_int("RENDER_RESOLUTION_X", default=1080),
        resolution_y=_get_int("RENDER_RESOLUTION_Y", default=1080),
        output_format=_get_str("RENDER_OUTPUT_FORMAT", default="PNG").upper(),
        denoiser=_get_str("RENDER_DENOISER", default="OPENIMAGEDENOISE").upper(),
    )

    scene = SceneConfig(
        default_studio=_get_str("SCENE_DEFAULT_STUDIO", default="ring_studio_v1"),
        default_material=_get_str("SCENE_DEFAULT_MATERIAL", default="gold_yellow"),
        default_camera=_get_str("SCENE_DEFAULT_CAMERA", default="ring_front"),
        default_lighting=_get_str("SCENE_DEFAULT_LIGHTING", default="three_point_soft"),
    )

    file_processing = FileProcessingConfig(
        allowed_types=_get_list("FILE_ALLOWED_TYPES", default=".obj"),
        max_upload_size_mb=_get_int("FILE_MAX_UPLOAD_SIZE_MB", default=50),
        auto_center=_get_bool("FILE_AUTO_CENTER", default=True),
        auto_normalize_scale=_get_bool("FILE_AUTO_NORMALIZE_SCALE", default=True),
        auto_correct_rotation=_get_bool("FILE_AUTO_CORRECT_ROTATION", default=True),
        obj_forward_axis=_get_str("FILE_OBJ_FORWARD_AXIS", default="NEGATIVE_Z").upper(),
        obj_up_axis=_get_str("FILE_OBJ_UP_AXIS", default="Y").upper(),
    )

    storage = StorageConfig(
        mode=_get_str("STORAGE_MODE", default="local"),
        session_dir=_get_path("STORAGE_SESSION_DIR") or working_dir / "sessions",
        session_retention_days=_get_int("STORAGE_SESSION_RETENTION_DAYS", default=7),
        render_retention_days=_get_int("STORAGE_RENDER_RETENTION_DAYS", default=30),
        max_renders_per_session=_get_int("STORAGE_MAX_RENDERS_PER_SESSION", default=20),
    )

    security = SecurityConfig(
        allowed_user_ids=_get_int_list("SECURITY_ALLOWED_USER_IDS"),
        admin_user_ids=_get_int_list("SECURITY_ADMIN_USER_IDS"),
        validate_file_headers=_get_bool("SECURITY_VALIDATE_FILE_HEADERS", default=True),
        max_sessions_per_user=_get_int("SECURITY_MAX_SESSIONS_PER_USER", default=1),
    )

    extensions = ExtensionsConfig(
        enable_necklaces=_get_bool("EXT_ENABLE_NECKLACES", default=False),
        enable_earrings=_get_bool("EXT_ENABLE_EARRINGS", default=False),
        enable_bracelets=_get_bool("EXT_ENABLE_BRACELETS", default=False),
        enable_pendants=_get_bool("EXT_ENABLE_PENDANTS", default=False),
        enable_whatsapp=_get_bool("EXT_ENABLE_WHATSAPP", default=False),
        enable_web_interface=_get_bool("EXT_ENABLE_WEB_INTERFACE", default=False),
        enable_remote_rendering=_get_bool("EXT_ENABLE_REMOTE_RENDERING", default=False),
        enable_s3_storage=_get_bool("EXT_ENABLE_S3_STORAGE", default=False),
    )

    is_dev = app.env == "development"

    _validate_app(app)
    _validate_telegram(telegram, is_dev)
    _validate_llm(llm, is_dev)
    _validate_blender(blender, is_dev)
    _validate_render(render)

    return Settings(
        app=app,
        telegram=telegram,
        llm=llm,
        blender=blender,
        render=render,
        scene=scene,
        file_processing=file_processing,
        storage=storage,
        security=security,
        extensions=extensions,
    )


# ── module-level singleton ────────────────────────────────────────────────────

# Populated in main.py:  settings = load_settings()
# Every other module imports from here:  from config.settings import settings
settings: Settings | None = None
