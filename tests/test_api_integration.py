import httpx
import pytest

from src.api.main import app


@pytest.mark.asyncio
async def test_health_endpoint():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as client:
        response = await client.get("/health", headers={"x-request-id": "test-request-id"})
    assert response.status_code == 200
    assert response.headers.get("x-request-id") == "test-request-id"
    payload = response.json()
    assert payload["status"] in {"healthy", "degraded"}
    assert "database" in payload
    assert "ml_models" in payload


@pytest.mark.asyncio
async def test_metrics_endpoint_exposes_prometheus_text():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as client:
        response = await client.get("/metrics")

    assert response.status_code == 200
    assert "text/plain" in response.headers.get("content-type", "")
    assert "http_requests_total" in response.text


@pytest.mark.asyncio
async def test_recommendation_flow():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://localhost") as client:
        treatment_payload = {
            "name": "Integration Test Treatment",
            "description": "Treatment for integration testing",
            "category": "integration",
            "effectiveness_score": 0.75,
            "side_effects": ["dry_mouth"],
            "contraindications": ["pregnancy"],
        }
        treatment_response = await client.post("/treatments", json=treatment_payload)
        assert treatment_response.status_code == 200

        patient_payload = {
            "name": "Integration Test Patient",
            "age": 45,
            "gender": "male",
            "medical_history": ["hypertension"],
            "current_symptoms": ["fatigue"],
            "vital_signs": {
                "heart_rate": 88,
                "blood_pressure_systolic": 135,
                "blood_pressure_diastolic": 85,
                "temperature": 36.9,
                "oxygen_saturation": 97,
                "respiratory_rate": 16,
            },
            "lab_results": {
                "glucose": 115,
                "cholesterol": 210,
                "hemoglobin": 13.8,
                "creatinine": 1.0,
            },
            "risk_factors": ["smoking"],
        }

        patient_response = await client.post("/patients", json=patient_payload)
        assert patient_response.status_code == 200
        patient_id = patient_response.json()["id"]

        recommendation_response = await client.post(f"/patients/{patient_id}/recommendations")
        assert recommendation_response.status_code == 200
        recommendation_payload = recommendation_response.json()
        assert "risk_score" in recommendation_payload
        assert "clinical_reasoning" in recommendation_payload

        list_response = await client.get(f"/patients/{patient_id}/recommendations")
        assert list_response.status_code == 200
        assert isinstance(list_response.json(), list)
        assert len(list_response.json()) >= 1

        explanation_response = await client.get(f"/patients/{patient_id}/explanation")
        assert explanation_response.status_code == 200
        explanation_payload = explanation_response.json()
        assert "feature_importance" in explanation_payload
