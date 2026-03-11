"""
FastAPI exception handler registration.

This module defines and registers application-level exception handlers
on the FastAPI app to provide consistent, structured error responses.

Handled behavior:
- AppError (and subclasses):
  - Returns a stable JSON error payload:
    {"error": {"code": str, "message": str, "details"?: Any}}
  - Uses the HTTP status code defined on the exception.
  - Logs client errors (4xx) at WARNING level.
  - Logs server errors (5xx) at ERROR level.

- All other exceptions:
  - Fall back to FastAPI's default exception handling and responses.

This design centralizes error handling, avoids leaking internal details
to clients, and ensures predictable API error contracts.
"""


from __future__ import annotations

import json
import logging
from typing import Any, Dict, Optional

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from .errors import AppError

logger = logging.getLogger(__name__)


def _json_safe(value: Any) -> Any:
    try:
        json.dumps(value)
        return value
    except Exception:
        return repr(value)

#This function is used to ensure all API errors are 
# returned in a consistent and predictable format.
def _error_payload(*, code: str, message: str, details: Optional[Any] = None) -> Dict[str, Any]:
    payload: Dict[str, Any] = {"error": {"code": code, "message": message}}
    if details is not None:
        payload["error"]["details"] = _json_safe(details)
    return payload


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        if exc.status_code >= 500:
            logger.error(
                "AppError | path=%s method=%s status=%s code=%s message=%s details=%s",
                request.url.path,
                request.method,
                exc.status_code,
                exc.code,
                exc.message,
                exc.details,
            )
        else:
            logger.warning(
                "AppError | path=%s method=%s status=%s code=%s message=%s details=%s",
                request.url.path,
                request.method,
                exc.status_code,
                exc.code,
                exc.message,
                exc.details,
            )

        return JSONResponse(
            status_code=exc.status_code,
            content=_error_payload(code=exc.code, message=exc.message, details=exc.details),
        )
