
from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Generate a unique ID for every incoming request."""

    async def dispatch(self, request: Request, call_next):
        """Attach a request ID to the request and response."""

        request_id = str(uuid4())

        # Store the ID for use by exception handlers and endpoints
        request.state.request_id = request_id

        response = await call_next(request)

        # Return the ID in the response header
        response.headers["X-Request-ID"] = request_id

        return response
