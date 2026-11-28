
import math
from typing import Any, Callable

from app.tools.account_balance import check_account_balance
from app.tools.data_balance import check_data_balance
from app.tools.network_service import check_network_status
from app.tools.package_service import get_available_packages


# Central registry of AI-accessible telecom tools.
# Complaint submission is deliberately excluded.
TOOL_REGISTRY: dict[str, Callable[..., dict[str, Any]]] = {
    "check_data_balance": check_data_balance,
    "check_account_balance": check_account_balance,
    "get_available_packages": get_available_packages,
    "check_network_status": check_network_status,
}


# Explicit argument allowlist for each AI-accessible tool.
TOOL_ARGUMENTS = {
    "check_data_balance": {"phone_number"},
    "check_account_balance": {"phone_number"},
    "get_available_packages": {"category", "max_price"},
    "check_network_status": {"phone_number"},
}


def get_available_tool_names() -> list[str]:
    """Return the names of all registered telecom tools."""
    return list(TOOL_REGISTRY.keys())


def _validate_arguments(
    tool_name: str,
    arguments: dict[str, Any],
) -> bool:
    """Validate argument names and basic value types."""

    allowed_arguments = TOOL_ARGUMENTS[tool_name]

    if not set(arguments).issubset(allowed_arguments):
        return False

    if tool_name in {
        "check_data_balance",
        "check_account_balance",
        "check_network_status",
    }:
        phone_number = arguments.get("phone_number")

        return (
            isinstance(phone_number, str)
            and bool(phone_number.strip())
        )

    if tool_name == "get_available_packages":
        category = arguments.get("category")
        max_price = arguments.get("max_price")

        if category is not None and not isinstance(category, str):
            return False

        if max_price is not None:
            if (
                isinstance(max_price, bool)
                or not isinstance(max_price, (int, float))
                or not math.isfinite(max_price)
                or max_price < 0
            ):
                return False

    return True


def execute_tool(
    tool_name: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    """Validate and execute an approved read-only telecom tool."""

    if not isinstance(tool_name, str) or not tool_name.strip():
        return {
            "success": False,
            "error": "Tool name must be a non-empty string.",
        }

    if not isinstance(arguments, dict):
        return {
            "success": False,
            "error": "Tool arguments must be a dictionary.",
        }

    tool = TOOL_REGISTRY.get(tool_name)

    if tool is None:
        return {
            "success": False,
            "error": "Requested tool is not available.",
        }

    if not _validate_arguments(tool_name, arguments):
        return {
            "success": False,
            "error": "Invalid arguments supplied for this tool.",
        }

    try:
        result = tool(**arguments)

    except Exception:
        # Do not expose internal exception details to the caller.
        return {
            "success": False,
            "error": "Tool execution failed.",
        }

    if not isinstance(result, dict):
        return {
            "success": False,
            "error": "Tool returned an invalid result.",
        }

    return result


__all__ = [
    "TOOL_REGISTRY",
    "TOOL_ARGUMENTS",
    "get_available_tool_names",
    "execute_tool",
    "check_data_balance",
    "check_account_balance",
    "get_available_packages",
    "check_network_status",
]
