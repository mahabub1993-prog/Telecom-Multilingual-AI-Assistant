
from fastapi import APIRouter, HTTPException, Request
from groq import APIConnectionError, APIStatusError, APITimeoutError

from app.core.logging_config import logger
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.llm_service import llm_service
from app.services.safety_service import safety_service


router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
def chat_with_ai(
    request: Request,
    chat_request: ChatRequest,
) -> ChatResponse:

    request_id = getattr(
        request.state,
        "request_id",
        "unavailable",
    )

    try:
        result = llm_service.generate_response(
            question=chat_request.message,
            preferred_language=chat_request.preferred_language,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except APIStatusError as exc:
        # Log only safe diagnostic metadata.
        # Never log the exception message or request headers.
        status_code = getattr(exc, "status_code", None)

        logger.error(
            "Groq provider returned an HTTP error.",
            extra={
                "request_id": request_id,
                "groq_error_type": type(exc).__name__,
                "groq_status_code": (
                    status_code
                    if isinstance(status_code, int)
                    else None
                ),
            },
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI service is temporarily unavailable. "
                "Please try again later."
            ),
        ) from exc

    except APITimeoutError as exc:
        logger.error(
            "Groq provider request timed out.",
            extra={
                "request_id": request_id,
                "groq_error_type": type(exc).__name__,
            },
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI service is temporarily unavailable. "
                "Please try again later."
            ),
        ) from exc

    except APIConnectionError as exc:
        logger.error(
            "Could not connect to Groq provider.",
            extra={
                "request_id": request_id,
                "groq_error_type": type(exc).__name__,
            },
        )

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI service is temporarily unavailable. "
                "Please try again later."
            ),
        ) from exc

    if chat_request.preferred_language == "auto":
        response_language = result["detected_language"]
    else:
        response_language = chat_request.preferred_language

    safety_result = safety_service.validate_response(
        result["answer"],
        language=response_language,
    )

    return ChatResponse(
        answer=safety_result["answer"],
        requested_language=chat_request.preferred_language,
        detected_language=result["detected_language"],
        success=True,
    )
