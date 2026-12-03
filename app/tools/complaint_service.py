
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
    # Input Validation
    # --------------------------------------------------------

    if not all(
        isinstance(value, str)
        for value in (phone_number, category, description)
    ):
        return {
            "success": False,
            "error": "Complaint details must be valid text values.",
        }

    phone_number = phone_number.strip()
    category = category.strip().lower()
    description = description.strip()

    if not phone_number:
        return {
            "success": False,
            "error": "Phone number is required.",
        }

    if category not in ALLOWED_CATEGORIES:
        return {
            "success": False,
            "error": (
                "Invalid category. Choose network, internet, "
                "billing, payment, sim, or other."
            ),
        }

    if not description:
        return {
            "success": False,
            "error": "Complaint description is required.",
        }

    if len(description) > 1000:
        return {
            "success": False,
            "error": "Complaint description cannot exceed 1000 characters.",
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
        # The caller can commit or rollback the complete transaction.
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
