from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.middleware.auth import get_current_user
from app.middleware.permissions import require_permission, check_resource_access, get_user_organization_role
from app.core.permissions import has_permission, Permission
from sqlalchemy import select
from app.features.posts.models.post import Post
from app.features.posts.repository.post_repository import PostRepository
from app.features.social_account.repository.social_account import SocialAccountRepository
from app.features.social_account.repository.facebook_page_repository import FacebookPageRepository
from app.features.social_account.services.facebook_page_service import FacebookPageService
from app.features.posts.services.post_service import PostService
from app.shared.media import get_media_service
from app.features.posts.controller.post_controller import PostController
from app.features.posts.dto.request import CreatePostRequest, UpdatePostRequest, PostQueryParams
from app.features.posts.dto.response import (
    PostResponse, PostListResponse, PostPublishResponse, PostStatsResponse
)
router = APIRouter(prefix="/posts", tags=["Posts"])


def get_post_controller(db: AsyncSession = Depends(get_async_db)) -> PostController:
    """Dependency to get post controller"""
    post_repository = PostRepository(db)
    social_account_repository = SocialAccountRepository(db)
    facebook_page_repository = FacebookPageRepository(db)
    facebook_page_service = FacebookPageService(facebook_page_repository, social_account_repository)
    media_service = get_media_service()
    post_service = PostService(post_repository, social_account_repository, facebook_page_service, media_service)
    return PostController(post_service)


@router.post("/", response_model=dict)
async def create_post(
    post_request: CreatePostRequest,
    request: Request,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: PostController = Depends(get_post_controller)
):
    """Create a new post (requires post:create permission if organization post)"""
    # If organization_id provided, check permissions
    if post_request.organization_id:
        # Get user's role in the organization
        user_role = await get_user_organization_role(current_user.id, post_request.organization_id, db)
        
        if not user_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied: You must be an accepted member of this organization to create posts"
            )
        
        # Check if user has create permission
        if not has_permission(user_role, Permission.POST_CREATE):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied: You don't have permission to create posts in this organization"
            )
        
        # Store in request state
        request.state.user_role = user_role
        request.state.organization_id = post_request.organization_id
    
    return await controller.create_post_with_user(current_user, post_request)


@router.get("/", response_model=dict)
async def get_user_posts(
    request: Request,
    status: str = Query(None, description="Filter by post status"),
    platform: str = Query(None, description="Filter by platform"),
    search: str = Query(None, description="Search in post content"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    current_user = Depends(get_current_user),
    controller: PostController = Depends(get_post_controller)
):
    """Get user's posts with optional filtering"""
    query_params = PostQueryParams(
        status=status,
        platform=platform,
        search=search,
        page=page,
        limit=limit
    )
    
    return await controller.get_user_posts(request, query_params)


@router.get("/{post_id}", response_model=dict)
async def get_post(
    post_id: int,
    request: Request,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: PostController = Depends(get_post_controller)
):
    """Get a specific post (requires post:read permission or own post)"""
    # Get post to check organization and ownership
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # If post belongs to organization, check permissions
    if post.organization_id:
        user_role = await get_user_organization_role(current_user.id, post.organization_id, db)
        if not user_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied: You must be an accepted member of this organization"
            )
        
        # Check if user has read permission or owns the post
        if not has_permission(user_role, Permission.POST_READ) and post.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied: You can only view your own posts or posts in your organization (as admin)"
            )
        
        # Store in request state
        request.state.user_role = user_role
        request.state.organization_id = post.organization_id
    else:
        # Personal post - only owner can access
        if post.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied: You can only view your own posts"
            )
    
    return await controller.get_post(request, post_id)


@router.put("/{post_id}", response_model=dict)
async def update_post(
    post_id: int,
    update_request: UpdatePostRequest,
    request: Request,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: PostController = Depends(get_post_controller)
):
    """Update an existing post (requires post:update permission or own post)"""
    # Get post to check organization and ownership
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Check access using helper function
    user_role = None
    user_org_id = None
    
    if post.organization_id:
        user_role = await get_user_organization_role(current_user.id, post.organization_id, db)
        if user_role:
            user_org_id = post.organization_id
    
    # Check if user can access this resource
    can_access = await check_resource_access(
        resource_owner_id=post.user_id,
        resource_organization_id=post.organization_id,
        user_id=current_user.id,
        user_role=user_role,
        user_organization_id=user_org_id,
        require_admin_for_org=True  # Only admin can update org posts, or owner
    )
    
    if not can_access:
        # Additional check: if user owns it, allow if they have update permission
        if post.user_id == current_user.id:
            if post.organization_id and user_role:
                # Check if member has update permission (they do by default)
                can_access = True
            else:
                # Personal post, owner can always update
                can_access = True
    
    if not can_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: You can only update your own posts or posts in your organization (as admin)"
        )
    
    # Store in request state
    if request:
        request.state.user_role = user_role
        request.state.organization_id = post.organization_id
    
    return await controller.update_post(request, post_id, update_request)


@router.delete("/{post_id}", response_model=dict)
async def delete_post(
    post_id: int,
    request: Request,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: PostController = Depends(get_post_controller)
):
    """Delete a post (requires post:delete permission or own post)"""
    # Get post to check organization and ownership
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Check access using helper function
    user_role = None
    user_org_id = None
    
    if post.organization_id:
        user_role = await get_user_organization_role(current_user.id, post.organization_id, db)
        if user_role:
            user_org_id = post.organization_id
    
    # Check if user can access this resource
    can_access = await check_resource_access(
        resource_owner_id=post.user_id,
        resource_organization_id=post.organization_id,
        user_id=current_user.id,
        user_role=user_role,
        user_organization_id=user_org_id,
        require_admin_for_org=True  # Only admin can delete org posts, or owner
    )
    
    if not can_access:
        # Additional check: if user owns it, allow if they have delete permission
        if post.user_id == current_user.id:
            if post.organization_id and user_role:
                # Check if member has delete permission (they do by default)
                can_access = True
            else:
                # Personal post, owner can always delete
                can_access = True
    
    if not can_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: You can only delete your own posts or posts in your organization (as admin)"
        )
    
    return await controller.delete_post(request, post_id)


@router.post("/{post_id}/publish", response_model=dict)
async def publish_post(
    post_id: int,
    request: Request,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: PostController = Depends(get_post_controller)
):
    """Publish a post to all configured platforms (requires post:publish permission or own post)"""
    # Get post to check organization and ownership
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Check access using helper function
    user_role = None
    user_org_id = None
    
    if post.organization_id:
        user_role = await get_user_organization_role(current_user.id, post.organization_id, db)
        if user_role:
            user_org_id = post.organization_id
    
    # Check if user can access this resource
    can_access = await check_resource_access(
        resource_owner_id=post.user_id,
        resource_organization_id=post.organization_id,
        user_id=current_user.id,
        user_role=user_role,
        user_organization_id=user_org_id,
        require_admin_for_org=False  # Members can publish posts (they have publish permission)
    )
    
    if not can_access:
        # Additional check: if user owns it, allow if they have publish permission
        if post.user_id == current_user.id:
            if post.organization_id and user_role:
                # Check if member has publish permission (they do by default)
                can_access = True
            else:
                # Personal post, owner can always publish
                can_access = True
    
    if not can_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: You can only publish your own posts or posts in your organization"
        )
    
    return await controller.publish_post(request, post_id)


@router.get("/stats/summary", response_model=dict)
async def get_post_stats(
    request: Request,
    current_user = Depends(get_current_user),
    controller: PostController = Depends(get_post_controller)
):
    """Get post statistics for the user"""
    return await controller.get_post_stats(request)
