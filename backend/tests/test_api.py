from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from app import ai_service
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client(tmp_path):
    database_url = URL.create(
        "sqlite",
        database=str(tmp_path / "test.db"),
    )
    test_engine = create_engine(
        database_url,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=test_engine)
    test_session_local = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    def override_get_db():
        db = test_session_local()
        try:
            yield db
        finally:
            db.close()

    original_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_overrides)
        test_engine.dispose()


def valid_user(**overrides):
    user = {
        "name": "Taylor Example",
        "email": "taylor@example.com",
        "phone": "+15555550123",
        "designation": "Software Developer",
    }
    return {**user, **overrides}


def test_submit_with_openai_saves_user_and_handles_consecutive_requests(
    client,
    monkeypatch,
):
    class FakeResponses:
        def create(self, **kwargs):
            return SimpleNamespace(output_text="A test joke.")

    class FakeClient:
        def __init__(self, api_key, timeout, max_retries):
            assert timeout == 15.0
            assert max_retries == 0
            self.responses = FakeResponses()

    monkeypatch.setattr(ai_service, "OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(ai_service, "OpenAI", FakeClient)

    first = client.post("/api/submit", json=valid_user())
    second = client.post(
        "/api/submit",
        json=valid_user(email="second@example.com"),
    )

    assert first.status_code == 200
    assert first.json()["joke"] == "A test joke."
    assert first.json()["source"] == "openai"
    assert second.status_code == 200
    assert second.json()["user_id"] != first.json()["user_id"]

    users = client.get("/api/users").json()
    assert users["total"] == 2
    assert all(user["ai_joke"] == "A test joke." for user in users["users"])


def test_submit_saves_user_when_openai_fails(client, monkeypatch):
    def fail_to_create_client(**kwargs):
        raise RuntimeError("OpenAI unavailable")

    monkeypatch.setattr(ai_service, "OPENAI_API_KEY", "test-key")
    monkeypatch.setattr(ai_service, "OpenAI", fail_to_create_client)

    response = client.post("/api/submit", json=valid_user())

    assert response.status_code == 200
    assert response.json()["source"] == "fallback"
    assert response.json()["joke"]

    users = client.get("/api/users").json()
    assert users["total"] == 1
    assert users["users"][0]["ai_joke"] == response.json()["joke"]


def test_cors_preflight_allows_live_server_origin(client):
    response = client.options(
        "/api/submit",
        headers={
            "Origin": "http://127.0.0.1:5500",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://127.0.0.1:5500"
    )


@pytest.mark.parametrize(
    ("payload", "expected_field"),
    [
        (valid_user(email="not-an-email"), "email"),
        (valid_user(phone="abc1234567"), "phone"),
        (
            {
                "name": "Taylor Example",
                "email": "taylor@example.com",
                "phone": "+15555550123",
            },
            "designation",
        ),
    ],
)
def test_invalid_submit_returns_field_specific_validation_error(
    client,
    payload,
    expected_field,
):
    response = client.post("/api/submit", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == expected_field
    assert client.get("/api/users").json()["total"] == 0
