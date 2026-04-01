from enum import Enum


class SessionStatus(Enum):
    IDLE      = "idle"
    RENDERING = "rendering"
    DONE      = "done"
    FAILED    = "failed"


class MaterialFamily(Enum):
    METAL = "METAL"
    GEM   = "GEM"
