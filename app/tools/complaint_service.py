
import re
from uuid import uuid4

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.logging_config import logger
from app.models import Complaint


ALLOWED_CATEGORIES = {
    "network",
    "internet",
    "billing",
    "payment",
    "sim",
    "other",
}

MAX_DESCRIPTION_LENGTH = 1000

BANGLADESH_PHONE_PATTERN = re.compile(r"^01[3-9][0-9]{8}$")


def _normalize_phone_number(phone_number: str) -> str:
    """
    Normalize Bangladesh phone numbers into 01XXXXXXXXX format.
    """

    normalized = phone_number.strip().replace(" ", "").replace("-", "")

    if normalized.startswith("+880"):
        normalized = "0" + normalized[4:]
    elif normalized.startswith("880"):
        normalized = "0" + normalized[3:]

    return normalized


def create_complaint(
    phone_number: str,
    category: str,
    description: str,
    db: Session,
) -> dict:
    """
    Create a complaint inside the caller-managed transaction.

    This function does not commit or rollback the transaction.
    The API layer is responsible for transaction management.
    """

    # --------------------------------------------------------
    # Input Type Validation
    # --------------------------------------------------------

    if not all(
        isinstance(value, str)
        for value in (phone_number, category, description)
    ):
        return {
            "success": False,
            "error": "Complaint details must be valid text values.",
        }

    # --------------------------------------------------------
    # Input Normalization
    # --------------------------------------------------------

    phone_number = _normalize_phone_number(phone_number)
    category = category.strip().lower()
    description = description.strip()

    # --------------------------------------------------------
    # Phone Number Validation
    # --------------------------------------------------------

    if not phone_number:
        return {
            "success": False,
            "error": "Phone number is required.",
        }

    if not BANGLADESH_PHONE_PATTERN.fullmatch(phone_number):
        return {
            "success": False,
            "error": (
                "Invalid Bangladesh phone number. "
                "Please provide a valid 11-digit mobile number."
            ),
        }

    # --------------------------------------------------------
    # Category Validation
    # --------------------------------------------------------

    if category not in ALLOWED_CATEGORIES:
        return {
            "success": False,
            "error": (
                "Invalid category. Choose network, internet, "
                "billing, payment, sim, or other."
            ),
        }

    # --------------------------------------------------------
    # Description Validation
    # --------------------------------------------------------

    if not description:
        return {
            "success": False,
            "error": "Complaint description is required.",
        }

    if len(description) > MAX_DESCRIPTION_LENGTH:
        return {
            "success": False,
            "error": (
                "Complaint description cannot exceed "
                f"{MAX_DESCRIPTION_LENGTH} characters."
            ),
        }

    # --------------------------------------------------------
    # Database Persistence
    # --------------------------------------------------------

    complaint = Complaint(
        reference_id=f"COMP-{uuid4().hex[:8].upper()}",
        phone_number=phone_number,
        category=category,
        description=description,
        status="submitted",
    )

    try:
        db.add(complaint)

        # Flush sends the INSERT to the database without committing.
        # The caller manages the complete transaction.
        db.flush()

        return {
            "success": True,
            "message": "Complaint submitted successfully.",
            "complaint": complaint.to_dict(),
            "data_source": "database",
        }

    except SQLAlchemyError:
        logger.exception(
            "Database error occurred while preparing complaint."
        )

        return {
            "success": False,
            "error": "Unable to save complaint. Please try again later.",
        }
