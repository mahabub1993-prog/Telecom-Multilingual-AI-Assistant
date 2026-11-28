
import math
from typing import Any


# Demo telecom package catalog.
# These are fictional packages for testing purposes.
PACKAGE_CATALOG = [
    {
        "package_id": "PKG001",
        "package_name": "Daily Internet Pack",
        "data_gb": 1,
        "validity_days": 1,
        "price": 20.0,
        "currency": "BDT",
        "category": "daily",
    },
    {
        "package_id": "PKG002",
        "package_name": "Weekly Internet Pack",
        "data_gb": 5,
        "validity_days": 7,
        "price": 99.0,
        "currency": "BDT",
        "category": "weekly",
    },
    {
        "package_id": "PKG003",
        "package_name": "Monthly Internet Pack",
        "data_gb": 20,
        "validity_days": 30,
        "price": 299.0,
        "currency": "BDT",
        "category": "monthly",
    },
    {
        "package_id": "PKG004",
        "package_name": "Monthly Heavy User Pack",
        "data_gb": 50,
        "validity_days": 30,
        "price": 599.0,
        "currency": "BDT",
        "category": "monthly",
    },
]


def get_available_packages(
    category: str = "all",
    max_price: float | None = None,
) -> dict[str, Any]:
    """Return available demo internet packages."""

    if not isinstance(category, str):
        return {
            "success": False,
            "error": "Category must be a string.",
        }

    category = category.strip().lower()

    allowed_categories = {"all", "daily", "weekly", "monthly"}

    if category not in allowed_categories:
        return {
            "success": False,
            "error": "Invalid category. Choose all, daily, weekly, or monthly.",
        }

    if max_price is not None:
        if (
            isinstance(max_price, bool)
            or not isinstance(max_price, (int, float))
            or not math.isfinite(max_price)
        ):
            return {
                "success": False,
                "error": "Maximum price must be a valid finite number.",
            }

        if max_price < 0:
            return {
                "success": False,
                "error": "Maximum price cannot be negative.",
            }

    packages = PACKAGE_CATALOG.copy()

    if category != "all":
        packages = [
            package
            for package in packages
            if package["category"] == category
        ]

    if max_price is not None:
        packages = [
            package
            for package in packages
            if package["price"] <= max_price
        ]

    return {
        "success": True,
        "category": category,
        "total_packages": len(packages),
        "packages": packages,
        "currency": "BDT",
        "data_source": "mock_database",
    }
