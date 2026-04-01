from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import uuid

from domain.enums import SessionStatus
from domain.entities.scene_spec import SceneSpec


@dataclass
class RenderSession:
    user_id:    int
    obj_path:   Path
    scene_spec: SceneSpec
    id:         str           = field(default_factory=lambda: uuid.uuid4().hex)
    status:     SessionStatus = SessionStatus.IDLE
    renders:    list[Path]    = field(default_factory=list)
    created_at: datetime      = field(default_factory=datetime.utcnow)
    updated_at: datetime      = field(default_factory=datetime.utcnow)

    def set_status(self, status: SessionStatus) -> None:
        self.status     = status
        self.updated_at = datetime.utcnow()

    def add_render(self, path: Path) -> None:
        self.renders.append(path)
        self.updated_at = datetime.utcnow()

    @property
    def latest_render(self) -> Path | None:
        return self.renders[-1] if self.renders else None
