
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
        (
            re.compile(
                r"(?i)\b(api[_-]?key|access[_-]?token|"
                r"secret[_-]?key|authorization)\b"
                r"(\s*[:=]\s*|\s+)([^\s,;]+)"
            ),
            r"\1\2[REDACTED]",
        ),
        (
            re.compile(
                r"(?i)\b(password|passwd|otp|pin)\b"
                r"(\s*[:=]\s*|\s+)([^\s,;]+)"
            ),
            r"\1\2[REDACTED]",
        ),
        (
            re.compile(
                r"\b[A-Za-z0-9._%+-]+"
                r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
            ),
            "[REDACTED_EMAIL]",
        ),
        (
            re.compile(
                r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"
            ),
            "[REDACTED_PHONE]",
        ),
    ]

    @classmethod
    def redact(cls, value):
        if not isinstance(value, str):
            return value

        for pattern, replacement in cls.PATTERNS:
            value = pattern.sub(replacement, value)

        return value


class JSONFormatter(logging.Formatter):
    """Format structured logs with sensitive-data protection."""

    def format(self, record):
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": SensitiveDataRedactor.redact(
                record.getMessage()
            ),
        }

        request_id = getattr(record, "request_id", None)

        if isinstance(request_id, str) and request_id:
            log_data["request_id"] = request_id

        # Safe Groq diagnostic fields
        safe_fields = {
            "groq_error_type": 100,
            "groq_provider_type": 100,
            "groq_provider_code": 100,
            "groq_provider_message": 300,
        }

        for field, max_length in safe_fields.items():
            value = getattr(record, field, None)

            if isinstance(value, str):
                log_data[field] = SensitiveDataRedactor.redact(
                    value[:max_length]
                )

        status_code = getattr(
            record,
            "groq_status_code",
            None,
        )

        if (
            isinstance(status_code, int)
            and not isinstance(status_code, bool)
        ):
            log_data["groq_status_code"] = status_code

        # Safe RAG diagnostic fields
        knowledge_count = getattr(
            record,
            "knowledge_results_count",
            None,
        )

        if (
            isinstance(knowledge_count, int)
            and not isinstance(knowledge_count, bool)
        ):
            log_data["knowledge_results_count"] = knowledge_count

        retrieved_faqs = getattr(
            record,
            "retrieved_faqs",
            None,
        )

        if isinstance(retrieved_faqs, list):
            safe_faqs = []

            for item in retrieved_faqs[:3]:
                if not isinstance(item, dict):
                    continue

                safe_item = {}

                for field in ("faq_id", "category"):
                    value = item.get(field)

                    if isinstance(value, str):
                        safe_item[field] = (
                            SensitiveDataRedactor.redact(value[:100])
                        )

                distance = item.get("distance")

                if (
                    isinstance(distance, (int, float))
                    and not isinstance(distance, bool)
                ):
                    safe_item["distance"] = distance

                safe_faqs.append(safe_item)

            log_data["retrieved_faqs"] = safe_faqs

        if record.exc_info:
            exception_text = self.formatException(
                record.exc_info
            )
            log_data["exception"] = SensitiveDataRedactor.redact(
                exception_text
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

    if app_logger.handlers:
        return app_logger

    formatter = JSONFormatter()

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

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


logger = setup_logging()
