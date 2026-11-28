
from typing import Any


# Demo telecom account database.
# Mock data only; no real operator connection.
ACCOUNT_DATA = {
    "01710000001": {
        "customer_name": "Demo Customer",
        "account_balance": 125.50,
        "currency": "BDT",
    },
    "01710000002": {
        "customer_name": "Test Customer",
        "account_balance": 75.25,
        "currency": "BDT",
    },
}


def check_account_balance(phone_number: str) -> dict[str, Any]:
    """Check a customer's demo mobile account balance."""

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

    customer = ACCOUNT_DATA.get(phone_number)

    if customer is None:
        return {
            "success": False,
            "error": "Customer account not found in demo database.",
        }

    balance = customer["account_balance"]

    if (
        isinstance(balance, bool)
        or not isinstance(balance, (int, float))
        or balance < 0
    ):
        return {
            "success": False,
            "error": "Customer account balance is invalid.",
        }

    return {
        "success": True,
        "customer_name": customer["customer_name"],
        "phone_number": phone_number,
        "account_balance": balance,
        "currency": customer["currency"],
        "data_source": "mock_database",
    }
