
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from main import app
from app.tools.complaint_service import COMPLAINTS
from app.services import complaint_confirmation_service as token_service


client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_complaints():
    """Keep complaint storage isolated between tests."""

    initial_count = len(COMPLAINTS)

    yield

    del COMPLAINTS[initial_count:]


def issue_token(
    phone_number="01710000001",
    category="network",
    description="Frequent call drops",
):
    return client.post(
        "/api/v1/complaints/confirmation",
        json={
            "phone_number": phone_number,
            "category": category,
            "description": description,
        },
    )


def submit_complaint(
    token,
    phone_number="01710000001",
    category="network",
    description="Frequent call drops",
):
    return client.post(
        "/api/v1/complaints/submit",
        json={
            "confirmation_token": token,
            "phone_number": phone_number,
            "category": category,
            "description": description,
        },
    )


def test_confirmation_token_issued_successfully():
    response = issue_token()

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["confirmation_token"]
    assert data["expires_in_minutes"] == 5


def test_confirmation_token_is_not_stored_in_plain_text():
    response = issue_token()

    token = response.json()["confirmation_token"]
    token_hash = token_service._hash_token(token)

    assert token_hash in token_service._PENDING_TOKENS
    assert token not in token_service._PENDING_TOKENS


def test_invalid_complaint_category_rejected_before_token_issue():
    response = issue_token(category="electricity")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "HTTP_ERROR"


def test_empty_phone_number_rejected():
    response = issue_token(phone_number="")

    assert response.status_code == 422


def test_empty_description_rejected():
    response = issue_token(description="")

    assert response.status_code == 422


def test_description_over_1000_characters_rejected():
    response = issue_token(description="A" * 1001)

    assert response.status_code == 422


def test_successful_complaint_submission():
    confirmation = issue_token()

    token = confirmation.json()["confirmation_token"]

    response = submit_complaint(token)

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["complaint"]["status"] == "submitted"
    assert data["complaint"]["reference_id"].startswith("COMP-")
    assert len(COMPLAINTS) == 1


def test_confirmation_token_cannot_be_reused():
    confirmation = issue_token()
    token = confirmation.json()["confirmation_token"]

    first_response = submit_complaint(token)
    second_response = submit_complaint(token)

    assert first_response.status_code == 200
    assert second_response.status_code == 403
    assert len(COMPLAINTS) == 1


def test_confirmation_token_rejects_modified_phone_number():
    confirmation = issue_token()
    token = confirmation.json()["confirmation_token"]

    response = submit_complaint(
        token,
        phone_number="01710000002",
    )

    assert response.status_code == 403
    assert len(COMPLAINTS) == 0


def test_confirmation_token_rejects_modified_category():
    confirmation = issue_token()
    token = confirmation.json()["confirmation_token"]

    response = submit_complaint(
        token,
        category="billing",
    )

    assert response.status_code == 403
    assert len(COMPLAINTS) == 0


def test_confirmation_token_rejects_modified_description():
    confirmation = issue_token()
    token = confirmation.json()["confirmation_token"]

    response = submit_complaint(
        token,
        description="Different complaint description",
    )

    assert response.status_code == 403
    assert len(COMPLAINTS) == 0


def test_invalid_confirmation_token_rejected():
    response = submit_complaint("invalid-token")

    assert response.status_code == 403
    assert len(COMPLAINTS) == 0


def test_expired_confirmation_token_rejected():
    confirmation = issue_token()
    token = confirmation.json()["confirmation_token"]

    token_hash = token_service._hash_token(token)

    with token_service._TOKEN_LOCK:
        token_service._PENDING_TOKENS[token_hash]["expires_at"] = (
            datetime.now(timezone.utc) - timedelta(seconds=1)
        )

    response = submit_complaint(token)

    assert response.status_code == 403
    assert len(COMPLAINTS) == 0
