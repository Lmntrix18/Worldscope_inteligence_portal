# WorldScope — Low-Level Design (LLD)

## 1. Overview

WorldScope uses a modular backend architecture to retrieve statistical data from external providers, normalize it, validate it, and persist it in PostgreSQL.

The initial implementation integrates the World Bank API.

The backend separates responsibilities into:

- Models
- Providers
- HTTP clients
- Database ingestors
- Services
- Database infrastructure

## 2. High-Level Component Structure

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
                     /          \
                    /            \
             Observations    Rejected Records
                    \            /
                     \          /
                          v
                 IngestionCoordinator
                          |
                          v
                    DatabaseIngestor
                          |
                          v
                    PostgresIngestor
                          |
                          v
                      PostgreSQL
```

## 3. Data Models

### 3.1 Observation

Location: `backend/app/models/observation.py`

Represents one normalized statistical observation.

Fields:

- `country_code`: Country identifier.
- `indicator_code`: Statistical indicator identifier.
- `year`: Observation year.
- `value`: Statistical value; nullable.
- `data_source_id`: Identifier of the source providing the observation.

Implementation:
- Uses Python `dataclass`.
- Validates fields through `__post_init__()`.
- Rejects invalid numeric values and unsupported years.
- Allows `None` for missing statistical values.

### 3.2 ProviderResult

Location: `backend/app/models/provider_result.py`

Represents the result of a provider fetch operation.

Contains:

- `observations`: List of valid `Observation` objects.
- `rejected_records`: List of `RejectedRecord` objects.

Uses `field(default_factory=list)` to ensure each instance receives independent default lists.

### 3.3 RejectedRecord

Location: `backend/app/models/rejected_record.py`

Represents a raw record that could not be normalized.

Fields:

- `raw_record`
- `page_number`
- `country_code`
- `indicator_code`
- `data_source_id`
- `error_type`
- `error_message`

The raw record uses `Any` because malformed input may not follow the expected API response structure.

## 4. Provider Layer

### 4.1 DataProvider

Location: `backend/app/providers/base.py`

An abstract base class defining the provider contract.

Abstract method:

`fetch_observations(country_code, indicator_code, start_year, end_year)`

Returns a `ProviderResult`.

All concrete data providers must implement this method.

### 4.2 WorldBankProvider

Location: `backend/app/providers/world_bank_provider.py`

Inherits from `DataProvider`.

Responsibilities:

- Validate provider input parameters.
- Request records through `WorldBankClient`.
- Retrieve country metadata for all-country requests.
- Convert raw API records into `Observation` objects.
- Identify malformed records.
- Create `RejectedRecord` objects.
- Return a `ProviderResult`.

#### Dependency Injection and Resource Ownership

The constructor accepts an optional client.

If no client is supplied, the provider creates its own `WorldBankClient`.

The `_owns_client` flag tracks resource ownership.

- Internally created client: provider is responsible for closing it.
- Injected client: caller retains ownership and closes it.

This supports mock-client injection during testing and prevents the provider from closing resources it does not own.

## 5. HTTP Client Layer

### 5.1 BaseAPIClient

Location: `backend/app/clients/base_api_client.py`

Provides shared HTTP infrastructure.

Responsibilities:

- Initialize a reusable `requests.Session`.
- Validate request timeout.
- Execute GET requests.
- Apply request timeouts.
- Raise exceptions for unsuccessful HTTP responses.
- Release session resources.

Implements the context manager protocol using `__enter__()` and `__exit__()`.

### 5.2 WorldBankClient

Location: `backend/app/clients/world_bank_client.py`

Inherits from `BaseAPIClient`.

Responsibilities:

- Construct World Bank API endpoints.
- Retrieve observation records.
- Handle API pagination.
- Validate pagination metadata.
- Detect changes in pagination totals between requests.
- Retrieve country metadata.
- Exclude aggregate regions from country reference data.

The client preserves page numbers alongside observation records so the provider can associate rejected records with their original API page.

## 6. Database Layer

### 6.1 DatabaseIngestor

Location: `backend/app/database/ingestors/base.py`

An abstract base class defining the database persistence contract.

It declares two abstract methods:

- `ingest_observations(observations)`
- `persist_rejected_records(records)`

The abstraction separates persistence orchestration from database-specific implementation.

### 6.2 PostgresIngestor

Location: `backend/app/database/ingestors/postgres_ingestor.py`

Concrete implementation of `DatabaseIngestor` using PostgreSQL and psycopg.

Responsibilities:

- Persist valid observations.
- Detect existing observations.
- Preserve previous values in observation history.
- Update changed observations.
- Persist rejected records.
- Manage database transactions.
- Process rejected records in chunks.

#### 6.2.1 Observation Persistence

All observations in a single `ingest_observations()` call are processed inside one transaction.

Processing logic:

1. Look up an existing observation using its natural key.
2. Lock an existing matching row using `SELECT ... FOR UPDATE`.
3. If no observation exists, insert a new observation.
4. If the existing value is unchanged, skip the update.
5. If the value has changed, insert the previous value into history.
6. Update the current observation.

The natural key consists of:

- `country_code`
- `indicator_code`
- `year`
- `data_source_id`

The database also enforces uniqueness on these fields.

#### 6.2.2 Idempotency

The observation table uses a unique constraint on the natural key.

New inserts use:

`ON CONFLICT DO NOTHING`

Existing observations are compared before updating.

Consequently:

- Repeated observations with the same identity and value do not create duplicates.
- Unchanged values do not generate unnecessary history entries.
- Changed values preserve the previous value before updating the current record.

#### 6.2.3 Observation History

When an observation changes:

1. Its previous value is inserted into `observation_history`.
2. The current observation is updated.

Both operations occur inside the observation transaction.

This preserves the previous value if the update succeeds.

#### 6.2.4 Rejected Record Persistence

Rejected records are processed in chunks.

Default chunk size: 500.

Each chunk has its own transaction.

Failure behaviour:

- Previously committed chunks remain committed.
- The failed chunk is rolled back.
- Subsequent chunks are not attempted.
- A `DatabaseIngestionError` is raised.

Raw rejected records are stored using PostgreSQL JSONB through psycopg's `Jsonb` adapter.

### 6.3 Database Exceptions

Location: `backend/app/database/exceptions.py`

`DatabaseIngestionError` provides an application-level exception for database persistence failures.

Underlying exceptions are preserved through exception chaining using `raise ... from error`.

## 7. Database Infrastructure

### 7.1 PoolFactory

Location: `backend/app/database/pool_factory.py`

Responsible for creating a PostgreSQL connection pool.

Responsibilities:

- Load environment configuration.
- Read `DATABASE_URL`.
- Raise an error if the database URL is missing.
- Create a connection pool.

The pool is created with `open=False`, allowing the caller to control when it is opened and closed.

### 7.2 Connection Utility

Location: `backend/app/database/connection.py`

Provides `get_connection()` for creating an individual PostgreSQL connection.

This utility is used for standalone database operations rather than pooled ingestion operations.

### 7.3 Resource Lifecycle

The application explicitly manages database pool and HTTP session cleanup.

The caller closes resources after use, including when exceptions occur.

## 8. Service Layer

### 8.1 IngestionCoordinator

Location: `backend/app/services/ingestion_coordinator.py`

Responsible for coordinating persistence operations.

Accepts:

- `ProviderResult`
- `DatabaseIngestor` dependency

Processing logic:

1. If observations exist, attempt observation persistence.
2. If rejected records exist, attempt rejected-record persistence.
3. Collect exceptions from failed operations.
4. Raise an `ExceptionGroup` after both operations have been attempted if failures occurred.

#### Failure Handling

Observation persistence and rejected-record persistence are independent operations.

There is no single transaction covering both operations.

| Observations | Rejected Records | Result |
|---|---|---|
| Success | Success | Both persisted |
| Failure | Success | Rejected records persisted |
| Success | Failure | Observations persisted |
| Failure | Failure | Both errors reported |

This is an intentional partial-success strategy.

## 9. Object-Oriented Relationships

- `WorldBankProvider` is-a `DataProvider` through inheritance.
- `WorldBankClient` is-a `BaseAPIClient` through inheritance.
- `PostgresIngestor` is-a `DatabaseIngestor` through inheritance.
- `WorldBankProvider` has-a client reference.
- `PostgresIngestor` has-a connection pool reference.
- `IngestionCoordinator` has-a database ingestor reference.
- `ProviderResult` contains collections of observations and rejected records.

## 10. Design Principles Applied

### Single Responsibility Principle (SRP)

Responsibilities are separated:

- HTTP communication: `BaseAPIClient` and `WorldBankClient`.
- Domain mapping and validation: `WorldBankProvider`.
- Data representation: model classes.
- Persistence: `PostgresIngestor`.
- Orchestration: `IngestionCoordinator`.

### Open/Closed Principle (OCP)

New providers can implement `DataProvider` without modifying the existing provider contract.

Alternative database implementations can implement `DatabaseIngestor` without changing coordinator logic.

### Dependency Inversion Principle (DIP)

`IngestionCoordinator` depends on the abstract `DatabaseIngestor` contract rather than directly depending on `PostgresIngestor`.

### Dependency Injection

The provider accepts an optional HTTP client, and the coordinator accepts a database ingestor.

This allows dependencies to be replaced during testing.

### Polymorphism

Different provider and ingestor implementations can be used through their respective abstract contracts.

### Resource Management

HTTP sessions and database connections are explicitly closed after use.

## 11. End-to-End Execution Flow

The integration test in `backend/tests/test_world_bank_ingestion.py` demonstrates the complete ingestion workflow.

1. Create a `WorldBankClient`.
2. Inject the client into `WorldBankProvider`.
3. Fetch and normalize observations.
4. Create a connection pool using `PoolFactory`.
5. Open the connection pool.
6. Create `PostgresIngestor` using the pool.
7. Create `IngestionCoordinator` using the ingestor.
8. Pass the `ProviderResult` to the coordinator.
9. Persist valid observations and rejected records independently.
10. Close the connection pool and HTTP client in the `finally` block.

## 12. Testing Strategy

The backend uses Python's built-in `unittest` framework.

Test coverage includes:

- Provider behaviour.
- Mock provider and client behaviour.
- HTTP failure handling.
- Client resource ownership.
- Coordinator success and failure scenarios.
- PostgreSQL observation persistence.
- Rejected-record persistence.
- World Bank all-country ingestion.
- End-to-end ingestion.

Run the complete test suite:

`python -m unittest discover -s backend/tests -v`

The end-to-end ingestion test uses the actual World Bank API and PostgreSQL database. Other tests use mocks where appropriate to isolate component behaviour.

## 13. Current Scope and Limitations

The current implementation includes:

- World Bank API integration.
- Observation normalization and validation.
- Country reference-data retrieval and seeding.
- PostgreSQL persistence.
- Idempotent observation ingestion.
- Observation history.
- Rejected-record persistence.
- Transaction and failure handling.

The current implementation does not yet include:

- REST API endpoints.
- Frontend dashboards.
- Automated scheduled ingestion.
- Multiple production data providers.
- Distributed ingestion workers.
- Caching infrastructure.

These are outside the current ingestion implementation scope.