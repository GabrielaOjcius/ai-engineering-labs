from fastapi.testclient import TestClient

from backend_lab.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_search_endpoint_returns_citable_results():
    response = client.post("/v1/search", json={"query": "hybrid retrieval", "limit": 2})

    assert response.status_code == 200
    assert response.json()[0]["source"].endswith("README.md")
