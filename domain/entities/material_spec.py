from dataclasses import dataclass
from domain.enums import MaterialFamily


@dataclass(frozen=True)
class MaterialSpec:
    name:   str             # e.g. "gold_yellow", "silver", "diamond"
    family: MaterialFamily

    def __str__(self) -> str:
        return self.name
