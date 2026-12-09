
import json
from unittest.mock import MagicMock, patch

import pytest

from app.services.llm_service import LLMService


@pytest.fixture
def service():
    """Create an LLM service instance for testing."""
    with patch("app.services.llm_service.Groq"):
        instance = LLMService()
        return instance


def make_response(content=None, tool_calls=None):
    """Create a mock Groq completion response."""
    response = MagicMock()

    message = MagicMock()
    message.content = content
    message.tool_calls = tool_calls

    response.choices = [MagicMock(message=message)]

    return response


def test_empty_question(service):
    with pytest.raises(ValueError, match="cannot be empty"):
        service.generate_response("")


def test_whitespace_question(service):
    with pytest.raises(ValueError, match="cannot be empty"):
        service.generate_response("   ")


def test_unsupported_language(service):
    with pytest.raises(ValueError, match="Unsupported language"):
        service.generate_response(
            "Hello",
            preferred_language="unsupported",
        )


@patch("app.services.llm_service.Groq")
def test_successful_response(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    expected_response = {
        "answer": "Your balance is 5 GB.",
        "detected_language": "en-US",
    }

    response_json = json.dumps(expected_response)

    mock_client.chat.completions.create.side_effect = [
        make_response(content=response_json),
        make_response(content=response_json),
    ]

    service.client = mock_client

    result = service.generate_response("Check my data balance.")

    assert result["answer"] == "Your balance is 5 GB."
    assert result["detected_language"] == "en-US"

    calls = mock_client.chat.completions.create.call_args_list

    assert len(calls) == 2

    first_request = calls[0].kwargs
    final_request = calls[1].kwargs

    assert "tools" in first_request
    assert "response_format" not in first_request

    assert "tools" not in final_request
    assert final_request["response_format"] == {
        "type": "json_schema",
        "json_schema": {
            "name": "telecom_support_response",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "answer": {
                        "type": "string"
                    },
                    "detected_language": {
                        "type": "string",
                        "enum": [
                            "bn-BD",
                            "en-US",
                            "en-GB",
                            "hi-IN",
                            "ar",
                            "zh-CN",
                            "ja-JP",
                            "es",
                            "unknown"
                        ]
                    }
                },
                "required": [
                    "answer",
                    "detected_language"
                ],
                "additionalProperties": False
            }
        }
    }


