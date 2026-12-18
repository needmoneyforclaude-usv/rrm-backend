# rrm-backend

Backend for Research Resource Manager. FastAPI + PostgreSQL.

Frontend: https://github.com/needmoneyforclaude-usv/rrm-frontend

## Requirements

- Python 3.12+
- PostgreSQL 15+

## Setup

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set `DATABASE_URL` to your local database (user, password, database name).

## Database

Create the database in pgAdmin or psql and run `db\RRM.sql` on it once (Query Tool in pgAdmin, or psql). This creates the tables.

Then apply the migrations:

```
python db\migrate.py
```

Migrations are also applied automatically when the server starts.

## Installation without test data

`db\RRM.sql` also inserts test users, teams and resources. For a real installation use `db\RRM_productie.sql` instead: it creates only the tables and the resource categories.

```
psql -U postgres -d rrm -f db\RRM_productie.sql
uvicorn app.main:app
python db\creeaza_admin.py
```

Start the server once so the migrations are applied, then run `creeaza_admin.py`, which asks for the e-mail, name and password of the first administrator. Users sign up from the app; the administrator then sets their roles.

## Email notifications

Optional. Fill `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` and `SMTP_FROM` in `.env` to send emails when a reservation is approved, cancelled or cancelled because of maintenance. Only users who keep email notifications on in their profile get them. With `SMTP_HOST` empty no email is sent.

## Project structure

```
app/
  main.py                 FastAPI app, routers, static files
  core/                   config (.env), security (JWT, passwords), db/database.py
  models/                 SQLAlchemy models, one file per table
  api/
    dependencies.py       current user, role checks
    routers/              endpoints, they only call services
    schemas/              Pydantic request/response models
    services/             business rules (reservations, pricing, notifications)
    repositories/         database queries
db/                       migrations and SQL scripts
tests/                    pytest
```

## Run

```
uvicorn app.main:app --reload
```

API runs on http://localhost:8000, Swagger docs on http://localhost:8000/docs.

## Tests

```
pytest
```
