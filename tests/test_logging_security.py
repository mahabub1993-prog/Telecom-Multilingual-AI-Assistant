
import json
import logging

from app.core.logging_config import (
    JSONFormatter,
    SensitiveDataRedactor,
)


def test_redacts_password_and_otp():
    text = "password=secret123 OTP=123456"

    result = SensitiveDataRedactor.redact(text)

    assert "secret123" not in result
    assert "123456" not in result
    assert "[REDACTED]" in result


def test_redacts_api_key():
    text = "api_key=private_api_key_123"

    result = SensitiveDataRedactor.redact(text)

    assert "private_api_key_123" not in result
    assert "[REDACTED]" in result


def test_redacts_email_address():
    text = "Customer email: customer@example.com"

    result = SensitiveDataRedactor.redact(text)

    assert "customer@example.com" not in result
    assert "[REDACTED_EMAIL]" in result


def test_redacts_phone_number():
    text = "Customer phone: +8801712345678"

    result = SensitiveDataRedactor.redact(text)

    assert "+8801712345678" not in result
    assert "[REDACTED_PHONE]" in result


def test_preserves_normal_text():
    text = "Internet connection is unstable."

    result = SensitiveDataRedactor.redact(text)

    assert result == text


def test_json_formatter_redacts_sensitive_data():
    formatter = JSONFormatter()

    record = logging.LogRecord(
        name="telecom_ai",
        level=logging.INFO,
        pathname="test.py",
        lineno=10,
        msg="Customer OTP=123456",
        args=(),
        exc_info=None,
    )

    formatted = formatter.format(record)
    data = json.loads(formatted)

    assert data["level"] == "INFO"
    assert "123456" not in formatted
    assert "[REDACTED]" in data["message"]


def test_redacts_sensitive_data_from_exception():
    formatter = JSONFormatter()

    try:
        raise ValueError(
            "Invalid customer OTP=123456"
        )
    except ValueError:
        import sys
        exc_info = sys.exc_info()

    record = logging.LogRecord(
        name="telecom_ai",
        level=logging.ERROR,
        pathname="test.py",
        lineno=20,
        msg="An error occurred",
        args=(),
        exc_info=exc_info,
    )

    formatted = formatter.format(record)
    data = json.loads(formatted)

    assert "123456" not in data["exception"]
    assert "[REDACTED]" in data["exception"]