@patch("app.services.llm_service.Groq")
def test_empty_ai_response(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.side_effect = [
        make_response(content=None),
        make_response(content=None),
    ]

    service.client = mock_client

    with pytest.raises(RuntimeError):
        service.generate_response("Hello")


@patch("app.services.llm_service.Groq")
def test_invalid_json_response(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    mock_client.chat.completions.create.side_effect = [
        make_response(content="Invalid JSON"),
        make_response(content="Invalid JSON"),
    ]

    service.client = mock_client

    with pytest.raises(RuntimeError):
        service.generate_response("Hello")


def test_unknown_detected_language(service):
    with pytest.raises(RuntimeError):
        service._parse_final_response(
            json.dumps({
                "answer": "Hello",
                "detected_language": "unknown",
            })
        )


@patch("app.services.llm_service.Groq")
def test_language_preference(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    response_data = {
        "answer": "Hola, Â¿en quÃ© puedo ayudarte?",
        "detected_language": "es",
    }

    response_json = json.dumps(response_data)

    mock_client.chat.completions.create.side_effect = [
        make_response(content=response_json),
        make_response(content=response_json),
    ]

    service.client = mock_client

    result = service.generate_response(
        "Hello",
        preferred_language="es",
    )

    assert result["detected_language"] == "es"

    calls = mock_client.chat.completions.create.call_args_list

    first_request = calls[0].kwargs
    final_request = calls[1].kwargs

    system_message = first_request["messages"][0]["content"]

    assert "LANGUAGE PREFERENCE" in system_message
    assert "tools" in first_request
    assert "tools" not in final_request
    assert "response_format" in final_request


@pytest.mark.parametrize(
    "language",
    ["en-GB", "en-US"],
)
@patch("app.services.llm_service.Groq")
def test_english_language_preferences(
    mock_groq,
    service,
    language,
):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    response_data = {
        "answer": "How can I help you?",
        "detected_language": language,
    }

    response_json = json.dumps(response_data)

    mock_client.chat.completions.create.side_effect = [
        make_response(content=response_json),
        make_response(content=response_json),
    ]

    service.client = mock_client

    result = service.generate_response(
        "Hello",
        preferred_language=language,
    )

    assert result["detected_language"] == language

    first_request = (
        mock_client.chat.completions.create.call_args_list[0].kwargs
    )

    system_message = first_request["messages"][0]["content"]

    assert "LANGUAGE PREFERENCE" in system_message


@patch("app.services.llm_service.Groq")
def test_groq_request_configuration(mock_groq, service):
    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    response_data = {
        "answer": "Test response",
        "detected_language": "en-US",
    }

    response_json = json.dumps(response_data)

    mock_client.chat.completions.create.side_effect = [
        make_response(content=response_json),
        make_response(content=response_json),
    ]

    service.client = mock_client

    service.generate_response("Test question")

    calls = mock_client.chat.completions.create.call_args_list

    assert len(calls) == 2

    tool_request = calls[0].kwargs
    final_request = calls[1].kwargs

    # Tool-enabled request.
    assert "tools" in tool_request
    assert tool_request["tool_choice"] == "auto"
    assert tool_request["parallel_tool_calls"] is False
    assert "response_format" not in tool_request

    # JSON-only final request.
    assert "tools" not in final_request
    assert final_request["response_format"] == {
        "type": "json_schema",
        "json_schema": {
            "name": "telecom_support_response",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "answer": {
                        "type": "string"
                    },
                    "detected_language": {
                        "type": "string",
                        "enum": [
                            "bn-BD",
                            "en-US",
                            "en-GB",
                            "hi-IN",
                            "ar",
                            "zh-CN",
                            "ja-JP",
                            "es",
                            "unknown"
                        ]
                    }
                },
                "required": [
                    "answer",
                    "detected_language"
                ],
                "additionalProperties": False
            }
        }
    }


@patch("app.services.llm_service.Groq")
@patch("app.services.llm_service.execute_tool")
def test_tool_call_flow(
    mock_execute_tool,
    mock_groq,
    service,
):
    """Verify tool execution followed by JSON-only final response."""

    mock_client = MagicMock()
    mock_groq.return_value = mock_client

    # Configure tool-call mock explicitly.
    tool_call = MagicMock()
    tool_call.id = "call_123"

    tool_call.function = MagicMock()
    tool_call.function.name = "check_data_balance"
    tool_call.function.arguments = json.dumps({
        "phone_number": "01700000000"
    })

    mock_execute_tool.return_value = {
        "success": True,
        "data_source": "mock_database",
        "remaining_data": "5 GB",
    }

    final_response = {
        "answer": "You have 5 GB remaining.",
        "detected_language": "en-US",
    }

    mock_client.chat.completions.create.side_effect = [
        # Request 1: model requests tool execution.
        make_response(
            content=None,
            tool_calls=[tool_call],
        ),

        # Request 2: model receives tool result.
        make_response(
            content="Tool result received.",
            tool_calls=None,
        ),

        # Request 3: JSON-only final answer.
        make_response(
            content=json.dumps(final_response),
            tool_calls=None,
        ),
    ]

    service.client = mock_client

    result = service.generate_response(
        "Check my data balance for 01700000000."
    )

    # Verify final response.
    assert result["answer"] == "You have 5 GB remaining."
    assert result["detected_language"] == "en-US"

    # Verify tool executed exactly once.
    mock_execute_tool.assert_called_once()

    execute_call = mock_execute_tool.call_args

    # Support both positional and keyword arguments.
    called_arguments = (
        list(execute_call.args)
        + list(execute_call.kwargs.values())
    )

    assert any(
        value == "check_data_balance"
        for value in called_arguments
    )

    assert any(
        "01700000000" in str(value)
        for value in called_arguments
    )

    # Verify three separate Groq requests.
    calls = mock_client.chat.completions.create.call_args_list

    assert len(calls) == 3

    first_request = calls[0].kwargs
    second_request = calls[1].kwargs
    final_request = calls[2].kwargs

    # First request: tools enabled, JSON mode disabled.
    assert "tools" in first_request
    assert "response_format" not in first_request

    # Second request: tools enabled, JSON mode disabled.
    assert "tools" in second_request
    assert "response_format" not in second_request

    # Final request: JSON mode enabled, tools disabled.
    assert "tools" not in final_request
    assert final_request["response_format"] == {
        "type": "json_schema",
        "json_schema": {
            "name": "telecom_support_response",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "answer": {
                        "type": "string"
                    },
                    "detected_language": {
                        "type": "string",
                        "enum": [
                            "bn-BD",
                            "en-US",
                            "en-GB",
                            "hi-IN",
                            "ar",
                            "zh-CN",
                            "ja-JP",
                            "es",
                            "unknown"
                        ]
                    }
                },
                "required": [
                    "answer",
                    "detected_language"
                ],
                "additionalProperties": False
            }
        }
    }

