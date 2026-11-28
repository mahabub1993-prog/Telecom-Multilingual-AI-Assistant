
import json
import logging
import re

from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path


# Project directories
BASE_DIR = Path(__file__).resolve().parents[2]
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "assistant.log"


class SensitiveDataRedactor:
    """Mask common sensitive information before logging."""

    PATTERNS = [
        # API keys and authorization tokens
        (
            re.compile(
                r"(?i)\b(api[_-]?key|access[_-]?token|"
                r"secret[_-]?key|authorization)\b"
                r"(\s*[:=]\s*|\s+)([^\s,;]+)"
            ),
            r"\1\2[REDACTED]",
        ),

        # Passwords, OTPs and PINs
        (
            re.compile(
                r"(?i)\b(password|passwd|otp|pin)\b"
                r"(\s*[:=]\s*|\s+)([^\s,;]+)"
            ),
            r"\1\2[REDACTED]",
        ),

        # Email addresses
        (
            re.compile(
                r"\b[A-Za-z0-9._%+-]+"
                r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
            ),
            "[REDACTED_EMAIL]",
        ),

        # International or local phone-like numbers
        (
            re.compile(
                r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"
            ),
            "[REDACTED_PHONE]",
        ),
    ]

    @classmethod
    def redact(cls, value):
        """Redact sensitive patterns from text."""

        if not isinstance(value, str):
            return value

        for pattern, replacement in cls.PATTERNS:
            value = pattern.sub(replacement, value)

        return value


class JSONFormatter(logging.Formatter):
    """Format log records as structured, redacted JSON."""

    def format(self, record):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": SensitiveDataRedactor.redact(
                record.getMessage()
            ),
        }

        # Request tracking
        request_id = getattr(record, "request_id", None)

        if isinstance(request_id, str) and request_id:
            log_data["request_id"] = request_id

        # Allowlisted Groq diagnostic metadata only
        groq_error_type = getattr(
            record,
            "groq_error_type",
            None,
        )

        if (
            isinstance(groq_error_type, str)
            and groq_error_type.isidentifier()
        ):
            log_data["groq_error_type"] = groq_error_type[:100]

        groq_status_code = getattr(
            record,
            "groq_status_code",
            None,
        )

        if (
            isinstance(groq_status_code, int)
            and not isinstance(groq_status_code, bool)
        ):
            log_data["groq_status_code"] = groq_status_code

        # Exception details are redacted before logging
        if record.exc_info:
            exception_text = self.formatException(
                record.exc_info
            )

            log_data["exception"] = (
                SensitiveDataRedactor.redact(exception_text)
            )

        return json.dumps(
            log_data,
            ensure_ascii=False,
        )


def setup_logging():
    """Configure application-wide logging."""

    LOG_DIR.mkdir(parents=True, exist_ok=True)

    app_logger = logging.getLogger("telecom_ai")
    app_logger.setLevel(logging.INFO)
    app_logger.propagate = False

    # Avoid duplicate handlers
    if app_logger.handlers:
        return app_logger

    formatter = JSONFormatter()

    # Console logging
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # Rotating file logging
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    app_logger.addHandler(console_handler)
    app_logger.addHandler(file_handler)

    return app_logger


# Reusable application logger
logger = setup_logging()
