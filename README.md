# AI Support Hub

B2B technical support portfolio application with human-approved AI response drafts.

## Local backend

From `backend`, install dependencies with `pip install -r requirements.txt`, run `alembic upgrade head`, then `uvicorn main:app --reload`. Run `pytest` for tests. API documentation: http://localhost:8000/docs.

SQLite is the default local database. Tests use isolated temporary SQLite files.

## PostgreSQL with Docker

Copy .env.example to .env and choose a local alphanumeric password. Run `docker compose up --build` from the repository root. The API applies migrations at startup. PostgreSQL data is stored in a named volume. The API binds to localhost only.

## Status

Ticket persistence is implemented. Authentication, tenant isolation, vector retrieval and AI integrations are planned, not implemented. Use synthetic data only. Do not expose this unauthenticated API publicly.
