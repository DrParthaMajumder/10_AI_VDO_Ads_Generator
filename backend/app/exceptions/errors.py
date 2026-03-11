"""Custom application exception types.

This module defines typed exceptions used to represent business/domain errors.

Usage:
- Raise an AppError (or a subclass like NotFoundError) when you want to return a
  controlled, client-friendly error response.
- These exceptions are handled by the AppError handler registered in
  app.exceptions.handlers.

Notes:
- `details` should be JSON-serializable where possible.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


# A dataclass is a class mainly used to store data as named fields (key–value pairs), 
# and Python automatically generates common methods like __init__, __repr__, and __eq__.
@dataclass
class AppError(Exception):
    status_code: int
    code: str
    message: str
    details: Optional[Any] = None

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


class BadRequestError(AppError):
    def __init__(self, message: str, *, code: str = "bad_request", details: Any = None):
        super().__init__(status_code=400, code=code, message=message, details=details)


class ValidationError(AppError):
    def __init__(self, message: str, *, code: str = "validation_error", details: Any = None):
        super().__init__(status_code=422, code=code, message=message, details=details)


class ConfigurationError(AppError):
    def __init__(self, message: str, *, code: str = "configuration_error", details: Any = None):
        super().__init__(status_code=500, code=code, message=message, details=details)


class UnauthorizedError(AppError):
    def __init__(self, message: str, *, code: str = "unauthorized", details: Any = None):
        super().__init__(status_code=401, code=code, message=message, details=details)


class ForbiddenError(AppError):
    def __init__(self, message: str, *, code: str = "forbidden", details: Any = None):
        super().__init__(status_code=403, code=code, message=message, details=details)


class NotFoundError(AppError):
    def __init__(self, message: str, *, code: str = "not_found", details: Any = None):
        super().__init__(status_code=404, code=code, message=message, details=details)


class ConflictError(AppError):
    def __init__(self, message: str, *, code: str = "conflict", details: Any = None):
        super().__init__(status_code=409, code=code, message=message, details=details)


class ExternalServiceError(AppError):
    def __init__(
        self,
        message: str,
        *,
        code: str = "external_service_error",
        status_code: int = 502,
        details: Any = None,
    ):
        super().__init__(status_code=status_code, code=code, message=message, details=details)
