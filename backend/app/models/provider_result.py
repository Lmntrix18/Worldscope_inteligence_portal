from dataclasses import dataclass, field

from backend.app.models.observation import Observation
from backend.app.models.rejected_record import RejectedRecord


@dataclass
class ProviderResult:
    observations: list[Observation] = field(default_factory=list)
    rejected_records: list[RejectedRecord] = field(default_factory=list)