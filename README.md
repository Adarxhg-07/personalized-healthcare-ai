# Personalized Healthcare AI Recommender

Production-grade healthcare recommendation system with FastAPI backend, Flask frontend, and ML-driven treatment ranking.

## Architecture

- `src/domain`: entities and repository contracts
- `src/application`: use-cases and orchestration services
- `src/infrastructure`: database and ML model implementations
- `src/api`: FastAPI entrypoints and routers
- `frontend/flask`: user-facing web application

## Quick Start

### Prerequisites

- Python 3.11+
- Docker (optional, for container deployment)

### Local Setup

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### Initialize Database & ML Models

Before running the backend, you must initialize the database schema, seed initial treatments, and train the baseline ML models (since `.pkl` artifacts are excluded from Git).

```powershell
.\.venv\Scripts\python.exe scripts\setup_database.py
.\.venv\Scripts\python.exe scripts\train_models.py
```

### Run Backend

```powershell
.\.venv\Scripts\python.exe main.py
```

Backend endpoints:

- API: `http://127.0.0.1:8000`
- Health: `http://127.0.0.1:8000/health`
- Docs (if enabled): `http://127.0.0.1:8000/docs`

### Run Frontend

```powershell
.\.venv\Scripts\python.exe frontend\flask\app.py
```

Frontend: `http://127.0.0.1:8501`

## Docker

```powershell
docker compose up --build
```

Services:

- Frontend: `http://localhost:8501`
- Backend: `http://localhost:8000`
- MySQL: `localhost:3306`

## Training Models

```powershell
.\.venv\Scripts\python.exe scripts\train_models.py
```

## Database Migrations

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Migration files live in `alembic/versions`.

## Testing and Verification

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe verify_system.py
```

## CI

GitHub Actions workflow is available at `.github/workflows/ci.yml` and runs:

- dependency install
- automated tests
- system verification script

## Environment Variables

See `.env.example` for full configuration, including:

- database and API settings
- `ALLOWED_ORIGINS` and `ALLOWED_HOSTS`
- `API_DOCS_ENABLED`
- secret and logging settings
