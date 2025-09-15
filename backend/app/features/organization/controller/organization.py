from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.organization.services.organization import OrganizationService
from app.features.organization.dto.request import (
    OrganizationCreateRequest, OrganizationUpdateRequest, OrganizationListRequest,
    OrganizationJoinRequest, OrganizationLeaveRequest, OrganizationInviteRequest,
    OrganizationMemberRoleUpdateRequest
)
from app.shared.response import ServerResponse


class OrganizationController:
    def __init__(self, organization_service: OrganizationService):
        self.service = organization_service

    async def create_organization(self, db: AsyncSession, org_data: OrganizationCreateRequest, user_id: int) -> Dict[str, Any]:
        """Create a new organization"""
        result = await self.service.create_organization(db, org_data, user_id)
        return ServerResponse.success(result, "Organization created successfully").to_dict()

    async def get_organization(self, db: AsyncSession, organization_id: int) -> Dict[str, Any]:
        """Get organization by ID"""
        result = await self.service.get_organization_by_id(db, organization_id)
        return ServerResponse.success(result, "Organization retrieved successfully").to_dict()

    async def update_organization(self, db: AsyncSession, organization_id: int, org_data: OrganizationUpdateRequest) -> Dict[str, Any]:
        """Update organization"""
        result = await self.service.update_organization(db, organization_id, org_data)
        return ServerResponse.success(result, "Organization updated successfully").to_dict()

    async def list_organizations(self, db: AsyncSession, list_request: OrganizationListRequest, public: bool = False) -> Dict[str, Any]:
        """Get list of organizations with search, filter, sort, and pagination"""
        result = await self.service.list_organizations(db, list_request, public=public)
        return ServerResponse.success(result, "Organizations retrieved successfully").to_dict()

    async def join_organization(self, db: AsyncSession, user_id: int, join_request: OrganizationJoinRequest) -> Dict[str, Any]:
        """Join an organization"""
        result = await self.service.join_organization(db, user_id, join_request)
        return ServerResponse.success(result, "Successfully joined organization").to_dict()

    async def leave_organization(self, db: AsyncSession, user_id: int, leave_request: OrganizationLeaveRequest) -> Dict[str, Any]:
        """Leave an organization"""
        result = await self.service.leave_organization(db, user_id, leave_request)
        return ServerResponse.success(result, "Successfully left organization").to_dict()

    async def get_user_organizations(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Get organizations for a user"""
        result = await self.service.get_user_organizations(db, user_id)
        return ServerResponse.success(result, "User organizations retrieved successfully").to_dict()

    async def get_user_pending_requests(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Get user's pending join requests"""
        result = await self.service.get_user_pending_requests(db, user_id)
        return ServerResponse.success(result, "Pending requests retrieved successfully").to_dict()

    async def get_organization_members(self, db: AsyncSession, organization_id: int) -> Dict[str, Any]:
        """Get organization members"""
        result = await self.service.get_organization_members(db, organization_id)
        return ServerResponse.success(result, "Organization members retrieved successfully").to_dict()

    async def get_pending_invitations(self, db: AsyncSession, organization_id: int, user_id: int) -> Dict[str, Any]:
        """Get pending invitations for an organization (admin only)"""
        result = await self.service.get_pending_invitations(db, organization_id)
        return ServerResponse.success(result, "Pending invitations retrieved successfully").to_dict()

    async def accept_or_reject_invitation(
        self, 
        db: AsyncSession, 
        organization_id: int,
        member_id: int,
        action: str,
        admin_user_id: int
    ) -> Dict[str, Any]:
        """Accept or reject a pending invitation (admin only)"""
        result = await self.service.accept_or_reject_invitation(
            db, organization_id, member_id, action, admin_user_id
        )
        return ServerResponse.success(result, f"Invitation {action}ed successfully").to_dict()

    async def invite_member(
        self, db: AsyncSession, organization_id: int, invite_request: OrganizationInviteRequest, admin_user_id: int
    ) -> Dict[str, Any]:
        """Invite a user to join an organization (admin only)"""
        result = await self.service.invite_member(
            db, organization_id, invite_request, admin_user_id
        )
        return ServerResponse.success(result, "Member invited successfully").to_dict()

    async def update_member_role(
        self,
        db: AsyncSession,
        organization_id: int,
        member_id: int,
        role_request: OrganizationMemberRoleUpdateRequest,
        admin_user_id: int
    ) -> Dict[str, Any]:
        """Update organization member role (admin only)"""
        result = await self.service.update_member_role(
            db, organization_id, member_id, role_request.role, admin_user_id
        )
        return ServerResponse.success(result, "Member role updated successfully").to_dict()
