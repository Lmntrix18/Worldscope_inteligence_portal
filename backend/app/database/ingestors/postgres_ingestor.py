import logging

from psycopg.types.json import Jsonb

from backend.app.database.ingestors.base import DatabaseIngestor
from backend.app.database.exceptions import DatabaseIngestionError
from backend.app.models.observation import Observation
from backend.app.models.rejected_record import RejectedRecord


logger = logging.getLogger(__name__)


class PostgresIngestor(DatabaseIngestor):

    INSERT_OBSERVATIONS = """
        INSERT INTO observations
        (country_code, indicator_code, year, value, data_source_id)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT
        (country_code, indicator_code, year, data_source_id)
        DO NOTHING
    """

    INSERT_HISTORY = """
        INSERT INTO observation_history
        (observation_id, previous_value)
        VALUES (%s, %s)
    """

    SELECT_OBSERVATION = """
        SELECT observation_id, value
        FROM observations
        WHERE country_code = %s
        AND indicator_code = %s
        AND year = %s
        AND data_source_id = %s
        FOR UPDATE
    """

    UPDATE_OBSERVATION = """
        UPDATE observations
        SET value = %s
        WHERE observation_id = %s
    """

    INSERT_REJECTED_RECORD = """
        INSERT INTO rejected_records
        (raw_record, page_number, country_code, indicator_code,
         data_source_id, error_type, error_message)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    def __init__(self, pool, chunk_size=500):

        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero")

        self.pool = pool
        self.chunk_size = chunk_size

    def _chunks(self, records):

        for i in range(0, len(records), self.chunk_size):
            yield records[i:i + self.chunk_size]

    # --------------------------------------------------
    # OBSERVATION PERSISTENCE
    # --------------------------------------------------

    def ingest_observations(self, observations: list[Observation]):

        try:
            with self.pool.connection() as conn:
                with conn.transaction():
                    with conn.cursor() as cur:

                        for obs in observations:
                            self._persist_observation(cur, obs)

        except Exception as error:
            raise DatabaseIngestionError(
                "Failed to persist observations"
            ) from error

    def _persist_observation(self, cur, obs: Observation):

        cur.execute(
            self.SELECT_OBSERVATION,
            (
                obs.country_code,
                obs.indicator_code,
                obs.year,
                obs.data_source_id
            )
        )

        existing = cur.fetchone()

        # No existing observation: insert a new one.
        if existing is None:

            cur.execute(
                self.INSERT_OBSERVATIONS,
                (
                    obs.country_code,
                    obs.indicator_code,
                    obs.year,
                    obs.value,
                    obs.data_source_id
                )
            )

            return

        observation_id, old_value = existing

        # Same value: no update required.
        if old_value == obs.value:
            return

        # Changed value: preserve old value before updating.
        self._update_with_history(
            cur,
            observation_id,
            old_value,
            obs.value
        )

    def _update_with_history(
        self,
        cur,
        observation_id,
        old_value,
        new_value
    ):

        cur.execute(
            self.INSERT_HISTORY,
            (observation_id, old_value)
        )

        cur.execute(
            self.UPDATE_OBSERVATION,
            (new_value, observation_id)
        )

    # --------------------------------------------------
    # REJECTED RECORD PERSISTENCE
    # --------------------------------------------------

    def persist_rejected_records(
        self,
        records: list[RejectedRecord]
    ):

        for chunk_number, chunk in enumerate(
            self._chunks(records),
            start=1
        ):

            try:
                with self.pool.connection() as conn:
                    with conn.transaction():
                        with conn.cursor() as cur:

                            for record in chunk:

                                cur.execute(
                                    self.INSERT_REJECTED_RECORD,
                                    (
                                        Jsonb(record.raw_record),
                                        record.page_number,
                                        record.country_code,
                                        record.indicator_code,
                                        record.data_source_id,
                                        record.error_type,
                                        record.error_message
                                    )
                                )

            except Exception as error:

                logger.exception(
                    "Failed to persist rejected-record chunk %s",
                    chunk_number
                )

                raise DatabaseIngestionError(
                    f"Failed to persist rejected-record chunk {chunk_number}"
                ) from error