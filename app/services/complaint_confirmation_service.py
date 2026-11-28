
import hashlib
import secrets
import threading

from datetime import datetime, timedelta, timezone
from typing import Any

from app.tools.complaint_service import ALLOWED_CATEGORIES


TOKEN_EXPIRY_MINUTES = 5

# In-memory token storage.
# Only SHA-256 token hashes are stored.
# Tokens are lost when the application restarts.
_PENDING_TOKENS: dict[str, dict[str, Any]] = {}

# Protect token operations from concurrent requests.
_TOKEN_LOCK = threading.Lock()


def _hash_token(token: str) -> str:
    """Return the SHA-256 hash of a token."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _normalize_complaint_details(
    phone_number: str,
    category: str,
    description: str,
) -> dict[str, str]:
    """Normalize complaint details before binding them to a token."""

    return {
        "phone_number": phone_number.strip(),
        "category": category.strip().lower(),
        "description": description.strip(),
    }


def issue_confirmation_token(
    phone_number: str,
    category: str,
    description: str,
) -> dict[str, Any]:
    """Issue a short-lived, single-use complaint confirmation token."""

    if not all(
        isinstance(value, str)
        for value in (phone_number, category, description)
    ):
        return {
            "success": False,
            "error": "Complaint details must be valid text values.",
        }

    details = _normalize_complaint_details(
        phone_number,
        category,
        description,
    )

    if not details["phone_number"]:
        return {"success": False, "error": "Phone number is required."}

    if details["category"] not in ALLOWED_CATEGORIES:
        return {
            "success": False,
            "error": (
                "Invalid category. Choose network, internet, "
                "billing, payment, sim, or other."
            ),
        }

    if not details["description"]:
        return {"success": False, "error": "Complaint description is required."}

    if len(details["description"]) > 1000:
        return {
            "success": False,
            "error": "Complaint description cannot exceed 1000 characters.",
        }

    token = secrets.token_urlsafe(32)
    token_hash = _hash_token(token)

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=TOKEN_EXPIRY_MINUTES)

    with _TOKEN_LOCK:
        _PENDING_TOKENS[token_hash] = {
            **details,
            "issued_at": now,
            "expires_at": expires_at,
        }

    return {
        "success": True,
        "confirmation_token": token,
        "expires_at": expires_at.isoformat(),
        "expires_in_minutes": TOKEN_EXPIRY_MINUTES,
        "message": "Confirmation token issued successfully.",
    }


def consume_confirmation_token(
    token: str,
    phone_number: str,
    category: str,
    description: str,
) -> dict[str, Any]:
    """Validate and consume a matching confirmation token exactly once."""

    if not isinstance(token, str) or not token.strip():
        return {
            "success": False,
            "error": "A valid confirmation token is required.",
        }

    if not all(
        isinstance(value, str)
        for value in (phone_number, category, description)
    ):
        return {
            "success": False,
            "error": "Complaint details must be valid text values.",
        }

    details = _normalize_complaint_details(
        phone_number,
        category,
        description,
    )

    token_hash = _hash_token(token.strip())
    now = datetime.now(timezone.utc)

    with _TOKEN_LOCK:
        stored = _PENDING_TOKENS.get(token_hash)

        if stored is None:
            return {
                "success": False,
                "error": "Invalid or already used confirmation token.",
            }

        if now >= stored["expires_at"]:
            del _PENDING_TOKENS[token_hash]
            return {
                "success": False,
                "error": "Confirmation token has expired.",
            }

        if any(
            stored[key] != details[key]
            for key in ("phone_number", "category", "description")
        ):
            return {
                "success": False,
                "error": "Complaint details do not match the confirmation token.",
            }

        # Consume only after successful validation.
        del _PENDING_TOKENS[token_hash]

    return {
        "success": True,
        "message": "Confirmation token verified and consumed.",
    }
