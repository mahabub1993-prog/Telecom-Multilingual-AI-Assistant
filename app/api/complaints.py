
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.logging_config import logger
from app.schemas.complaint import (
    ComplaintConfirmationRequest,
    ComplaintConfirmationResponse,
    ComplaintSubmissionRequest,
    ComplaintSubmissionResponse,
)
from app.services.complaint_confirmation_service import (
    issue_confirmation_token,
    consume_confirmation_token,
)
from app.tools.complaint_service import create_complaint


router = APIRouter(prefix="/complaints", tags=["Complaints"])


# ------------------------------------------------------------
# OpenAPI Error Response Documentation
# ------------------------------------------------------------

BAD_REQUEST_RESPONSE = {
    "description": "Invalid complaint details or confirmation request.",
    "content": {
        "application/json": {
            "example": {
                "detail": "Invalid Bangladesh mobile number."
            }
        }
    },
}

FORBIDDEN_RESPONSE = {
    "description": (
        "Confirmation token is invalid, expired, already used, "
        "or does not match the submitted complaint details."
    ),
    "content": {
        "application/json": {
            "example": {
                "detail": "Confirmation token has expired."
            }
        }
    },
}

INTERNAL_SERVER_ERROR_RESPONSE = {
    "description": "An internal server or database error occurred.",
    "content": {
        "application/json": {
            "example": {
                "detail": (
                    "Unable to process your request. "
                    "Please try again later."
                )
            }
        }
    },
}


@router.post(
    "/confirmation",
    response_model=ComplaintConfirmationResponse,
    responses={
        400: BAD_REQUEST_RESPONSE,
        500: INTERNAL_SERVER_ERROR_RESPONSE,
    },
    summary="Request complaint confirmation",
    description=(
        "Validates complaint details and generates a secure, "
        "short-lived confirmation token. The token expires "
        "after five minutes."
    ),
)
def request_complaint_confirmation(
    request: Request,
    complaint_request: ComplaintConfirmationRequest,
    db: Session = Depends(get_db),
):
    """Issue and persist a short-lived confirmation token."""

    request_id = getattr(
        request.state,
        "request_id",
        "unavailable",
    )

    try:
        result = issue_confirmation_token(
            phone_number=complaint_request.phone_number,
            category=complaint_request.category,
            description=complaint_request.description,
            db=db,
        )

        if not result["success"]:
            db.rollback()
            raise HTTPException(
                status_code=400,
                detail=result["error"],
            )

        db.commit()

    except HTTPException:
        raise

    except SQLAlchemyError:
        db.rollback()

        logger.exception(
            "Database error while issuing confirmation token.",
            extra={"request_id": request_id},
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to issue confirmation token. "
                "Please try again later."
            ),
        )

    logger.info(
        "Complaint confirmation token issued.",
        extra={"request_id": request_id},
    )

    return result


@router.post(
    "/submit",
    response_model=ComplaintSubmissionResponse,
    responses={
        403: FORBIDDEN_RESPONSE,
        500: INTERNAL_SERVER_ERROR_RESPONSE,
    },
    summary="Submit confirmed complaint",
    description=(
        "Verifies and consumes a single-use confirmation token "
        "before creating a complaint. Token verification and "
        "complaint creation are committed in the same database "
        "transaction."
    ),
)
def submit_confirmed_complaint(
    request: Request,
    submission: ComplaintSubmissionRequest,
    db: Session = Depends(get_db),
):
    """
    Atomically consume the confirmation token and create the complaint.
    """

    request_id = getattr(
        request.state,
        "request_id",
        "unavailable",
    )

    try:
        # Step 1: Verify and atomically consume token

        verification = consume_confirmation_token(
            token=submission.confirmation_token,
            phone_number=submission.phone_number,
            category=submission.category,
            description=submission.description,
            db=db,
        )

        if not verification["success"]:
            db.rollback()

            raise HTTPException(
                status_code=403,
                detail=verification["error"],
            )

        # Step 2: Create complaint in the same transaction

        result = create_complaint(
            phone_number=submission.phone_number,
            category=submission.category,
            description=submission.description,
            db=db,
        )

        if not result["success"]:
            db.rollback()

            logger.warning(
                "Complaint creation failed; transaction rolled back.",
                extra={"request_id": request_id},
            )

            raise HTTPException(
                status_code=500,
                detail=result["error"],
            )

        # Step 3: Commit both operations together

        db.commit()

        logger.info(
            "Complaint submitted successfully.",
            extra={"request_id": request_id},
        )

        return {
            "success": True,
            "message": result["message"],
            "complaint": result["complaint"],
        }

    except HTTPException:
        raise

    except SQLAlchemyError:
        db.rollback()

        logger.exception(
            "Database transaction failed during complaint submission.",
            extra={"request_id": request_id},
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Unable to submit complaint. "
                "Please try again later."
            ),
        )
