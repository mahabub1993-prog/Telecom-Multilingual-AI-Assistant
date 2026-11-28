
from unittest.mock import MagicMock, patch

import pytest

from app.services.llm_service import LLMService


@pytest.fixture
def service():
    return LLMService()


def test_empty_question(service):
    with pytest.raises(ValueError):
        service.generate_response("")


def test_whitespace_question(service):
    with pytest.raises(ValueError):
        service.generate_response("   ")


def test_unsupported_language(service):
    with pytest.raises(ValueError):
        service.generate_response("Hello", "fr-FR")


@patch("app.services.llm_service.Groq")
def test_successful_response(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(
            message=MagicMock(
                content=(
                    '{"answer": "Hello! How can I help?", '
                    '"detected_language": "en-US"}'
                ),
                tool_calls=None,
            )
        )
    ]

    service.client = mock_client

    result = service.generate_response("Hello", "auto")

    assert result["answer"] == "Hello! How can I help?"
    assert result["detected_language"] == "en-US"


@patch("app.services.llm_service.Groq")
def test_empty_ai_response(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(
            message=MagicMock(content="", tool_calls=None)
        )
    ]

    service.client = mock_client

    with pytest.raises(RuntimeError):
        service.generate_response("Hello")


@patch("app.services.llm_service.Groq")
def test_invalid_json_response(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(
            message=MagicMock(
                content="Invalid JSON",
                tool_calls=None,
            )
        )
    ]

    service.client = mock_client

    with pytest.raises(RuntimeError, match="invalid JSON"):
        service.generate_response("Hello")


@patch("app.services.llm_service.Groq")
def test_unknown_detected_language(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(
            message=MagicMock(
                content=(
                    '{"answer": "Hello!", '
                    '"detected_language": "fr-FR"}'
                ),
                tool_calls=None,
            )
        )
    ]

    service.client = mock_client

    result = service.generate_response("Hello")

    assert result["detected_language"] == "unknown"


@patch("app.services.llm_service.Groq")
def test_language_preference(mock_groq, service):
    """Spanish language preference should be included in the prompt."""

    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(
            message=MagicMock(
                content=(
                    '{"answer": "Hola!", '
                    '"detected_language": "es"}'
                ),
                tool_calls=None,
            )
        )
    ]

    service.client = mock_client

    service.generate_response("Hola", "es")

    call_args = mock_client.chat.completions.create.call_args

    system_message = call_args.kwargs["messages"][0]["content"]

    assert "natural Spanish" in system_message

    # Tool calling must not be combined with JSON response_format.
    assert "response_format" not in call_args.kwargs

    # The registered tools must still be available.
    assert call_args.kwargs["tools"] == service.TOOL_DEFINITIONS

    assert call_args.kwargs["tool_choice"] == "auto"


@patch("app.services.llm_service.Groq")
def test_uk_english_language_preference(mock_groq, service):
    """The system should follow British English preferences."""

    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(
            message=MagicMock(
                content=(
                    '{"answer": "Your connection is slow.", '
                    '"detected_language": "en-US"}'
                ),
                tool_calls=None,
            )
        )
    ]

    service.client = mock_client

    service.generate_response(
        "My internet connection is slow.",
        "en-GB",
    )

    call_args = mock_client.chat.completions.create.call_args
    system_message = call_args.kwargs["messages"][0]["content"]

    assert "British English spelling and expressions" in system_message


@patch("app.services.llm_service.Groq")
def test_us_english_language_preference(mock_groq, service):
    """The system should follow American English preferences."""

    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(
            message=MagicMock(
                content=(
                    '{"answer": "Your connection is slow.", '
                    '"detected_language": "en-US"}'
                ),
                tool_calls=None,
            )
        )
    ]

    service.client = mock_client

    service.generate_response(
        "My internet connection is slow.",
        "en-US",
    )

    call_args = mock_client.chat.completions.create.call_args
    system_message = call_args.kwargs["messages"][0]["content"]

    assert "American English spelling and expressions" in system_message


@patch("app.services.llm_service.Groq")
def test_groq_request_configuration(mock_groq, service):
    """Verify the Groq request uses tools without JSON response_format."""

    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.return_value.choices = [
        MagicMock(
            message=MagicMock(
                content=(
                    '{"answer": "Hello!", '
                    '"detected_language": "en-US"}'
                ),
                tool_calls=None,
            )
        )
    ]

    service.client = mock_client
    service.generate_response("Hello")

    request_args = mock_client.chat.completions.create.call_args.kwargs

    assert request_args["model"] == service.model
    assert request_args["tools"] == service.TOOL_DEFINITIONS
    assert request_args["tool_choice"] == "auto"
    assert request_args["parallel_tool_calls"] is False
    assert request_args["temperature"] == 0.2
    assert request_args["max_completion_tokens"] == 1024
    assert "response_format" not in request_args
