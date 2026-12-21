from fastapi.testclient import TestClient

from octopus.main import create_app


def test_health():
    client = TestClient(create_app())
    with client:
        res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}
