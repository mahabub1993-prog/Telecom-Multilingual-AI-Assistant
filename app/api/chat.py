
from fastapi import APIRouter, HTTPException, Request
from groq import APIConnectionError, APIStatusError, APITimeoutError

from app.core.logging_config import logger
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.knowledge_retrieval_service import (
    knowledge_retrieval_service,
)
from app.services.llm_service import llm_service
from app.services.safety_service import safety_service


router = APIRouter(prefix="/chat", tags=["Chat"])


def get_safe_groq_error_details(exc: APIStatusError) -> dict:
    """Extract limited provider error details without logging secrets."""

    body = getattr(exc, "body", None)

    error_data = (
        body.get("error")
        if isinstance(body, dict)
        else None
    )

    if not isinstance(error_data, dict):
        error_data = {}

    message = error_data.get("message")
    provider_type = error_data.get("type")
    provider_code = error_data.get("code")

    if not isinstance(message, str):
        message = getattr(exc, "message", None)

    if not isinstance(message, str):
        message = "Provider did not supply an error message."

    return {
        "groq_provider_message": " ".join(message.split())[:300],
        "groq_provider_type": (
            provider_type[:100]
            if isinstance(provider_type, str)
            else None
        ),
        "groq_provider_code": (
            str(provider_code)[:100]
            if provider_code is not None
            else None
        ),
    }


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
        # Step 1: Retrieve relevant telecom FAQ documents.
        knowledge_results = knowledge_retrieval_service.retrieve(
            chat_request.message
        )

        # Step 2: Format retrieved documents for the LLM.
        knowledge_context = (
            knowledge_retrieval_service.format_context(
                knowledge_results
            )
        )

        retrieved_faqs = [
            {
                "faq_id": item.get("id"),
                "category": item.get("category"),
                "distance": item.get("distance"),
            }
            for item in knowledge_results
        ]

        logger.info(
            "Knowledge retrieval completed.",
            extra={
                "request_id": request_id,
                "knowledge_results_count": len(knowledge_results),
                "retrieved_faqs": retrieved_faqs,
            },
        )

        # Step 3: Generate an AI response using RAG and existing tools.
        result = llm_service.generate_response(
            question=chat_request.message,
            preferred_language=chat_request.preferred_language,
            knowledge_context=knowledge_context,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except APIStatusError as exc:
        status_code = getattr(exc, "status_code", None)

        diagnostic_details = get_safe_groq_error_details(exc)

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
                **diagnostic_details,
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

    # Step 4: Validate the generated answer using the safety service.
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
