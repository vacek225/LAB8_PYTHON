import json
import time
from pathlib import Path

from fastapi.testclient import TestClient
from loguru import logger

from app.config import settings
from app.main import app


def test_custom_exception_a_returns_error_response():
    with TestClient(app) as client:
        response = client.get("/test/a/-5")

    assert response.status_code == 409
    assert response.json() == {
        "status_code": 409,
        "error_type": "CustomAError",
        "message": "Value cannot be negative (CustomA)",
        "details": None,
    }


def test_custom_exception_b_returns_error_response():
    with TestClient(app) as client:
        response = client.get("/test/b/200")

    assert response.status_code == 404
    assert response.json()["error_type"] == "CustomBError"
    assert response.json()["message"] == "Item 200 not found"


def test_validation_error_uses_problem_details():
    payload = {
        "username": "a",
        "age": 17,
        "email": "not-email",
        "password": "short",
    }
    with TestClient(app) as client:
        response = client.post("/users/register", json=payload)

    assert response.status_code == 422
    assert response.headers["content-type"].startswith("application/problem+json")
    data = response.json()
    assert data["title"] == "Validation Error"
    fields = {error["field"] for error in data["errors"]}
    assert "body.username" in fields
    assert "body.age" in fields
    assert "body.email" in fields
    assert "body.password" in fields


def test_complex_password_validation_success():
    payload = {
        "username": "alice",
        "age": 25,
        "email": "alice@example.com",
        "password": "Secure1!",
    }
    with TestClient(app) as client:
        response = client.post("/users/register", json=payload)

    assert response.status_code == 200
    assert response.json() == {
        "username": "alice",
        "email": "alice@example.com",
    }


def test_http_exception_handler_and_request_id():
    with TestClient(app) as client:
        response = client.get("/test/http/418", headers={"X-Request-ID": "req-test"})

    assert response.status_code == 418
    assert response.headers["X-Request-ID"] == "req-test"
    assert response.json()["error_type"] == "HTTPException"
    assert response.json()["message"] == "HTTP error 418"


def test_global_exception_handler():
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/test/boom")

    assert response.status_code == 500
    assert response.json()["error_type"] == "InternalServerError"
    assert response.json()["message"] == "Internal Server Error"


def test_error_log_file_is_written_and_masks_sensitive_data():
    log_path = Path(settings.log_file)
    before = log_path.read_text(encoding="utf-8").splitlines() if log_path.exists() else []

    with TestClient(app) as client:
        response = client.post(
            "/users/register",
            json={
                "username": "bob",
                "age": 20,
                "email": "bob@example.com",
                "password": "plainpassword",
            },
        )

    assert response.status_code == 422
    logger.complete()
    time.sleep(0.2)
    assert log_path.exists()

    lines = log_path.read_text(encoding="utf-8").splitlines()
    entries = [json.loads(line) for line in lines[len(before) :]]
    body_values = [
        entry["record"]["extra"].get("body")
        for entry in entries
        if entry["record"]["extra"].get("body")
    ]
    assert any('"password": "***"' in body for body in body_values)
