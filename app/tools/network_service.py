
from typing import Any


# Fictional network records for demonstration only.
# This is not connected to any live telecom network.
NETWORK_DATA = {
    "01710000001": {
        "network_status": "operational",
        "technology": "4G LTE",
        "signal_strength": 85,
        "signal_quality": "Excellent",
        "region": "Dhaka Demo Zone",
    },
    "01710000002": {
        "network_status": "degraded",
        "technology": "4G LTE",
        "signal_strength": 42,
        "signal_quality": "Fair",
        "region": "Chattogram Demo Zone",
    },
}


def check_network_status(phone_number: str) -> dict[str, Any]:
    """Check a customer's demo network status."""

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

    network = NETWORK_DATA.get(phone_number)

    if network is None:
        return {
            "success": False,
            "error": "Network information not found in demo database.",
        }

    signal_strength = network["signal_strength"]

    if (
        isinstance(signal_strength, bool)
        or not isinstance(signal_strength, int)
        or not 0 <= signal_strength <= 100
    ):
        return {
            "success": False,
            "error": "Network signal information is invalid.",
        }

    return {
        "success": True,
        "phone_number": phone_number,
        "network_status": network["network_status"],
        "technology": network["technology"],
        "signal_strength": signal_strength,
        "signal_quality": network["signal_quality"],
        "region": network["region"],
        "data_source": "mock_database",
    }
