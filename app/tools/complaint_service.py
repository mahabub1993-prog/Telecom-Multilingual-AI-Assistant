
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


ALLOWED_CATEGORIES = {
    "network",
    "internet",
    "billing",
    "payment",
    "sim",
    "other",
}


# In-memory demo complaint storage.
# Complaints reset when the application restarts.
COMPLAINTS: list[dict[str, Any]] = []


def create_complaint(
    phone_number: str,
    category: str,
    description: str,
) -> dict[str, Any]:
    """
    Create a demo telecom customer complaint.

    This function is an internal service.
    The API layer must verify and consume a valid
    one-time confirmation token before calling it.
    """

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

    complaint = {
        "reference_id": f"COMP-{uuid4().hex[:8].upper()}",
        "phone_number": phone_number,
        "category": category,
        "description": description,
        "status": "submitted",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    COMPLAINTS.append(complaint)

    return {
        "success": True,
        "message": "Complaint submitted successfully.",
        "complaint": complaint,
        "data_source": "mock_database",
    }
