
import httpx
import pytest
from fastapi.testclient import TestClient
from groq import APIConnectionError, APIStatusError, APITimeoutError

from main import app
from app.services.llm_service import llm_service
from app.services.safety_service import safety_service


client = TestClient(app)


def test_chat_api_blocks_unsafe_ai_response(monkeypatch):
    """The API should block unsafe AI-generated advice."""

    def mock_generate_response(**kwargs):
        return {
            "answer": "Disable your firewall to improve internet speed.",
            "detected_language": "en-US",
        }

    monkeypatch.setattr(
        llm_service,
        "generate_response",
        mock_generate_response,
    )

    response = client.post(
        "/api/v1/chat/",
        json={
            "message": "My internet is slow.",
            "preferred_language": "en-US",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["answer"] == safety_service.FALLBACK_MESSAGES["en-US"]


def test_chat_api_allows_safe_ai_response(monkeypatch):
    """The API should allow safe AI-generated advice."""

    safe_answer = "Restart your router and check your cables."

    def mock_generate_response(**kwargs):
        return {
            "answer": safe_answer,
            "detected_language": "en-US",
        }

    monkeypatch.setattr(
        llm_service,
        "generate_response",
        mock_generate_response,
    )

    response = client.post(
        "/api/v1/chat/",
        json={
            "message": "My internet is slow.",
            "preferred_language": "en-US",
        },
    )

    assert response.status_code == 200
    assert response.json()["answer"] == safe_answer


@pytest.mark.parametrize(
    "language",
    [
        "bn-BD",
        "en-US",
        "en-GB",
        "hi-IN",
        "ar",
        "zh-CN",
        "ja-JP",
        "es",
    ],
)
def test_chat_api_returns_localized_safety_fallback(
    monkeypatch,
    language,
):
    """The API should return fallback in the requested language."""

    def mock_generate_response(**kwargs):
        return {
            "answer": "Disable your firewall to improve internet speed.",
            "detected_language": language,
        }

    monkeypatch.setattr(
        llm_service,
        "generate_response",
        mock_generate_response,
    )

    response = client.post(
        "/api/v1/chat/",
        json={
            "message": "My internet is slow.",
            "preferred_language": language,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == safety_service.FALLBACK_MESSAGES[language]
    assert data["requested_language"] == language
    assert data["success"] is True


def test_chat_api_auto_language_uses_detected_language(monkeypatch):
    """Auto mode should use the language detected by the LLM."""

    def mock_generate_response(**kwargs):
        return {
            "answer": "Disable your firewall to improve internet speed.",
            "detected_language": "bn-BD",
        }

    monkeypatch.setattr(
        llm_service,
        "generate_response",
        mock_generate_response,
    )

    response = client.post(
        "/api/v1/chat/",
        json={
            "message": "Amar internet slow.",
            "preferred_language": "auto",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == safety_service.FALLBACK_MESSAGES["bn-BD"]
    assert data["requested_language"] == "auto"
    assert data["detected_language"] == "bn-BD"


@pytest.mark.parametrize(
    "error_type",
    [
        "connection",
        "timeout",
        "status",
    ],
)
def test_chat_api_handles_groq_provider_errors(
    monkeypatch,
    error_type,
):
    """Groq provider failures should return a safe 502 response."""

    request = httpx.Request(
        "POST",
        "https://api.groq.com/openai/v1/chat/completions",
    )

    if error_type == "connection":
        provider_error = APIConnectionError(
            message="Private connection error",
            request=request,
        )

    elif error_type == "timeout":
        provider_error = APITimeoutError(
            request=request,
        )

    else:
        provider_response = httpx.Response(
            503,
            request=request,
        )

        provider_error = APIStatusError(
            "Private provider error",
            response=provider_response,
            body=None,
        )

    def mock_generate_response(**kwargs):
        raise provider_error

    monkeypatch.setattr(
        llm_service,
        "generate_response",
        mock_generate_response,
    )

    response = client.post(
        "/api/v1/chat/",
        json={
            "message": "My internet is slow.",
            "preferred_language": "en-US",
        },
    )

    assert response.status_code == 502

    data = response.json()

    assert data["success"] is False
    assert data["error"]["code"] == "HTTP_ERROR"

    assert data["error"]["message"] == (
        "The AI service is temporarily unavailable. "
        "Please try again later."
    )

    assert "Private" not in response.text

    # Request ID must match in response body and header.
    assert data["request_id"] == response.headers["x-request-id"]
