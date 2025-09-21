from typing import List, Dict, Any
from fastapi import Request, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.social_account.services.facebook_page_service import FacebookPageService
from app.features.social_account.dto.facebook_page import (
    FacebookPageResponse, FacebookPageListResponse, FacebookPageSyncResponse
)
from app.shared.response import ServerResponse
from app.shared.exceptions import ServiceException
from app.middleware.auth import get_request_user


class FacebookPageController:
    """Controller for Facebook page operations"""
    
    def __init__(self, facebook_page_service: FacebookPageService):
        self.facebook_page_service = facebook_page_service
    
    async def get_user_facebook_pages(self, db: AsyncSession, request: Request) -> Dict[str, Any]:
        """Get all Facebook pages for the current user"""
        try:
            current_user = get_request_user(request)
            pages = await self.facebook_page_service.get_user_facebook_pages(db, current_user.id)
            
            page_responses = [
                FacebookPageResponse.model_validate(page) for page in pages
            ]
            
            response = FacebookPageListResponse(
                pages=page_responses,
                total=len(page_responses)
            )
            
            return ServerResponse.success(response, "Facebook pages retrieved successfully").to_dict()
            
        except ServiceException as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    async def get_pages_by_social_account(
        self, 
        db: AsyncSession,
        request: Request, 
        social_account_id: int
    ) -> Dict[str, Any]:
        """Get Facebook pages for a specific social account"""
        try:
            current_user = get_request_user(request)
            # Validate ownership through service
            pages = await self.facebook_page_service.get_pages_by_social_account(db, social_account_id)
            
            page_responses = [
                FacebookPageResponse.model_validate(page) for page in pages
            ]
            
            response = FacebookPageListResponse(
                pages=page_responses,
                total=len(page_responses)
            )
            
            return ServerResponse.success(response, "Facebook pages retrieved successfully").to_dict()
            
        except ServiceException as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    async def sync_facebook_pages(
        self, 
        db: AsyncSession,
        request: Request, 
        social_account_id: int
    ) -> Dict[str, Any]:
        """Manually sync Facebook pages for a social account"""
        try:
            current_user = get_request_user(request)
            # Service will handle validation and token retrieval
            synced_pages = await self.facebook_page_service.sync_facebook_pages_for_user(
                db,
                social_account_id, 
                current_user.id
            )
            
            page_responses = [
                FacebookPageResponse.model_validate(page) for page in synced_pages
            ]
            
            response = FacebookPageSyncResponse(
                synced_pages=page_responses,
                total_synced=len(page_responses),
                message=f"Successfully synced {len(page_responses)} Facebook pages"
            )
            
            return ServerResponse.success(response, "Facebook pages synced successfully").to_dict()
            
        except ServiceException as e:
            raise HTTPException(status_code=e.status_code, detail=e.message)
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
