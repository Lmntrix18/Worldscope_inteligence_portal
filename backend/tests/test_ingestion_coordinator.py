import unittest

from backend.app.services.ingestion_coordinator import IngestionCoordinator
from backend.app.models.provider_result import ProviderResult


class FakeDatabaseIngestor:

    def __init__(self, observation_error=None, rejected_error=None):
        self.observation_error = observation_error
        self.rejected_error = rejected_error

        self.observations_called = False
        self.rejected_records_called = False

    def ingest_observations(self, observations):
        self.observations_called = True

        if self.observation_error:
            raise self.observation_error

    def persist_rejected_records(self, records):
        self.rejected_records_called = True

        if self.rejected_error:
            raise self.rejected_error


class TestIngestionCoordinator(unittest.TestCase):

    def setUp(self):
        self.result = ProviderResult(
            observations=[object()],
            rejected_records=[object()]
        )

    def test_both_operations_succeed(self):

        ingestor = FakeDatabaseIngestor()
        coordinator = IngestionCoordinator(ingestor)

        coordinator.process(self.result)

        self.assertTrue(ingestor.observations_called)
        self.assertTrue(ingestor.rejected_records_called)

    def test_observation_failure(self):

        ingestor = FakeDatabaseIngestor(
            observation_error=RuntimeError("Observation failed")
        )

        coordinator = IngestionCoordinator(ingestor)

        with self.assertRaises(ExceptionGroup):
            coordinator.process(self.result)

        self.assertTrue(ingestor.observations_called)
        self.assertTrue(ingestor.rejected_records_called)

    def test_rejected_record_failure(self):

        ingestor = FakeDatabaseIngestor(
            rejected_error=RuntimeError("Rejected record failed")
        )

        coordinator = IngestionCoordinator(ingestor)

        with self.assertRaises(ExceptionGroup):
            coordinator.process(self.result)

        self.assertTrue(ingestor.observations_called)
        self.assertTrue(ingestor.rejected_records_called)

    def test_both_operations_fail(self):

        ingestor = FakeDatabaseIngestor(
            observation_error=RuntimeError("Observation failed"),
            rejected_error=RuntimeError("Rejected record failed")
        )

        coordinator = IngestionCoordinator(ingestor)

        with self.assertRaises(ExceptionGroup) as context:
            coordinator.process(self.result)

        self.assertEqual(len(context.exception.exceptions), 2)


if __name__ == "__main__":
    unittest.main()