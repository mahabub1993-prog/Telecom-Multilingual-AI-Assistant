
from datetime import datetime

from pydantic import BaseModel, Field


class ComplaintConfirmationRequest(BaseModel):
    phone_number: str = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Customer's mobile number",
    )

    category: str = Field(
        ...,
        min_length=1,
        max_length=30,
        description="Complaint category",
        examples=["network"],
    )

    description: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Complaint details",
    )


class ComplaintConfirmationResponse(BaseModel):
    success: bool
    confirmation_token: str
    expires_at: datetime
    expires_in_minutes: int
    message: str


class ComplaintSubmissionRequest(BaseModel):
    confirmation_token: str = Field(
        ...,
        min_length=1,
        description="Single-use complaint confirmation token",
    )

    phone_number: str = Field(
        ...,
        min_length=1,
        max_length=20,
    )

    category: str = Field(
        ...,
        min_length=1,
        max_length=30,
    )

    description: str = Field(
        ...,
        min_length=1,
        max_length=1000,
    )


class ComplaintSubmissionResponse(BaseModel):
    success: bool
    message: str
    complaint: dict | None = None
