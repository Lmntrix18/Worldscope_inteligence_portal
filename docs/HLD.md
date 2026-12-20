
# WorldScope — High-Level Design

## 1. Overview

WorldScope is a global data intelligence platform
covering economy, population, health, environment,
and energy.

The system collects data from external providers,
processes and stores historical observations,
and exposes them through REST APIs.

## 2. Architecture Style

The initial architecture uses a modular monolith
for the backend, with an independently executed
batch ingestion pipeline.

The system is cloud-first and uses managed
hosting services.

## 3. Major Components

### 3.1 Frontend
Technology: Next.js + TypeScript

Responsibilities:
- Global overview dashboard.
- Country profiles.
- Indicator exploration.
- Historical charts.
- Country comparisons and rankings.

### 3.2 Backend
Technology: Python + FastAPI

Responsibilities:
- REST API endpoints.
- Request validation.
- Business logic.
- Database access.
- Data aggregation.

### 3.3 Database
Technology: PostgreSQL

Responsibilities:
- Country metadata.
- Indicator metadata.
- Data source metadata.
- Historical observations.
- Ingestion records.
- Revision history.

### 3.4 Ingestion Pipeline
Technology: Python

Responsibilities:
- Extract data from external providers.
- Transform and normalize data.
- Validate observations.
- Load observations into PostgreSQL.
- Record ingestion metadata.

### 3.5 Orchestration
Technology: GitHub Actions

Responsibilities:
- Schedule ingestion jobs.
- Run automated tests.
- Execute deployment workflows.

## 4. External Data Providers

Initial providers:
- World Bank Indicators API.
- Our World in Data.

Additional providers may be integrated later.

## 5. Data Flow

1. GitHub Actions triggers an ingestion job.
2. Python connectors fetch external data.
3. Raw responses are retained for traceability.
4. Data is transformed and validated.
5. Valid observations are loaded into PostgreSQL.
6. FastAPI retrieves observations from PostgreSQL.
7. Next.js displays the data to users.

## 6. Deployment Architecture

- Frontend: Vercel.
- Backend: Render.
- Database: Neon PostgreSQL.
- Ingestion: GitHub Actions.

All services will be selected based on their
available free-tier limits.

## 7. Reliability and Data Integrity

- Use idempotent ingestion.
- Preserve source information.
- Track ingestion execution status.
- Retain previously loaded data when a provider fails.
- Validate data before loading.
- Preserve historical revisions.


- Process observations in batches.
- Maintain ingestion checkpoints.
- Use database uniqueness constraints.
- Use idempotent insert/update operations.
- Update observations and preserve revisions transactionally.
- Advance checkpoints only after successful database commits.
- Track ingestion run status and failures.


## 8. Security

- Store credentials in hosting environment variables
  and GitHub Actions secrets.
- Never commit credentials.
- Validate API inputs.
- Restrict database access.

## 9. Architecture Evolution

Future possibilities:
- Object storage for raw data and Parquet files.
- DuckDB for analytical queries.
- Dedicated orchestration services.
- Distributed processing when justified.
