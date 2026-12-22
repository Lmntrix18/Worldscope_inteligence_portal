# WorldScope — Data Ingestion

## 1. Purpose

This document describes the implementation of the WorldScope data ingestion pipeline.

The pipeline retrieves observations from external data providers, validates and normalizes them, and persists valid observations and rejected records in PostgreSQL.

The current implementation uses the World Bank API as its initial data provider.

## 2. Architecture

The ingestion pipeline follows this flow:

```text
World Bank API
      |
      v
WorldBankClient
      |
      v
WorldBankProvider
      |
      v
ProviderResult
   /       \
  /         \
Observations  Rejected Records
  |                |
  v                v
IngestionCoordinator
  |                |
  v                v
PostgresIngestor
  |                |
  v                v
PostgreSQL Database
```

## 3. Component Responsibilities

### 3.1 WorldBankClient

Location: `backend/app/clients/world_bank_client.py`

Responsibilities:
- Communicate with the World Bank API.
- Handle HTTP requests.
- Retrieve paginated observation records.
- Retrieve country metadata.
- Validate API pagination responses.

It is responsible for communication with the external API, not domain-level observation validation.

### 3.2 WorldBankProvider

Location: `backend/app/providers/world_bank_provider.py`

Responsibilities:
- Convert raw World Bank records into WorldScope observations.
- Validate and normalize incoming values.
- Filter non-country aggregate records.
- Identify malformed records.
- Create rejected-record objects.

It returns a `ProviderResult` containing:
- Valid observations.
- Rejected records.

### 3.3 ProviderResult

Location: `backend/app/models/provider_result.py`

A data-transfer object containing the results produced by a provider.

It separates successfully normalized observations from records that could not be processed.

### 3.4 IngestionCoordinator

Location: `backend/app/services/ingestion_coordinator.py`

Responsibilities:
- Coordinate database persistence.
- Send valid observations to the database ingestor.
- Send rejected records to the database ingestor.
- Attempt both operations independently.
- Collect failures and report them using `ExceptionGroup`.

The coordinator does not contain provider-specific logic or PostgreSQL queries.

### 3.5 DatabaseIngestor

Location: `backend/app/database/ingestors/base.py`

Defines the database persistence contract:

- `ingest_observations()`
- `persist_rejected_records()`

This abstraction separates orchestration from database-specific implementation.

### 3.6 PostgresIngestor

Location: `backend/app/database/ingestors/postgres_ingestor.py`

Implements the database persistence contract using PostgreSQL.

Responsibilities:
- Insert new observations.
- Detect existing observations.
- Update observations when values change.
- Preserve previous values in observation history.
- Persist rejected records in chunks.
- Handle database transactions and persistence failures.

## 4. Observation Persistence and Idempotency

An observation is uniquely identified by:

`(country_code, indicator_code, year, data_source_id)`

The database enforces this through a unique constraint.

The ingestion process follows these rules:

| Scenario | Behaviour |
|---|---|
| New observation | Insert |
| Existing observation with same value | No operation |
| Existing observation with changed value | Save previous value in history, then update |
| Duplicate observation | Do not create another row |

The database uniqueness constraint provides an additional safeguard against duplicate records.

## 5. Transaction and Failure Handling

### Observation persistence

- All observations in one ingestion call are processed within a single database transaction.
- If persistence fails, the transaction rolls back.

### Rejected-record persistence

- Rejected records are processed in configurable chunks.
- Each chunk has its own transaction.
- If a chunk fails, that chunk is rolled back and an error is raised.
- Processing stops when a chunk fails; subsequent chunks are not attempted.
- Previously committed chunks remain committed.

### Coordinator behaviour

Observation persistence and rejected-record persistence are independent operations.

If one operation fails, the coordinator still attempts the other operation.

After both operations have been attempted, failures are reported using `ExceptionGroup`.

This intentionally permits partial success.

For example, valid observations may be committed even if rejected-record persistence fails.

```markdown
The coordinator does not provide a single transaction across both persistence operations.

Therefore:
- Observation persistence can succeed while rejected-record persistence fails.
- Rejected-record persistence can succeed while observation persistence fails.
- The coordinator reports failures after attempting both operations.

## 6. Country Reference Data

Location: `backend/scripts/seed_countries.py`

Country metadata is retrieved from the World Bank API and populated into the `countries` table.

The script:
- Retrieves country metadata.
- Excludes aggregate regions.
- Inserts new countries.
- Updates existing country names when necessary.

The script is safe to rerun because it uses an upsert operation.

Currently, country-to-continent classification uses the temporary `Unclassified` continent.

## 7. Running the Pipeline

### Seed country reference data

From the project root:

```bash
python -m backend.scripts.seed_countries
```

### Run the integration test suite

```bash
python -m unittest discover -s backend/tests -v
```

### Run the end-to-end World Bank ingestion test

```bash
python -m unittest backend.tests.test_world_bank_ingestion -v
```

The end-to-end test retrieves actual World Bank data and persists it to the configured PostgreSQL database.

## Verify database connectivity

From the project root:

```bash
python -m backend.scripts.check_db_connection

## 8. Current Implementation Scope

Implemented:
- World Bank API integration.
- API pagination.
- Country metadata retrieval.
- Observation validation and normalization.
- Rejected-record handling.
- PostgreSQL persistence.
- Idempotent observation ingestion.
- Observation history.
- Transaction rollback.
- Coordinator-level failure reporting.
- Automated tests.

Not yet implemented:
- Scheduled ingestion jobs.
- Ingestion checkpoints.
- Ingestion-run status tracking.
- Automatic retry or recovery queues.
- Additional external data providers.

These are potential future improvements and should not be considered current capabilities.

## 9. Design Principles

The ingestion architecture follows these principles:

- Single Responsibility Principle: each component has a focused responsibility.
- Open/Closed Principle: additional providers can implement the provider contract without rewriting the coordinator.
- Dependency Inversion: the coordinator depends on the database ingestor abstraction.
- Separation of Concerns: API communication, data normalization, orchestration, and persistence are separate.
- Idempotency: repeating ingestion should not create duplicate observations.
- Data Integrity: previous values are preserved when observations change.