"""Flask frontend for Personalized Healthcare AI Recommender."""

import logging
import os
import sys
from pathlib import Path
from typing import Any, Optional, cast

# Add project root to path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import requests
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect

from src.config import settings

app = Flask(__name__)
app.secret_key = settings.secret_key
csrf = CSRFProtect(app)
logger = logging.getLogger(__name__)


class HealthcareFrontend:
    """Flask frontend for healthcare recommendations."""

    def __init__(self):
        raw_api_base_url = os.getenv("API_BASE_URL", settings.api_url).rstrip("/")
        # 0.0.0.0 is valid for servers to bind, not for clients to call.
        self.api_base_url = raw_api_base_url.replace("://0.0.0.0", "://127.0.0.1")

    def check_api_health(self) -> bool:
        """Check if API is healthy."""
        try:
            response = requests.get(f"{self.api_base_url}/health", timeout=30)
            return response.status_code == 200
        except Exception:
            return False

    def create_patient(self, patient_data: dict[str, Any]) -> Optional[dict[str, Any]]:
        """Create a new patient via API."""
        try:
            response = requests.post(
                f"{self.api_base_url}/patients",
                json=patient_data,
                headers={"Content-Type": "application/json"},
                timeout=30,
            )
            if response.status_code == 200:
                return cast(dict[str, Any], response.json())
            return None
        except Exception as e:
            logger.exception("Failed to create patient: %s", str(e))
            return None

    def generate_recommendation(self, patient_id: str) -> Optional[dict[str, Any]]:
        """Generate recommendation for patient."""
        try:
            response = requests.post(
                f"{self.api_base_url}/patients/{patient_id}/recommendations", timeout=30
            )
            if response.status_code == 200:
                return cast(dict[str, Any], response.json())
            return None
        except Exception as e:
            logger.exception("Failed to generate recommendation: %s", str(e))
            return None

    def get_explanation(self, patient_id: str) -> Optional[dict[str, Any]]:
        """Get prediction explanation."""
        try:
            response = requests.get(
                f"{self.api_base_url}/patients/{patient_id}/explanation", timeout=30
            )
            if response.status_code == 200:
                return cast(dict[str, Any], response.json())
            return None
        except Exception as e:
            logger.exception("Failed to get explanation: %s", str(e))
            return None

    def get_treatments(self) -> list[dict[str, Any]]:
        """Get all available treatments."""
        try:
            response = requests.get(f"{self.api_base_url}/treatments", timeout=30)
            if response.status_code == 200:
                return cast(list[dict[str, Any]], response.json())
            return []
        except Exception as e:
            logger.exception("Failed to get treatments: %s", str(e))
            return []

    def get_treatment_by_id(self, treatment_id: str) -> Optional[dict[str, Any]]:
        """Resolve treatment details from treatment list."""
        treatments = self.get_treatments()
        return next((t for t in treatments if t.get("id") == treatment_id), None)


frontend = HealthcareFrontend()


@app.route("/")
def index():
    """Home page."""
    api_healthy = frontend.check_api_health()
    if not api_healthy:
        flash("API service is not available. Please ensure the backend is running.", "error")
    return render_template("index.html", api_healthy=api_healthy)


def safe_int(value, default=0):
    """Safely convert form value to int."""
    if not value or value == "":
        return default
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    """Safely convert form value to float."""
    if not value or value == "":
        return default
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


@app.route("/patient", methods=["GET", "POST"])
def patient():
    """Patient input form."""
    if request.method == "POST":
        # Collect form data
        patient_data = {
            "name": request.form.get("name"),
            "age": safe_int(request.form.get("age"), 30),
            "gender": request.form.get("gender"),
            "medical_history": [],  # Could be expanded
            "current_symptoms": request.form.getlist("symptoms"),
            "vital_signs": {
                "heart_rate": safe_int(request.form.get("heart_rate"), 70),
                "blood_pressure_systolic": safe_int(request.form.get("blood_pressure_systolic"), 120),
                "blood_pressure_diastolic": safe_int(request.form.get("blood_pressure_diastolic"), 80),
                "temperature": safe_float(request.form.get("temperature"), 36.6),
                "oxygen_saturation": safe_int(request.form.get("oxygen_saturation"), 98),
                "respiratory_rate": safe_int(request.form.get("respiratory_rate"), 16),
            },
            "lab_results": {
                "glucose": safe_float(request.form.get("glucose"), 100.0),
                "cholesterol": safe_float(request.form.get("cholesterol"), 200.0),
                "hemoglobin": safe_float(request.form.get("hemoglobin"), 14.0),
                "creatinine": safe_float(request.form.get("creatinine"), 1.0),
            },
            "risk_factors": request.form.getlist("risk_factors"),
        }

        # Create patient
        patient = frontend.create_patient(patient_data)
        if patient:
            session["patient_id"] = patient["id"]
            session["patient_data"] = patient_data

            # Generate recommendation
            recommendation = frontend.generate_recommendation(patient["id"])
            if recommendation:
                session["recommendation"] = recommendation
                flash("Patient profile created and recommendation generated.", "success")
                return redirect(url_for("recommendation"))
            else:
                flash("Patient created but failed to generate recommendation", "warning")
        else:
            flash("Failed to create patient profile", "error")

    return render_template("patient.html")


@app.route("/recommendation")
def recommendation():
    """Display recommendation."""
    if "recommendation" not in session:
        flash("Please create a patient profile first", "info")
        return redirect(url_for("patient"))

    recommendation = session["recommendation"]
    treatment = frontend.get_treatment_by_id(recommendation.get("treatment_id"))
    return render_template(
        "recommendation.html", recommendation=recommendation, treatment=treatment
    )


@app.route("/dashboard")
def dashboard():
    """Risk assessment dashboard."""
    if "patient_id" not in session:
        flash("Please create a patient profile first", "info")
        return redirect(url_for("patient"))

    patient_id = session["patient_id"]
    explanation = frontend.get_explanation(patient_id)

    return render_template("dashboard.html", explanation=explanation)


@app.route("/treatments")
def treatments():
    """Treatment comparison."""
    treatments = frontend.get_treatments()
    return render_template("treatments.html", treatments=treatments)


@app.route("/healthz")
def healthz():
    """Frontend health endpoint for container checks."""
    return {"status": "ok"}, 200


if __name__ == "__main__":
    app.run(host=settings.frontend_host, port=settings.frontend_port, debug=settings.debug)
