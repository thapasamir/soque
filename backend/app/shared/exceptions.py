from fastapi import HTTPException, status
from typing import Any


class ServiceException(Exception):
    """Single service exception with configurable message and status code"""
    
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

    def to_http_exception(self) -> HTTPException:
        return HTTPException(
            status_code=self.status_code,
            detail=self.message
        )


def ensure_exists(entity: Any, message: str, status_code: int = 404) -> None:
    """Ensure entity exists, raise ServiceException if not"""
    if not entity:
        raise ServiceException(message, status_code)
    
    if isinstance(entity, list) and len(entity) == 0:
        raise ServiceException(message, status_code)
    
    if isinstance(entity, dict) and len(entity) == 0:
        raise ServiceException(message, status_code)
