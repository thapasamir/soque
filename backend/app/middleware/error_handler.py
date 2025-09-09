"""
Centralized Error Handling Middleware

This is the SINGLE source of truth for all error handling in the application.
All exceptions flow through here and get proper JSON responses.
"""
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError
import logging
import traceback

from app.shared.exceptions import ServiceException
from app.shared.response import ServerResponse

logger = logging.getLogger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """
    Unified error handling middleware.
    
    Catches ALL exceptions and returns proper JSON responses.
    Single source of truth for error handling - no decorators needed.
    
    Exception handling priority:
    1. ServiceException - Business logic errors (custom status codes)
    2. IntegrityError - Database constraint violations (409)
    3. OperationalError - Database connection issues (503)
    4. SQLAlchemyError - Other database errors (500)
    5. RequestValidationError - Pydantic validation errors (422)
    6. HTTPException - HTTP errors (various status codes)
    7. Exception - Unexpected errors (500)
    """
    
    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except ServiceException as exc:
            return self._handle_service_exception(request, exc)
        except IntegrityError as exc:
            return self._handle_integrity_exception(request, exc)
        except OperationalError as exc:
            return self._handle_operational_exception(request, exc)
        except SQLAlchemyError as exc:
            return self._handle_db_exception(request, exc)
        except RequestValidationError as exc:
            return self._handle_validation_exception(request, exc)
        except StarletteHTTPException as exc:
            return self._handle_http_exception(request, exc)
        except Exception as exc:
            return self._handle_unexpected_exception(request, exc)
    
    def _handle_service_exception(self, request: Request, exc: ServiceException) -> JSONResponse:
        """Handle custom business logic exceptions."""
        logger.warning(
            f"Service exception on {request.method} {request.url.path}: "
            f"[{exc.status_code}] {exc.message}"
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=ServerResponse.failure(exc.message).to_dict()
        )
    
    def _handle_integrity_exception(self, request: Request, exc: IntegrityError) -> JSONResponse:
        """Handle database constraint violations (duplicate key, foreign key, etc.)."""
        error_str = str(exc.orig) if hasattr(exc, 'orig') else str(exc)
        
        logger.warning(
            f"Integrity error on {request.method} {request.url.path}: {error_str}"
        )
        
        # Check for unique constraint violations
        if "unique" in error_str.lower() or "duplicate" in error_str.lower():
            return JSONResponse(
                status_code=409,
                content=ServerResponse.failure(
                    "A record with this information already exists"
                ).to_dict()
            )
        
        # Generic integrity error
        return JSONResponse(
            status_code=409,
            content=ServerResponse.failure("Data integrity error").to_dict()
        )
    
    def _handle_operational_exception(self, request: Request, exc: OperationalError) -> JSONResponse:
        """Handle database connection/operational issues."""
        error_str = str(exc.orig) if hasattr(exc, 'orig') else str(exc)
        
        logger.error(
            f"Database operational error on {request.method} {request.url.path}: {error_str}"
        )
        
        return JSONResponse(
            status_code=503,
            content=ServerResponse.failure(
                "Database temporarily unavailable. Please try again."
            ).to_dict()
        )
    
    def _handle_db_exception(self, request: Request, exc: SQLAlchemyError) -> JSONResponse:
        """Handle other SQLAlchemy database errors."""
        logger.error(
            f"Database error on {request.method} {request.url.path}: {exc}",
            exc_info=True
        )
        
        return JSONResponse(
            status_code=500,
            content=ServerResponse.failure(
                "A database error occurred. Please try again."
            ).to_dict()
        )
    
    def _handle_validation_exception(self, request: Request, exc: RequestValidationError) -> JSONResponse:
        """Handle Pydantic validation errors with user-friendly messages."""
        errors = []
        for error in exc.errors():
            error_dict = {
                "field": ".".join(str(loc) for loc in error.get("loc", [])),
                "message": error.get("msg", "Invalid value"),
                "type": error.get("type", "validation_error"),
            }
            errors.append(error_dict)
        
        main_message = errors[0]["message"] if errors else "Validation error"
        
        logger.warning(
            f"Validation error on {request.method} {request.url.path}: {main_message}"
        )
        
        return JSONResponse(
            status_code=422,
            content=ServerResponse.failure(main_message, {"errors": errors}).to_dict()
        )
    
    def _handle_http_exception(self, request: Request, exc: StarletteHTTPException) -> JSONResponse:
        """Handle HTTP exceptions (404, 401, 403, etc.)."""
        detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        
        logger.warning(
            f"HTTP exception on {request.method} {request.url.path}: "
            f"[{exc.status_code}] {detail}"
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content=ServerResponse.failure(detail).to_dict()
        )
    
    def _handle_unexpected_exception(self, request: Request, exc: Exception) -> JSONResponse:
        """Handle unexpected exceptions (500 errors)."""
        error_traceback = ''.join(
            traceback.format_exception(type(exc), exc, exc.__traceback__)
        )
        
        logger.error(
            f"Unexpected error on {request.method} {request.url.path}:\n"
            f"Type: {type(exc).__name__}\n"
            f"Message: {str(exc)}\n"
            f"Traceback:\n{error_traceback}"
        )
        
        return JSONResponse(
            status_code=500,
            content=ServerResponse.failure(
                "Oops! Something went wrong. Please try again later. "
                "If this persists, contact our support team.",
                data={
                    "error_type": type(exc).__name__,
                    "path": str(request.url.path),
                    "method": request.method
                }
            ).to_dict()
        )
