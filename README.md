# University Laboratory Equipment Booking API

A small beginner-friendly FastAPI backend using uv, SQLAlchemy 2, Pydantic and SQLite. No Docker.

## Run locally

Requirements: Python 3.11+ and uv.

    uv sync
    uv run python create_admin.py
    uv run uvicorn app.main:app --reload

Open http://127.0.0.1:8000/docs for interactive API documentation. The SQLite file laboratory.db is created automatically.

Before deployment, set a private SECRET_KEY environment variable. The fallback key in the source is for local learning only.

## Frontend connection

The frontend calls this API over HTTP. It must not connect directly to SQLite.

1. Start the backend at http://127.0.0.1:8000.
2. Send POST /auth/login with JSON: {"email":"manager@example.com","password":"your-password"}.
3. Read access_token from the response.
4. Include this header on protected requests: Authorization: Bearer YOUR_ACCESS_TOKEN.
5. Send JSON bodies with Content-Type: application/json.

Example JavaScript:

    const API_URL = "http://127.0.0.1:8000";

    const loginResponse = await fetch(API_URL + "/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password })
    });
    const login = await loginResponse.json();

    const response = await fetch(API_URL + "/equipment", {
      headers: { Authorization: "Bearer " + login.access_token }
    });
    const equipment = await response.json();

Use /docs to inspect every endpoint, its input fields and its response format.

## Main endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | /auth/login | Log in |
| POST | /auth/change-password | Change password |
| GET | /users/me | Current profile |
| POST | /users | Manager creates a login account |
| GET | /equipment | Equipment types and availability |
| GET, POST | /equipment/units | List and create physical units |
| POST | /equipment/categories | Create category |
| POST | /equipment/types | Create equipment type |
| GET, POST | /reservations | List and create reservations |
| PATCH | /reservations/{id}/cancel | Cancel reservation |
| POST | /loans/issue?reservation_id=1 | Hand over reserved unit |
| GET | /loans | List loans |
| PATCH | /loans/{id}/return | Process return |
| GET, POST | /fines | List and create fines |
| PATCH | /fines/{id}/pay | Mark fine paid |
| PATCH | /fines/{id}/waive?reason=... | Manager waives fine |
| GET, POST | /repairs | List and report damage |
| PATCH | /repairs/{id}/complete | Maintenance marks repair complete |
| PATCH | /repairs/{id}/approve | Manager/ lab technician approves repair |
| GET, POST | /restock-requests | List and request stock |
| PATCH | /restock-requests/{id}/decide?decision=approved | Manager approves/rejects |
| GET | /audit-logs | Manager views audit history |

Roles are checked in the API. Students can only view their own reservations, loans and fines.

## Project structure

    app/
      __init__.py
      database.py
      main.py
      models.py
      schemas.py
    create_admin.py
    pyproject.toml
    README.md

database.py is the SQLite connection; models.py defines tables; schemas.py validates incoming data; main.py contains routes and permissions; create_admin.py creates the first manager.

## Should app/__init__.py exist?

Yes. Keep the tiny file. It marks app as a Python package and makes imports such as from app import models clear. It needs no code beyond a docstring.

## Deliberate simplifications and important next work

All entities in the supplied database plan have SQLAlchemy models. The API implements the central login, equipment, reservation, loan, fine, repair, restock and audit flows. This is a learning foundation, not a production-ready university system.

Important gaps to complete before real use:
- Creating a user login does not yet create its matching student/manager/technician profile record. Add role-specific profile forms and endpoints.
- Add reservation time-overlap checks and database-level protection against simultaneous bookings of one unit.
- Add manager workflows for deactivating users, resetting passwords, confirming unrepairable equipment, and fulfilling approved restock requests.
- Configure CORS for the exact frontend development URL.
- Add Alembic migrations when the schema changes. create_all creates missing tables but does not update existing tables.
- Add tests, backups, HTTPS, a strong SECRET_KEY and a security review.

Date fields use naive UTC datetimes. Send ISO 8601 date-time strings consistently. Fine amounts are numeric; agree on the currency before use.
