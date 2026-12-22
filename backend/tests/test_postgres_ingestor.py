import unittest

from backend.app.database.pool_factory import PoolFactory
from backend.app.database.ingestors.postgres_ingestor import PostgresIngestor
from backend.app.models.rejected_record import RejectedRecord
from backend.app.database.exceptions import DatabaseIngestionError
from unittest.mock import MagicMock, call
from backend.app.models.observation import Observation

class TestPostgresIngestor(unittest.TestCase):

    def setUp(self):
        self.pool = PoolFactory.create_pool(
            min_size=1,
            max_size=5
        )
        self.pool.open(wait=True)

        self.ingestor = PostgresIngestor(self.pool)

    def tearDown(self):
        self.pool.close()

    def test_persist_rejected_records(self):

        record = RejectedRecord(
            raw_record={"country": "IND", "value": "invalid"},
            page_number=1,
            country_code="IND",
            indicator_code="TEST_INDICATOR",
            data_source_id=1,
            error_type="VALIDATION_ERROR",
            error_message="Invalid observation value"
        )

        self.ingestor.persist_rejected_records([record])


    def test_persist_rejected_records_rollback(self):

        records = [
            RejectedRecord(
            raw_record={"country": "IND", "value": "invalid"},
            page_number=1,
            country_code="IND",
            indicator_code="ROLLBACK_TEST_1",
            data_source_id=1,
            error_type="VALIDATION_ERROR",
            error_message="First record"
        ),
            RejectedRecord(
            raw_record={"country": "USA", "value": "invalid"},
            page_number=-2,
            country_code="USA",
            indicator_code="ROLLBACK_TEST_2",
            data_source_id=-999999,
            error_type="VALIDATION_ERROR",
            error_message="Second record"
        )
    ]

    # Expect the database operation to fail.
        with self.assertRaises(DatabaseIngestionError):
            self.ingestor.persist_rejected_records(records)

    # Verify that the entire transaction was rolled back.
        with self.pool.connection() as conn:
            with conn.cursor() as cur:

                cur.execute(
                """
                SELECT COUNT(*)
                FROM rejected_records
                WHERE indicator_code IN (%s, %s)
                """,
                ("ROLLBACK_TEST_1", "ROLLBACK_TEST_2"))

                count = cur.fetchone()[0]

                self.assertEqual(count, 0)

class TestPostgresIngestorHistory(unittest.TestCase):

    def setUp(self):
        self.mock_pool = MagicMock()
        self.ingestor = PostgresIngestor(self.mock_pool)

        self.observation = Observation(
            country_code="ABW",
            indicator_code="EN.ATM.CO2E.PC",
            year=2024,
            value=100.0,
            data_source_id=1
        )

    def test_unchanged_value_does_not_create_history(self):
        connection = self.mock_pool.connection.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value

        # Simulate an existing observation with the same value.
        cursor.fetchone.return_value = (1, 100.0)

        self.ingestor.ingest_observations([self.observation])

        # Only the SELECT should execute.
        self.assertEqual(cursor.execute.call_count, 1)

        cursor.execute.assert_called_once_with(
            PostgresIngestor.SELECT_OBSERVATION,
            ("ABW", "EN.ATM.CO2E.PC", 2024, 1)
        )

    def test_changed_value_creates_history_before_update(self):
        connection = self.mock_pool.connection.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value

        # Existing database value is 100.0.
        cursor.fetchone.return_value = (1, 100.0)

        # Incoming observation has value 200.0.
        self.observation.value = 200.0

        self.ingestor.ingest_observations([self.observation])

        expected_calls = [
            call(
                PostgresIngestor.SELECT_OBSERVATION,
                ("ABW", "EN.ATM.CO2E.PC", 2024, 1)
            ),
            call(
                PostgresIngestor.INSERT_HISTORY,
                (1, 100.0)
            ),
            call(
                PostgresIngestor.UPDATE_OBSERVATION,
                (200.0, 1)
            )
        ]

        self.assertEqual(cursor.execute.call_args_list, expected_calls)

    def test_new_observation_does_not_create_history(self):
        connection = self.mock_pool.connection.return_value.__enter__.return_value
        cursor = connection.cursor.return_value.__enter__.return_value

        # Simulate that no observation exists.
        cursor.fetchone.return_value = None

        self.ingestor.ingest_observations([self.observation])

        expected_calls = [
            call(
                PostgresIngestor.SELECT_OBSERVATION,
                ("ABW", "EN.ATM.CO2E.PC", 2024, 1)
            ),
            call(
                PostgresIngestor.INSERT_OBSERVATIONS,
                ("ABW", "EN.ATM.CO2E.PC", 2024, 100.0, 1)
            )
        ]

        self.assertEqual(cursor.execute.call_args_list, expected_calls)

if __name__ == "__main__":
    unittest.main()