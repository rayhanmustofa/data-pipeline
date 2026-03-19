# Data Pipeline

A 3-service Docker data pipeline: Flask mock server → FastAPI ingestion → PostgreSQL.

## Architecture

- **mock-server** (Flask, port 5000) — Serves customer JSON data with pagination
- **pipeline-service** (FastAPI, port 8000) — Ingests data from mock server, upserts into PostgreSQL, exposes query endpoints
- **postgres** (PostgreSQL 15, port 5432) — Persistent storage

## Setup

```bash
docker-compose up -d --build
```

## API Endpoints

### Mock Server (port 5000)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/customers?page=1&limit=10` | Paginated customer list |
| GET | `/api/customers/<id>` | Single customer by ID |

### Pipeline Service (port 8000)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/ingest` | Trigger data ingestion from mock server |
| GET | `/api/customers?page=1&limit=10` | Query customers from DB |
| GET | `/api/customers/{id}` | Single customer from DB |

## Testing

```bash
# Health checks
curl http://localhost:5000/api/health
curl http://localhost:8000/api/health

# Mock server data
curl "http://localhost:5000/api/customers?page=1&limit=5"
curl http://localhost:5000/api/customers/C001

# Run ingestion
curl -X POST http://localhost:8000/api/ingest

# Query ingested data
curl "http://localhost:8000/api/customers?page=1&limit=5"
curl http://localhost:8000/api/customers/C001
```

## Teardown

```bash
docker-compose down -v
```
