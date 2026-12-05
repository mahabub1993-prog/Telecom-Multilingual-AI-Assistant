
import hashlib
import re
import secrets

from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import ConfirmationToken
from app.tools.complaint_service import ALLOWED_CATEGORIES


TOKEN_EXPIRY_MINUTES = 5
MAX_DESCRIPTION_LENGTH = 1000

BANGLADESH_PHONE_PATTERN = re.compile(r"^01[3-9]\d{8}$")


def _hash_token(token: str) -> str:
    """Return the SHA-256 hash of a token."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _normalize_phone_number(phone_number: str) -> str:
    """
    Normalize supported Bangladesh mobile number formats.

    Accepted formats:
    01XXXXXXXXX
    8801XXXXXXXXX
    +8801XXXXXXXXX

    Returns the normalized 11-digit local number.
    """

    normalized = phone_number.strip().replace(" ", "").replace("-", "")

    if normalized.startswith("+880"):
        normalized = "0" + normalized[4:]
    elif normalized.startswith("880"):
        normalized = "0" + normalized[3:]

    return normalized


def _normalize_complaint_details(
    phone_number: str,
    category: str,
    description: str,
) -> dict[str, str]:
    """Normalize complaint details before binding them to a token."""

    return {
        "phone_number": _normalize_phone_number(phone_number),
        "category": category.strip().lower(),
        "description": description.strip(),
    }


def _validate_complaint_details(
    phone_number: str,
    category: str,
    description: str,
) -> dict[str, Any]:
    """Validate and normalize complaint details."""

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
        return {
            "success": False,
            "error": "Phone number is required.",
        }

    if not BANGLADESH_PHONE_PATTERN.fullmatch(
        details["phone_number"]
    ):
        return {
            "success": False,
            "error": (
                "Invalid Bangladesh mobile number. "
                "Use an 11-digit number starting with 013-019."
            ),
        }

    if details["category"] not in ALLOWED_CATEGORIES:
        return {
            "success": False,
            "error": (
                "Invalid category. Choose network, internet, "
                "billing, payment, sim, or other."
            ),
        }

    if not details["description"]:
        return {
            "success": False,
            "error": "Complaint description is required.",
        }

    if len(details["description"]) > MAX_DESCRIPTION_LENGTH:
        return {
            "success": False,
            "error": (
                f"Complaint description cannot exceed "
                f"{MAX_DESCRIPTION_LENGTH} characters."
            ),
        }

    return {
        "success": True,
        "details": details,
    }


def issue_confirmation_token(
    phone_number: str,
    category: str,
    description: str,
    db: Session,
) -> dict[str, Any]:
    """
    Issue a short-lived, single-use confirmation token.

    Only the SHA-256 hash is stored in the database.
    The caller controls the database transaction.
    """

    validation = _validate_complaint_details(
        phone_number,
        category,
        description,
    )

    if not validation["success"]:
        return validation

    details = validation["details"]

    token = secrets.token_urlsafe(32)
    token_hash = _hash_token(token)

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=TOKEN_EXPIRY_MINUTES)

    confirmation_record = ConfirmationToken(
        token_hash=token_hash,
        phone_number=details["phone_number"],
        category=details["category"],
        description=details["description"],
        issued_at=now,
        expires_at=expires_at,
    )

    db.add(confirmation_record)
    db.flush()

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
    db: Session,
) -> dict[str, Any]:
    """
    Atomically validate and consume a matching confirmation token.

    The conditional DELETE guarantees that a token can be consumed
    only once, including when multiple workers handle requests.

    The caller controls the database transaction so token consumption
    can be committed together with complaint creation.
    """

    if not isinstance(token, str) or not token.strip():
        return {
            "success": False,
            "error": "A valid confirmation token is required.",
        }

    validation = _validate_complaint_details(
        phone_number,
        category,
        description,
    )

    if not validation["success"]:
        return validation

    details = validation["details"]

    token_hash = _hash_token(token.strip())
    now = datetime.now(timezone.utc)

    statement = (
        delete(ConfirmationToken)
        .where(
            ConfirmationToken.token_hash == token_hash,
            ConfirmationToken.phone_number == details["phone_number"],
            ConfirmationToken.category == details["category"],
            ConfirmationToken.description == details["description"],
            ConfirmationToken.expires_at > now,
        )
    )

    result = db.execute(statement)

    if result.rowcount == 1:
        return {
            "success": True,
            "message": "Confirmation token verified and consumed.",
        }

    stored = db.execute(
        select(ConfirmationToken).where(
            ConfirmationToken.token_hash == token_hash
        )
    ).scalar_one_or_none()

    if stored is None:
        return {
            "success": False,
            "error": "Invalid or already used confirmation token.",
        }

    expires_at = stored.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if now >= expires_at:
        return {
            "success": False,
            "error": "Confirmation token has expired.",
        }

    if any(
        getattr(stored, key) != details[key]
        for key in ("phone_number", "category", "description")
    ):
        return {
            "success": False,
            "error": (
                "Complaint details do not match "
                "the confirmation token."
            ),
        }

    return {
        "success": False,
        "error": "Invalid or already used confirmation token.",
    }
