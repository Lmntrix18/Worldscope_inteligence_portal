from abc import ABC, abstractmethod
from backend.app.models.observation import Observation
from backend.app.models.rejected_record import RejectedRecord


class DatabaseIngestor(ABC):

    @abstractmethod
    def ingest_observations(self, observations: list[Observation]):
        pass

    @abstractmethod
    def persist_rejected_records(self, records: list[RejectedRecord]):
        pass