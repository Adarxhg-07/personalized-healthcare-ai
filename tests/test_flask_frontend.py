from frontend.flask.app import app


def test_index_renders_with_healthy_api(monkeypatch):
    monkeypatch.setattr("frontend.flask.app.frontend.check_api_health", lambda: True)
    with app.test_client() as client:
        response = client.get("/")
    assert response.status_code == 200
    assert b"System Status" in response.data


def test_recommendation_fallback_renders_without_treatment(monkeypatch):
    monkeypatch.setattr("frontend.flask.app.frontend.get_treatment_by_id", lambda _: None)
    with app.test_client() as client:
        with client.session_transaction() as sess:
            sess["recommendation"] = {
                "id": "r1",
                "patient_id": "p1",
                "treatment_id": "unknown",
                "risk_score": 0.2,
                "confidence_score": 0.8,
                "causal_effect_estimate": 0.3,
                "ranking_score": 0.4,
                "clinical_reasoning": "Reasoning",
                "alternative_treatments": [],
                "created_at": "2026-01-01T00:00:00",
            }
        response = client.get("/recommendation")
    assert response.status_code == 200
    assert b"Treatment ID" in response.data
