
import pytest

from sqlalchemy import select

from app.models import Complaint
from app.tools.data_balance import check_data_balance
from app.tools.account_balance import check_account_balance
from app.tools.package_service import get_available_packages
from app.tools.network_service import check_network_status
from app.tools.complaint_service import create_complaint
from app.tools import (
    TOOL_REGISTRY,
    execute_tool,
    get_available_tool_names,
)


# ============================================================
# 1. Data Balance Tests
# ============================================================

def test_data_balance_success():
    result = check_data_balance("01710000001")

    assert result["success"] is True
    assert result["remaining_data_gb"] == 7.5
    assert result["usage_percentage"] == 62.5


def test_data_balance_unknown_customer():
    result = check_data_balance("01999999999")

    assert result["success"] is False


def test_data_balance_empty_number():
    result = check_data_balance("")

    assert result["success"] is False


@pytest.mark.parametrize("phone_number", [None, 123, True, False])
def test_data_balance_rejects_invalid_phone_type(phone_number):
    result = check_data_balance(phone_number)

    assert result["success"] is False


# ============================================================
# 2. Account Balance Tests
# ============================================================

def test_account_balance_success():
    result = check_account_balance("01710000001")

    assert result["success"] is True
    assert result["account_balance"] == 125.50
    assert result["currency"] == "BDT"


def test_account_balance_unknown_customer():
    result = check_account_balance("01999999999")

    assert result["success"] is False


def test_account_balance_empty_number():
    result = check_account_balance("")

    assert result["success"] is False


@pytest.mark.parametrize("phone_number", [None, 123, True, False])
def test_account_balance_rejects_invalid_phone_type(phone_number):
    result = check_account_balance(phone_number)

    assert result["success"] is False


# ============================================================
# 3. Package Service Tests
# ============================================================

def test_all_packages():
    result = get_available_packages()

    assert result["success"] is True
    assert result["total_packages"] == 4


def test_monthly_packages():
    result = get_available_packages(category="monthly")

    assert result["success"] is True
    assert result["total_packages"] == 2


def test_package_price_filter():
    result = get_available_packages(max_price=100)

    assert result["success"] is True
    assert result["total_packages"] == 2


def test_invalid_package_category():
    result = get_available_packages(category="yearly")

    assert result["success"] is False


def test_negative_package_price():
    result = get_available_packages(max_price=-10)

    assert result["success"] is False


@pytest.mark.parametrize("category", [None, 123, True, False])
def test_package_service_rejects_invalid_category_type(category):
    result = get_available_packages(category=category)

    assert result["success"] is False


@pytest.mark.parametrize(
    "max_price",
    [True, False, "100", float("nan"), float("inf"), -float("inf")],
)
def test_package_service_rejects_invalid_price_type_or_value(max_price):
    result = get_available_packages(max_price=max_price)

    assert result["success"] is False


def test_package_service_accepts_zero_price():
    result = get_available_packages(max_price=0)

    assert result["success"] is True
    assert result["total_packages"] == 0


# ============================================================
# 4. Network Service Tests
# ============================================================

def test_operational_network():
    result = check_network_status("01710000001")

    assert result["success"] is True
    assert result["network_status"] == "operational"
    assert result["signal_strength"] == 85


def test_degraded_network():
    result = check_network_status("01710000002")

    assert result["success"] is True
    assert result["network_status"] == "degraded"


def test_unknown_network_customer():
    result = check_network_status("01999999999")

    assert result["success"] is False


def test_empty_network_number():
    result = check_network_status("")

    assert result["success"] is False


@pytest.mark.parametrize("phone_number", [None, 123, True, False])
def test_network_service_rejects_invalid_phone_type(phone_number):
    result = check_network_status(phone_number)

    assert result["success"] is False


# ============================================================
# 5. Internal Complaint Service Tests
# Complaint creation is handled by the application API,
# not by the AI-accessible tool registry.
#
# The service prepares the database transaction.
# The caller is responsible for commit or rollback.
# ============================================================

def test_internal_complaint_service_success(db_session):
    result = create_complaint(
        "01710000001",
        "network",
        "Frequent call drops",
        db=db_session,
    )

    assert result["success"] is True
    assert result["complaint"]["status"] == "submitted"
    assert result["complaint"]["reference_id"].startswith("COMP-")
    assert result["data_source"] == "database"

    # The service must not commit automatically.
    db_session.commit()

    saved_complaint = db_session.scalars(
        select(Complaint)
    ).first()

    assert saved_complaint is not None
    assert saved_complaint.phone_number == "01710000001"
    assert saved_complaint.category == "network"
    assert saved_complaint.description == "Frequent call drops"


