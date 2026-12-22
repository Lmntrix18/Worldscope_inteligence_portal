
from backend.app.models.provider_result import ProviderResult
from backend.app.database.ingestors.base import DatabaseIngestor


class IngestionCoordinator:

    def __init__(self, database_ingestor: DatabaseIngestor):
        self.database_ingestor = database_ingestor

    def process(self, result: ProviderResult):

        errors = []

        # Attempt to persist valid observations.
        if result.observations:
            try:
                self.database_ingestor.ingest_observations(
                    result.observations
                )
            except Exception as error:
                errors.append(error)

        # Attempt rejected records even if observation ingestion failed.
        if result.rejected_records:
            try:
                self.database_ingestor.persist_rejected_records(
                    result.rejected_records
                )
            except Exception as error:
                errors.append(error)

        # Report failures after both operations have been attempted.
        if errors:
            raise ExceptionGroup(
                "One or more ingestion operations failed",
                errors
            )
