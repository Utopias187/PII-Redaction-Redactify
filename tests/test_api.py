import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_redacts_text():
    response = client.post("/redact", json={"text": "Mail user@example.com"})

    assert response.status_code == 200
    assert "user@example.com" not in response.json()["redacted_text"]


@pytest.mark.parametrize("name", ["README.md", "../secret.yaml", "C:/Windows/win.ini"])
def test_rejects_unknown_policy_files(name):
    response = client.post("/redact", json={"text": "hi", "policy_name": name})

    assert response.status_code == 422
