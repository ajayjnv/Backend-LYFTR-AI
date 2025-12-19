# Lyftr AI — Backend 

Minimal FastAPI backend skeleton used for the Lyftr AI assignment. It exposes
simple webhook ingestion and read-only message APIs backed by SQLite.

## Features
- Webhook endpoint that validates signatures and payloads
- Stores messages in a local SQLite database (idempotent inserts)
- Basic metrics endpoint (`/metrics`) for in-memory counters
- Health endpoints: `/health/live` and `/health/ready`

## Quickstart
1. Copy `.env.example` to `.env` and edit values as needed.
2. Create and activate a virtual environment and install deps:

python -m venv venv
venv\Scripts\activate       # Windows
pip install -r requirements.txt

3. Run the app in development mode:

uvicorn app.main:app --reload

4. Run tests:

pytest

## Environment
Required environment variables (see `.env.example`):
- `DATABASE_URL` — SQLite URL, e.g. `sqlite:///./data/app.db`
- `WEBHOOK_SECRET` — secret used to verify webhook signatures
- `LOG_LEVEL` — logging level (default: `INFO`)

## HTTP Endpoints
- `GET /health/live` — liveness probe (200 when process is up)
- `GET /health/ready` — readiness probe (200 when DB accessible and configured)
- `POST /webhook` — accepts signed webhook payloads (see `app/schemas.py`)
- `GET /messages` — list messages with pagination and filters
- `GET /stats` — aggregate message stats
- `GET /metrics` — simple text metrics for Prometheus-style scraping

## Development notes
- Database helper: `app/models.py` creates the SQLite DB and `messages` table.
- Storage logic: `app/storage.py` contains insert/fetch functions used by the API.
- Schemas and validation: `app/schemas.py` (Pydantic v2)
- Logging: structured JSON via `app/logging_utils.py`