def test_invalid_complaint_category(db_session):
    result = create_complaint(
        "01710000001",
        "electricity",
        "Service problem",
        db=db_session,
    )

    assert result["success"] is False


def test_empty_complaint_description(db_session):
    result = create_complaint(
        "01710000001",
        "billing",
        "",
        db=db_session,
    )

    assert result["success"] is False


def test_empty_complaint_phone(db_session):
    result = create_complaint(
        "",
        "network",
        "Call dropping",
        db=db_session,
    )

    assert result["success"] is False


def test_complaint_description_too_long(db_session):
    result = create_complaint(
        "01710000001",
        "network",
        "A" * 1001,
        db=db_session,
    )

    assert result["success"] is False


def test_complaint_service_rejects_non_string_values(db_session):
    result = create_complaint(
        1710000001,
        "network",
        "Call dropping",
        db=db_session,
    )

    assert result["success"] is False


# ============================================================
# 6. AI Tool Registry Security Tests
# ============================================================

def test_registry_contains_only_read_only_telecom_tools():
    expected_tools = {
        "check_data_balance",
        "check_account_balance",
        "get_available_packages",
        "check_network_status",
    }

    assert set(get_available_tool_names()) == expected_tools
    assert set(TOOL_REGISTRY.keys()) == expected_tools


def test_registry_does_not_expose_complaint_submission():
    assert "create_complaint" not in TOOL_REGISTRY
    assert "create_complaint" not in get_available_tool_names()


def test_registry_blocks_complaint_submission():
    result = execute_tool(
        "create_complaint",
        {
            "phone_number": "01710000001",
            "category": "network",
            "description": "Frequent call drops",
        },
    )

    assert result["success"] is False


def test_registry_blocks_model_authorization_argument():
    result = execute_tool(
        "create_complaint",
        {
            "phone_number": "01710000001",
            "category": "network",
            "description": "Frequent call drops",
            "authorized": True,
        },
    )

    assert result["success"] is False


def test_registry_rejects_invalid_tool_arguments():
    result = execute_tool(
        "check_data_balance",
        [],
    )

    assert result["success"] is False


def test_registry_rejects_empty_tool_name():
    result = execute_tool(
        "",
        {},
    )

    assert result["success"] is False


def test_registry_rejects_unknown_tool():
    result = execute_tool(
        "unknown_tool",
        {},
    )

    assert result["success"] is False


@pytest.mark.parametrize(
    "arguments",
    [
        {"phone_number": None},
        {"phone_number": 1710000001},
        {"phone_number": True},
        {
            "phone_number": "01710000001",
            "unauthorized": True,
        },
    ],
)
def test_registry_rejects_invalid_data_balance_arguments(arguments):
    result = execute_tool("check_data_balance", arguments)

    assert result["success"] is False


@pytest.mark.parametrize(
    "arguments",
    [
        {"phone_number": None},
        {"phone_number": 1710000001},
        {"phone_number": True},
        {
            "phone_number": "01710000001",
            "authorized": True,
        },
    ],
)
def test_registry_rejects_invalid_account_balance_arguments(arguments):
    result = execute_tool("check_account_balance", arguments)

    assert result["success"] is False


@pytest.mark.parametrize(
    "arguments",
    [
        {"category": None},
        {"category": 123},
        {"max_price": True},
        {"max_price": float("nan")},
        {"max_price": float("inf")},
        {"max_price": "100"},
        {"category": "monthly", "unauthorized": True},
    ],
)
def test_registry_rejects_invalid_package_arguments(arguments):
    result = execute_tool("get_available_packages", arguments)

    assert result["success"] is False


@pytest.mark.parametrize(
    "arguments",
    [
        {"phone_number": None},
        {"phone_number": 1710000001},
        {"phone_number": True},
        {
            "phone_number": "01710000001",
            "admin": True,
        },
    ],
)
def test_registry_rejects_invalid_network_arguments(arguments):
    result = execute_tool("check_network_status", arguments)

    assert result["success"] is False


def test_registry_accepts_valid_data_balance_arguments():
    result = execute_tool(
        "check_data_balance",
        {"phone_number": "01710000001"},
    )

    assert result["success"] is True


def test_registry_accepts_valid_package_arguments():
    result = execute_tool(
        "get_available_packages",
        {"category": "monthly", "max_price": 500},
    )

    assert result["success"] is True
    assert result["total_packages"] == 1
