# Personalized Healthcare AI Recommender

An AI-powered system that recommends personalized medical treatments for patients based on their health data, symptoms, and risk factors. It uses machine learning models for risk prediction, causal inference, and treatment ranking.

---

## 📁 Project Structure

```
personalized-healthcare-ai/
│
├── main.py                  # Entry point — starts the FastAPI backend server
├── verify_system.py         # Quick script to verify everything is set up correctly
├── requirements.txt         # Python dependencies
├── .env.example             # Template for environment variables (copy → .env)
├── pyproject.toml           # Linter and tool configuration
├── .flake8                  # Flake8 linter settings
├── .gitignore               # Files excluded from Git
│
├── src/                     # All backend source code lives here
│   ├── config.py            # App-wide settings (database, API, ML paths, etc.)
│   ├── exceptions.py        # Custom error classes
│   ├── logging_setup.py     # Logging configuration
│   │
│   ├── models/              # Domain layer — core data structures
│   │   ├── entities.py      # Patient, Treatment, Recommendation, etc.
│   │   ├── value_objects.py  # RiskScore, ConfidenceScore, etc.
│   │   ├── repository_interfaces.py  # Abstract base classes for data access
│   │   └── domain_services.py       # Abstract service interfaces
│   │
│   ├── database/            # Database layer — SQLAlchemy ORM
│   │   ├── db_config.py     # Database engine & connection setup
│   │   ├── session.py       # Session management & table creation
│   │   ├── db_models.py     # ORM table definitions (PatientModel, etc.)
│   │   └── repositories.py  # Concrete data access implementations
│   │
│   ├── ml/                  # Machine learning layer
│   │   ├── model_registry.py   # Base classes (BaseMLModel, FeaturePipeline, etc.)
│   │   ├── implementations.py  # Concrete models (GradientBoosting, SHAP, etc.)
│   │   └── engine.py           # MLEngine — trains, loads, and runs predictions
│   │
│   ├── services/            # Business logic layer
│   │   ├── recommendation_service.py  # Main recommendation + treatment services
│   │   └── use_cases.py               # Use case workflows (create patient, etc.)
│   │
│   └── api/                 # REST API layer (FastAPI)
│       ├── main.py          # FastAPI app creation
│       ├── dependencies.py  # Middleware, CORS, Prometheus, lifespan
│       ├── schemas.py       # Request/response Pydantic models
│       └── routers/         # Route handlers
│           ├── patients.py      # Patient CRUD & recommendations
│           ├── treatments.py    # Treatment CRUD
│           ├── health.py        # Health check endpoint
│           └── chatbot.py       # Medical chatbot stub
│
├── frontend/                # Web UI (Flask)
│   └── flask/
│       ├── app.py           # Flask application & routes
│       ├── static/css/      # Stylesheets
│       └── templates/       # HTML templates (Jinja2)
│
├── scripts/                 # Setup & training scripts
│   ├── setup_database.py    # Initialize database + seed treatments
│   └── train_models.py      # Train ML models with synthetic data
│
├── tests/                   # Automated tests
│   ├── test_api_integration.py   # API endpoint tests
│   └── test_flask_frontend.py    # Flask frontend tests
│
├── alembic/                 # Database migrations
│   ├── env.py               # Migration environment config
│   └── versions/            # Migration scripts
│
├── database/                # Docker database init
│   └── init.sql             # MySQL initialization script
│
├── Dockerfile.backend       # Docker image for the backend
├── Dockerfile.frontend      # Docker image for the frontend
└── docker-compose.yml       # Run everything with Docker
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Docker** (optional, for containerized deployment)

### 1. Clone & Create Virtual Environment

```powershell
git clone <repo-url>
cd personalized-healthcare-ai
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```powershell
copy .env.example .env
```

Edit `.env` to set `DEBUG=true` for local development (uses SQLite).

### 3. Initialize Database & Train ML Models

```powershell
python scripts\setup_database.py
python scripts\train_models.py
```

### 4. Start the Backend API

```powershell
python main.py
```

- API: http://127.0.0.1:8000
- Docs: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

### 5. Start the Frontend

```powershell
python frontend\flask\app.py
```

- Frontend: http://127.0.0.1:8501

---

## 🐳 Docker

Run the full stack (MySQL + Backend + Frontend) with one command:

```powershell
docker compose up --build
```

| Service  | URL                    |
|----------|------------------------|
| Frontend | http://localhost:8501   |
| Backend  | http://localhost:8000   |
| MySQL    | localhost:3306         |

---

## 🧪 Testing

```powershell
# Run automated tests
python -m pytest -q

# Verify system health
python verify_system.py
```

---

## 📦 Database Migrations

```powershell
python -m alembic upgrade head
```

Migration files are in `alembic/versions/`.

---

## ⚙️ Environment Variables

See `.env.example` for the full list, including:

- Database connection settings
- API host/port configuration
- ML model file paths
- Security keys and CORS settings
- Logging level and format

---

## 🏗️ How It Works

1. **Patient data** is submitted through the Flask frontend or API
2. The **recommendation service** assesses risk using ML models (or heuristic fallbacks)
3. Treatments are **ranked** based on symptom relevance, effectiveness, and patient risk
4. **Causal inference** estimates the expected treatment effect
5. A **recommendation** is generated with clinical reasoning and alternatives
6. Results are displayed on the **dashboard** with feature importance explanations

# python frontend\flask\app.py   
# uvicorn backend.app:app --reload --port 8000 