from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.features.organization.controller.organization import OrganizationController
from app.features.organization.services.organization import OrganizationService
from app.features.organization.repository.organization import OrganizationRepository
from app.features.organization.dto.request import (
    OrganizationCreateRequest, OrganizationUpdateRequest, OrganizationListRequest,
    OrganizationJoinRequest, OrganizationLeaveRequest,
    OrganizationInvitationActionRequest, OrganizationMemberRoleUpdateRequest,
    OrganizationInviteRequest
)
from app.features.organization.dto.response import (
    OrganizationResponse, OrganizationListResponse, OrganizationSimpleListResponse,
    OrganizationMemberResponse, OrganizationJoinResponse, OrganizationLeaveResponse,
    OrganizationInvitationActionResponse, OrganizationCreateResponse
)
from app.middleware.auth import get_current_user
from app.core.security import create_access_token
from datetime import timedelta
from app.core.config import settings

router = APIRouter(tags=["organizations"])


def get_organization_controller() -> OrganizationController:
    """Get organization controller with dependencies"""
    org_repository = OrganizationRepository()
    org_service = OrganizationService(org_repository)
    return OrganizationController(org_service)


@router.post("/", response_model=OrganizationCreateResponse)
async def create_organization(
    org_data: OrganizationCreateRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Create a new organization (requires authentication) and return new token with org_id"""
    result = await controller.create_organization(db, org_data, current_user.id)
    organization = result["data"]
    
    # Generate new access token with organization_id
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    new_access_token = create_access_token(
        subject=current_user.id,
        expires_delta=access_token_expires,
        organization_id=organization.id
    )
    
    return OrganizationCreateResponse(
        organization=organization,
        access_token=new_access_token,
        token_type="bearer"
    )


@router.get("/user/me", response_model=List[OrganizationResponse])
async def get_my_organizations(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Get current user's organizations"""
    result = await controller.get_user_organizations(db, current_user.id)
    return result["data"]


@router.get("/user/me/pending", response_model=List[OrganizationMemberResponse])
async def get_my_pending_requests(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Get current user's pending join requests"""
    result = await controller.get_user_pending_requests(db, current_user.id)
    return result["data"]


@router.get("/{organization_id}", response_model=OrganizationResponse)
async def get_organization(
    organization_id: int,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Get organization by ID (requires authentication)"""
    result = await controller.get_organization(db, organization_id)
    return result["data"]


@router.put("/{organization_id}", response_model=OrganizationResponse)
async def update_organization(
    organization_id: int,
    org_data: OrganizationUpdateRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Update organization (requires authentication)"""
    result = await controller.update_organization(db, organization_id, org_data)
    return result["data"]


@router.get("/", response_model=OrganizationSimpleListResponse)
async def list_organizations(
    search: str = Query(None, description="Search query for name/description"),
    is_active: bool = Query(None, description="Filter by active status"),
    is_blocked: bool = Query(None, description="Filter by blocked status"),
    sort_by: str = Query("created_at", description="Sort field"),
    sort_order: str = Query("desc", description="Sort order (asc/desc)"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Number of results per page"),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Get public list of organizations (id and name only) - no authentication required"""
    from app.features.organization.dto.request import OrganizationListRequest
    
    list_request = OrganizationListRequest(
        search=search,
        is_active=is_active,
        is_blocked=is_blocked,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        limit=limit
    )
    
    result = await controller.list_organizations(db, list_request, public=True)
    return result["data"]


@router.post("/join", response_model=OrganizationJoinResponse)
async def join_organization(
    join_request: OrganizationJoinRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Join an organization (requires authentication)"""
    result = await controller.join_organization(db, current_user.id, join_request)
    return result["data"]


@router.post("/leave", response_model=OrganizationLeaveResponse)
async def leave_organization(
    leave_request: OrganizationLeaveRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Leave an organization (requires authentication)"""
    result = await controller.leave_organization(db, current_user.id, leave_request)
    return result["data"]


@router.get("/user/{user_id}", response_model=List[OrganizationResponse])
async def get_user_organizations(
    user_id: int,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Get organizations for a user (requires authentication)"""
    result = await controller.get_user_organizations(db, user_id)
    return result["data"]


@router.get("/{organization_id}/members", response_model=List[OrganizationMemberResponse])
async def get_organization_members(
    organization_id: int,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Get organization members (requires authentication)"""
    result = await controller.get_organization_members(db, organization_id)
    return result["data"]


@router.get("/{organization_id}/invitations/pending", response_model=List[OrganizationMemberResponse])
async def get_pending_invitations(
    organization_id: int,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Get pending invitations for an organization (admin only)"""
    result = await controller.get_pending_invitations(db, organization_id, current_user.id)
    return result["data"]


@router.post("/{organization_id}/invitations/{member_id}/action", response_model=OrganizationInvitationActionResponse)
async def accept_or_reject_invitation(
    organization_id: int,
    member_id: int,
    action_request: OrganizationInvitationActionRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Accept or reject a pending invitation (admin only)"""
    result = await controller.accept_or_reject_invitation(
        db, 
        organization_id, 
        member_id, 
        action_request.action,
        current_user.id
    )
    return result["data"]


@router.post("/{organization_id}/members/invite", response_model=OrganizationMemberResponse)
async def invite_member(
    organization_id: int,
    invite_request: OrganizationInviteRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Invite a user to join an organization (admin only)"""
    result = await controller.invite_member(
        db,
        organization_id,
        invite_request,
        current_user.id
    )
    return result["data"]


@router.put("/{organization_id}/members/{member_id}/role", response_model=OrganizationMemberResponse)
async def update_member_role(
    organization_id: int,
    member_id: int,
    role_request: OrganizationMemberRoleUpdateRequest,
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_async_db),
    controller: OrganizationController = Depends(get_organization_controller)
):
    """Update organization member role (admin only)"""
    result = await controller.update_member_role(
        db,
        organization_id,
        member_id,
        role_request,
        current_user.id
    )
    return result["data"]
