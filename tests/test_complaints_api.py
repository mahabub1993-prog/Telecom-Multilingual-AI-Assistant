
from datetime import datetime, timedelta, timezone

import pytest

from sqlalchemy import select

from app.models import Complaint, ConfirmationToken
from app.services import complaint_confirmation_service as token_service


def issue_token(
    client,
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
    client,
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


def get_complaint_count(db_session):
    return len(
        db_session.scalars(
            select(Complaint)
        ).all()
    )


def get_confirmation_token_count(db_session):
    return len(
        db_session.scalars(
            select(ConfirmationToken)
        ).all()
    )


def test_confirmation_token_issued_successfully(client):
    response = issue_token(client)

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["confirmation_token"]
    assert data["expires_in_minutes"] == 5


def test_confirmation_token_is_not_stored_in_plain_text(
    client,
    db_session,
):
    response = issue_token(client)

    assert response.status_code == 200

    token = response.json()["confirmation_token"]
    token_hash = token_service._hash_token(token)

    stored_tokens = db_session.scalars(
        select(ConfirmationToken)
    ).all()

    assert len(stored_tokens) == 1
    assert stored_tokens[0].token_hash == token_hash
    assert stored_tokens[0].token_hash != token


def test_invalid_complaint_category_rejected_before_token_issue(
    client,
    db_session,
):
    response = issue_token(client, category="electricity")

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "HTTP_ERROR"
    assert get_confirmation_token_count(db_session) == 0


def test_empty_phone_number_rejected(client):
    response = issue_token(client, phone_number="")

    assert response.status_code == 422


@pytest.mark.parametrize(
    "phone_number",
    [
        "12345",
        "01112345678",
        "0171234567",
        "017123456789",
        "abcdefghijk",
        "01712abc678",
    ],
)
def test_invalid_bangladesh_phone_numbers_rejected_without_token(
    client,
    db_session,
    phone_number,
):
    response = issue_token(
        client,
        phone_number=phone_number,
    )

    assert response.status_code == 400
    assert response.json()["success"] is False
    assert get_confirmation_token_count(db_session) == 0


@pytest.mark.parametrize(
    "phone_number",
    [
        "01710000001",
        "+8801710000001",
        "8801710000001",
    ],
)
def test_valid_bangladesh_phone_formats_are_accepted_and_normalized(
    client,
    db_session,
    phone_number,
):
    response = issue_token(
        client,
        phone_number=phone_number,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["confirmation_token"]

    stored_tokens = db_session.scalars(
        select(ConfirmationToken)
    ).all()

    assert len(stored_tokens) == 1
    assert stored_tokens[0].phone_number == "01710000001"


def test_empty_description_rejected(client):
    response = issue_token(client, description="")

    assert response.status_code == 422


def test_description_over_1000_characters_rejected(client):
    response = issue_token(client, description="A" * 1001)

    assert response.status_code == 422


def test_successful_complaint_submission(client, db_session):
    confirmation = issue_token(client)

    token = confirmation.json()["confirmation_token"]

    response = submit_complaint(client, token)

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["complaint"]["status"] == "submitted"
    assert data["complaint"]["reference_id"].startswith("COMP-")
    assert get_complaint_count(db_session) == 1

    remaining_tokens = db_session.scalars(
        select(ConfirmationToken)
    ).all()

    assert len(remaining_tokens) == 0


def test_confirmation_token_cannot_be_reused(client, db_session):
    confirmation = issue_token(client)
    token = confirmation.json()["confirmation_token"]

    first_response = submit_complaint(client, token)
    second_response = submit_complaint(client, token)

    assert first_response.status_code == 200
    assert second_response.status_code == 403
    assert get_complaint_count(db_session) == 1


def test_confirmation_token_rejects_modified_phone_number(
    client,
    db_session,
):
    confirmation = issue_token(client)
    token = confirmation.json()["confirmation_token"]

    response = submit_complaint(
        client,
        token,
        phone_number="01710000002",
    )

    assert response.status_code == 403
    assert get_complaint_count(db_session) == 0


def test_confirmation_token_rejects_modified_category(
    client,
    db_session,
):
    confirmation = issue_token(client)
    token = confirmation.json()["confirmation_token"]

    response = submit_complaint(
        client,
        token,
        category="billing",
    )

    assert response.status_code == 403
    assert get_complaint_count(db_session) == 0


def test_confirmation_token_rejects_modified_description(
    client,
    db_session,
):
    confirmation = issue_token(client)
    token = confirmation.json()["confirmation_token"]

    response = submit_complaint(
        client,
        token,
        description="Different complaint description",
    )

    assert response.status_code == 403
    assert get_complaint_count(db_session) == 0


def test_invalid_confirmation_token_rejected(client, db_session):
    response = submit_complaint(client, "invalid-token")

    assert response.status_code == 403
    assert get_complaint_count(db_session) == 0


def test_expired_confirmation_token_rejected(client, db_session):
    confirmation = issue_token(client)
    token = confirmation.json()["confirmation_token"]

    token_hash = token_service._hash_token(token)

    stored_token = db_session.get(
        ConfirmationToken,
        token_hash,
    )

    assert stored_token is not None

    stored_token.expires_at = (
        datetime.now(timezone.utc) - timedelta(seconds=1)
    )

    db_session.flush()

    response = submit_complaint(client, token)

    assert response.status_code == 403
    assert get_complaint_count(db_session) == 0
