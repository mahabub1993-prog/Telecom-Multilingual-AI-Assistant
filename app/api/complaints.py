
from fastapi import APIRouter, HTTPException, Request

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


@router.post(
    "/confirmation",
    response_model=ComplaintConfirmationResponse,
)
def request_complaint_confirmation(
    request: Request,
    complaint_request: ComplaintConfirmationRequest,
):
    """Issue a short-lived token for the supplied complaint details."""

    request_id = getattr(
        request.state,
        "request_id",
        "unavailable",
    )

    result = issue_confirmation_token(
        phone_number=complaint_request.phone_number,
        category=complaint_request.category,
        description=complaint_request.description,
    )

    if not result["success"]:
        raise HTTPException(
            status_code=400,
            detail=result["error"],
        )

    logger.info(
        "Complaint confirmation token issued.",
        extra={"request_id": request_id},
    )

    return result


@router.post(
    "/submit",
    response_model=ComplaintSubmissionResponse,
)
def submit_confirmed_complaint(
    request: Request,
    submission: ComplaintSubmissionRequest,
):
    """Validate and consume a token before submitting a complaint."""

    request_id = getattr(
        request.state,
        "request_id",
        "unavailable",
    )

    verification = consume_confirmation_token(
        token=submission.confirmation_token,
        phone_number=submission.phone_number,
        category=submission.category,
        description=submission.description,
    )

    if not verification["success"]:
        raise HTTPException(
            status_code=403,
            detail=verification["error"],
        )

    # The application API controls complaint submission.
    # The AI model cannot access this internal service.
    result = create_complaint(
        phone_number=submission.phone_number,
        category=submission.category,
        description=submission.description,
    )

    if not result["success"]:
        logger.warning(
            "Complaint submission failed after token verification.",
            extra={"request_id": request_id},
        )

        raise HTTPException(
            status_code=400,
            detail=result["error"],
        )

    logger.info(
        "Complaint submitted successfully.",
        extra={"request_id": request_id},
    )

    return {
        "success": True,
        "message": result["message"],
        "complaint": result["complaint"],
    }
