# Unified Resource Management Engine (URME)

An enterprise-grade, multi-tenant resource management and asynchronous task processing engine built with modern asynchronous Python, FastAPI, and PostgreSQL. 

---

##  Architectural Highlights

- **Dynamic Schema-per-Tenant Multi-Tenancy:** Implements strict data isolation. Incoming JWT claims dynamically route database sessions to isolated PostgreSQL schemas (`tenant_<company_name>`) at runtime via custom async middleware.
- **Distributed Concurrency Control (`SELECT FOR UPDATE SKIP LOCKED`):** Utilizes PostgreSQL row-level locks to ensure multiple background worker threads can query and process a task queue concurrently without race conditions or duplicate execution.
- **Strict Type Safety & High Throughput:** Built on **FastAPI (Async)** and **Pydantic V2** to maximize I/O throughput and validate payloads at the edge with zero CPU overhead.
- **Automated Tenant Provisioning:** Programmatically provisions isolated PostgreSQL schemas and provisions domain tables (`Base.metadata.create_all`) upon enterprise client registration.

---

##  Tech Stack

- **Backend:** Python 3.10+, FastAPI, Pydantic V2, Uvicorn
- **Database & ORM:** PostgreSQL 15, SQLAlchemy (AsyncIO), Alembic
- **Authentication:** PyJWT, Passlib (Bcrypt)
- **DevOps:** Docker, Docker Compose

---

## Project Architecture

```tree
urme_engine/
│
├── app/
│   ├── core/              # System configurations, DB connection pool, security/JWT
│   ├── middleware/        # Tenant schema routing middleware
│   ├── modules/           # Modular business domain logic
│   │   ├── auth/          # Tenant registration & JWT issuance
│   │   └── resources/     # Multi-tenant resource management & task engine
│   └── main.py            # FastAPI application entrypoint
│
├── docker-compose.yml     # PostgreSQL and Redis services configuration
├── requirements.txt       # Python dependencies
└── README.md