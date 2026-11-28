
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

    except (
        APIConnectionError,
        APITimeoutError,
        APIStatusError,
    ) as exc:

        logger.error(
            "Groq AI provider request failed.",
            extra={"request_id": request_id},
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
