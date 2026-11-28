
from typing import Any


# Demo telecom customer database.
# This is mock data, not connected to a real telecom operator.
CUSTOMER_DATA = {
    "01710000001": {
        "customer_name": "Demo Customer",
        "total_data_gb": 20.0,
        "used_data_gb": 12.5,
    },
    "01710000002": {
        "customer_name": "Test Customer",
        "total_data_gb": 10.0,
        "used_data_gb": 4.25,
    },
}


def check_data_balance(phone_number: str) -> dict[str, Any]:
    """Check a demo customer's mobile internet data balance."""

    # Validate input type before using string methods.
    if not isinstance(phone_number, str):
        return {
            "success": False,
            "error": "Phone number must be a string.",
        }

    phone_number = phone_number.strip()

    if not phone_number:
        return {
            "success": False,
            "error": "Phone number is required.",
        }

    customer = CUSTOMER_DATA.get(phone_number)

    if customer is None:
        return {
            "success": False,
            "error": "Customer account not found in demo database.",
        }

    total_data = customer["total_data_gb"]
    used_data = customer["used_data_gb"]

    # Protect against invalid demo database values.
    if (
        isinstance(total_data, bool)
        or isinstance(used_data, bool)
        or not isinstance(total_data, (int, float))
        or not isinstance(used_data, (int, float))
        or total_data <= 0
        or used_data < 0
        or used_data > total_data
    ):
        return {
            "success": False,
            "error": "Customer data information is invalid.",
        }

    remaining_data = round(total_data - used_data, 2)

    return {
        "success": True,
        "customer_name": customer["customer_name"],
        "phone_number": phone_number,
        "total_data_gb": total_data,
        "used_data_gb": used_data,
        "remaining_data_gb": remaining_data,
        "usage_percentage": round(
            (used_data / total_data) * 100, 2
        ),
        "data_source": "mock_database",
    }
