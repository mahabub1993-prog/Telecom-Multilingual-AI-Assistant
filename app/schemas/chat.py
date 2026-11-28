
from typing import Literal

from pydantic import BaseModel, Field


SupportedLanguage = Literal[
    "auto",
    "bn-BD",
    "en-US",
    "en-GB",
    "hi-IN",
    "ar",
    "zh-CN",
    "ja-JP",
    "es",
]

DetectedLanguage = Literal[
    "bn-BD",
    "en-US",
    "en-GB",
    "hi-IN",
    "ar",
    "zh-CN",
    "ja-JP",
    "es",
    "unknown",
]


class ChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Customer's message",
        examples=["আমার ইন্টারনেট খুব ধীরগতির।"],
    )

    preferred_language: SupportedLanguage = Field(
        default="auto",
        description="Customer's preferred response language",
    )


class ChatResponse(BaseModel):
    answer: str = Field(
        ...,
        description="AI assistant's response",
    )

    requested_language: SupportedLanguage = Field(
        ...,
        description="Language requested by the customer",
    )

    detected_language: DetectedLanguage = Field(
        ...,
        description="Language detected from the customer's message",
    )

    success: bool = Field(
        default=True,
        description="Indicates whether the request was successful",
    )
