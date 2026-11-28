
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from main import app
from app.core.exception_handlers import register_exception_handlers
from app.core.request_middleware import RequestIDMiddleware


def assert_request_id_matches(response):
    """Verify request ID consistency in body and header."""

    data = response.json()

    assert data["request_id"]
    assert response.headers["X-Request-ID"] == data["request_id"]


def test_validation_error_response():
    """Test centralized validation error handling."""

    client = TestClient(app)

    response = client.post(
        "/api/v1/chat/",
        json={},
    )

    assert response.status_code == 422

    data = response.json()

    assert data["success"] is False
    assert data["error"]["code"] == "VALIDATION_ERROR"

    assert_request_id_matches(response)


def test_http_exception_response():
    """Test centralized HTTP exception handling."""

    client = TestClient(app)

    response = client.get(
        "/this-endpoint-does-not-exist"
    )

    assert response.status_code == 404

    data = response.json()

    assert data["success"] is False
    assert data["error"]["code"] == "HTTP_ERROR"
    assert data["error"]["message"] == (
        "The requested resource was not found."
    )

    assert_request_id_matches(response)


def test_http_exception_hides_internal_details():
    """Ensure internal HTTP exception details are never exposed."""

    test_app = FastAPI(debug=False)

    test_app.add_middleware(RequestIDMiddleware)

    register_exception_handlers(test_app)

    @test_app.get("/private-error")
    def private_error():
        raise HTTPException(
            status_code=400,
            detail="Internal database password=secret123",
        )

    client = TestClient(test_app)

    response = client.get("/private-error")

    assert response.status_code == 400
    assert "secret123" not in response.text
    assert "Internal database" not in response.text

    data = response.json()

    assert data["error"]["message"] == (
        "Bad request. Please check your input."
    )

    assert_request_id_matches(response)


def test_unexpected_exception_response():
    """Test centralized unexpected exception handling."""

    test_app = FastAPI(debug=False)

    test_app.add_middleware(RequestIDMiddleware)

    register_exception_handlers(test_app)

    @test_app.get("/test-error")
    def trigger_error():
        raise RuntimeError(
            "This is a private internal test error."
        )

    client = TestClient(
        test_app,
        raise_server_exceptions=False,
    )

    response = client.get("/test-error")

    assert response.status_code == 500

    data = response.json()

    assert data["success"] is False
    assert (
        data["error"]["code"]
        == "INTERNAL_SERVER_ERROR"
    )

    assert_request_id_matches(response)

    assert (
        "private internal test error"
        not in response.text
    )
