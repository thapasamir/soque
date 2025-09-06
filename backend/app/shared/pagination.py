"""
Common pagination utilities
"""
from typing import List, Dict, Any, TypeVar, Generic
from pydantic import BaseModel

T = TypeVar('T')


class PaginationRequest(BaseModel):
    """Base pagination request"""
    page: int = 1
    limit: int = 10
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.limit


class PaginationResponse(BaseModel):
    """Base pagination response"""
    total: int
    page: int
    limit: int
    
    @property
    def pages(self) -> int:
        return (self.total + self.limit - 1) // self.limit if self.total > 0 else 0
    
    @property
    def has_next(self) -> bool:
        return self.page < self.pages
    
    @property
    def has_prev(self) -> bool:
        return self.page > 1


def create_paginated_response(
    items: List[T],
    total: int,
    page: int,
    limit: int,
    items_key: str = "items"
) -> Dict[str, Any]:
    """Create paginated response dictionary"""
    pagination = PaginationResponse(total=total, page=page, limit=limit)
    
    return {
        items_key: items,
        "pagination": {
            "total": pagination.total,
            "page": pagination.page,
            "limit": pagination.limit,
            "pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }
    }
