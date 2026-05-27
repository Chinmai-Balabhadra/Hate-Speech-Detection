from app.flask_app import app


def test_flask_predict_api():
    client = app.test_client()
    response = client.post("/api/predict", json={"text": "I respect people from every community."})
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["label"] == "Normal Speech"
    assert "language" in payload


def test_flask_status_api():
    client = app.test_client()
    response = client.get("/api/status")
    assert response.status_code == 200
    assert response.get_json()["model_ready"] is True
