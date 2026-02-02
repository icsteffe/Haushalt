from typing import Any, Optional


class AppException(Exception):
    """Base application exception."""

    def __init__(
        self,
        message: str,
        status_code: int = 500,
        detail: Optional[Any] = None
    ):
        self.message = message
        self.status_code = status_code
        self.detail = detail
        super().__init__(self.message)


class NotFoundException(AppException):
    """Resource not found exception."""

    def __init__(self, message: str = "Resource not found", detail: Optional[Any] = None):
        super().__init__(message=message, status_code=404, detail=detail)


class UnauthorizedException(AppException):
    """Unauthorized access exception."""

    def __init__(self, message: str = "Unauthorized", detail: Optional[Any] = None):
        super().__init__(message=message, status_code=401, detail=detail)


class ForbiddenException(AppException):
    """Forbidden access exception."""

    def __init__(self, message: str = "Forbidden", detail: Optional[Any] = None):
        super().__init__(message=message, status_code=403, detail=detail)


class BadRequestException(AppException):
    """Bad request exception."""

    def __init__(self, message: str = "Bad request", detail: Optional[Any] = None):
        super().__init__(message=message, status_code=400, detail=detail)


class ConflictException(AppException):
    """Conflict exception (e.g., duplicate resource)."""

    def __init__(self, message: str = "Conflict", detail: Optional[Any] = None):
        super().__init__(message=message, status_code=409, detail=detail)
