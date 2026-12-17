# Unified Resource Management Engine (URME)

Multi-tenant resource management and asynchronous task processing backend built with FastAPI and PostgreSQL.

## Features
- **Schema-per-tenant:** JWT claims route database sessions to each tenant's PostgreSQL schema.
- **Concurrent task processing:** `SELECT FOR UPDATE SKIP LOCKED` lets workers skip tasks locked by another worker.
- **Request validation:** Pydantic V2 validates API payloads.
- **Tenant provisioning:** A schema and its tables are created when a company registers.

## Tech Stack
Python 3.10+, FastAPI, Pydantic V2, SQLAlchemy (AsyncIO), PostgreSQL 15, Alembic, PyJWT, Passlib (bcrypt), Docker Compose
