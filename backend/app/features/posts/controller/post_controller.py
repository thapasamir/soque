from typing import Dict, Any
from fastapi import Request

from app.features.posts.services.post_service import PostService
from app.features.posts.dto.request import CreatePostRequest, UpdatePostRequest, PostQueryParams
from app.shared.response import ServerResponse
from app.middleware.auth import get_request_user


class PostController:
    """Controller for post operations"""

    def __init__(self, post_service: PostService):
        self.post_service = post_service

    async def create_post(self, request: Request, post_request: CreatePostRequest) -> Dict[str, Any]:
        """Create a new post"""
        current_user = get_request_user(request)
        result = await self.post_service.create_post(current_user.id, post_request)
        return ServerResponse.success(result, "Post created successfully").to_dict()

    async def create_post_with_user(self, current_user, post_request: CreatePostRequest) -> Dict[str, Any]:
        """Create a new post with user object"""
        result = await self.post_service.create_post(current_user.id, post_request)
        return ServerResponse.success(result, "Post created successfully").to_dict()

    async def get_user_posts(self, request: Request, query_params: PostQueryParams) -> Dict[str, Any]:
        """Get user's posts with optional filtering"""
        current_user = get_request_user(request)
        result = await self.post_service.get_user_posts(current_user.id, query_params)
        return ServerResponse.success(result, "Posts retrieved successfully").to_dict()

    async def get_post(self, request: Request, post_id: int) -> Dict[str, Any]:
        """Get a specific post"""
        current_user = get_request_user(request)
        result = await self.post_service.get_post(post_id, current_user.id)
        return ServerResponse.success(result, "Post retrieved successfully").to_dict()

    async def update_post(self, request: Request, post_id: int, update_request: UpdatePostRequest) -> Dict[str, Any]:
        """Update an existing post"""
        current_user = get_request_user(request)
        result = await self.post_service.update_post(post_id, current_user.id, update_request)
        return ServerResponse.success(result, "Post updated successfully").to_dict()

    async def delete_post(self, request: Request, post_id: int) -> Dict[str, Any]:
        """Delete a post"""
        current_user = get_request_user(request)
        await self.post_service.delete_post(post_id, current_user.id)
        return ServerResponse.success(None, "Post deleted successfully").to_dict()

    async def publish_post(self, request: Request, post_id: int) -> Dict[str, Any]:
        """Publish a post to all configured platforms"""
        current_user = get_request_user(request)
        result = await self.post_service.publish_post(post_id, current_user.id)
        return ServerResponse.success(result, "Post published successfully").to_dict()

    async def get_post_stats(self, request: Request) -> Dict[str, Any]:
        """Get post statistics for the user"""
        from datetime import datetime, timedelta
        
        current_user = get_request_user(request)
        
        # Parse optional date filters from query params
        start_date = None
        end_date = None
        platform = request.query_params.get('platform', 'all')  # Default to 'all'
        
        days = request.query_params.get('days')
        if days:
            try:
                days_int = int(days)
                start_date = datetime.utcnow() - timedelta(days=days_int)
                end_date = datetime.utcnow()
            except ValueError:
                pass
        
        # Also support explicit date range
        start_date_str = request.query_params.get('start_date')
        end_date_str = request.query_params.get('end_date')
        
        if start_date_str:
            try:
                start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            except ValueError:
                pass
        
        if end_date_str:
            try:
                end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
            except ValueError:
                pass
        
        result = await self.post_service.get_post_stats(
            current_user.id,
            start_date=start_date,
            end_date=end_date,
            platform=platform if platform.lower() != 'all' else None
        )
        return ServerResponse.success(result, "Post statistics retrieved successfully").to_dict()
