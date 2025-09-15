from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.organization.repository.organization import OrganizationRepository
from app.features.organization.models.organization import Organization
from app.features.organization.dto.request import (
    OrganizationCreateRequest, OrganizationUpdateRequest, OrganizationListRequest,
    OrganizationJoinRequest, OrganizationLeaveRequest
)
from app.features.organization.dto.response import (
    OrganizationResponse, OrganizationListResponse, OrganizationSimpleListResponse,
    OrganizationSimpleResponse, OrganizationJoinResponse, OrganizationLeaveResponse,
    OrganizationMemberResponse
)
from app.shared.pagination import create_paginated_response
from app.shared.exceptions import ServiceException
from app.core.transaction import transaction


class OrganizationService:
    def __init__(self, org_repository: OrganizationRepository):
        self.org_repo = org_repository

    def _to_organization_response(self, org: Organization) -> OrganizationResponse:
        """Convert organization model to response DTO"""
        return OrganizationResponse(
            id=org.id,
            name=org.name,
            description=org.description,
            email=org.email,
            is_active=org.is_active,
            is_blocked=org.is_blocked,
            created_at=org.created_at,
            updated_at=org.updated_at
        )

    async def create_organization(self, db: AsyncSession, org_data: OrganizationCreateRequest, user_id: int) -> OrganizationResponse:
        """Create a new organization and add creator as admin"""
        async with transaction(db):
            # Business logic: Check if name already exists
            existing_org = await self.org_repo.find_by_name(db, org_data.name)
            if existing_org:
                raise ServiceException("Organization name already exists", 409)

            # Business logic: Check if email already exists
            existing_email = await self.org_repo.find_by_email(db, org_data.email)
            if existing_email:
                raise ServiceException("Organization email already exists", 409)

            # Create organization
            org_dict = org_data.dict()
            org = await self.org_repo.create(db, org_dict)
            
            # Add creator as admin member with accepted status
            await self.org_repo.add_member(
                db, 
                organization_id=org.id, 
                user_id=user_id, 
                role="admin", 
                status="accepted"
            )
            
            return self._to_organization_response(org)

    async def get_organization_by_id(self, db: AsyncSession, organization_id: int) -> OrganizationResponse:
        """Get organization by ID"""
        org = await self.org_repo.find_by_id(db, organization_id)
        if not org:
            raise ServiceException("Organization not found", 404)
        
        return self._to_organization_response(org)

    async def update_organization(self, db: AsyncSession, organization_id: int, org_data: OrganizationUpdateRequest) -> OrganizationResponse:
        """Update organization"""
        async with transaction(db):
            # Business logic: Find organization
            org = await self.org_repo.find_by_id(db, organization_id)
            if not org:
                raise ServiceException("Organization not found", 404)
            
            # Business logic: Check for name conflicts if name is being updated
            if org_data.name is not None:
                existing_org = await self.org_repo.find_by_name(db, org_data.name)
                if existing_org and existing_org.id != organization_id:
                    raise ServiceException("Organization name already exists", 409)

            # Business logic: Check for email conflicts if email is being updated
            if org_data.email is not None:
                existing_email = await self.org_repo.find_by_email(db, org_data.email)
                if existing_email and existing_email.id != organization_id:
                    raise ServiceException("Organization email already exists", 409)

            # Update organization
            update_data = org_data.dict(exclude_unset=True)
            updated_org = await self.org_repo.update(db, org, update_data)
            return self._to_organization_response(updated_org)

    async def list_organizations(self, db: AsyncSession, list_request: OrganizationListRequest, public: bool = False) -> OrganizationListResponse | OrganizationSimpleListResponse:
        """Get list of organizations with search, filter, sort, and pagination"""
        organizations = await self.org_repo.list_organizations(db, list_request)
        total = await self.org_repo.count_organizations(db, list_request)
        
        if public:
            # Return only id and name for public endpoint
            org_responses = [
                OrganizationSimpleResponse(id=org.id, name=org.name) 
                for org in organizations
            ]
        else:
            org_responses = [self._to_organization_response(org) for org in organizations]
        
        paginated_data = create_paginated_response(
            items=org_responses,
            total=total,
            page=list_request.page,
            limit=list_request.limit,
            items_key="organizations"
        )
        
        if public:
            return OrganizationSimpleListResponse(**paginated_data)
        else:
            return OrganizationListResponse(**paginated_data)

    async def join_organization(self, db: AsyncSession, user_id: int, join_request: OrganizationJoinRequest) -> OrganizationJoinResponse:
        """Join an organization"""
        async with transaction(db):
            # Business logic: Check if organization exists
            org = await self.org_repo.find_by_id(db, join_request.organization_id)
            if not org:
                raise ServiceException("Organization not found", 404)
            
            if not org.is_active:
                raise ServiceException("Organization is not active", 400)
            
            if org.is_blocked:
                raise ServiceException("Organization is blocked", 400)

            # Business logic: Check if user is already a member
            existing_member = await self.org_repo.find_member(db, join_request.organization_id, user_id)
            if existing_member:
                if existing_member.is_active and existing_member.status == "accepted":
                    raise ServiceException("User is already an active member of this organization", 409)
                elif existing_member.is_active and existing_member.status == "pending":
                    raise ServiceException("You already have a pending request to join this organization", 409)
                else:
                    # Reactivate and update existing member record
                    existing_member.is_active = True
                    existing_member.status = "pending"
                    existing_member.role = "member"
                    member = await self.org_repo.update_member(db, existing_member)
            else:
                # Add user to organization with pending status
                member = await self.org_repo.add_member(db, join_request.organization_id, user_id, role="member", status="pending")
            
            return OrganizationJoinResponse(
                success=True,
                message=f"Successfully joined organization '{org.name}'",
                organization=self._to_organization_response(org)
            )

    async def leave_organization(self, db: AsyncSession, user_id: int, leave_request: OrganizationLeaveRequest) -> OrganizationLeaveResponse:
        """Leave an organization"""
        async with transaction(db):
            # Business logic: Check if organization exists
            org = await self.org_repo.find_by_id(db, leave_request.organization_id)
            if not org:
                raise ServiceException("Organization not found", 404)

            # Business logic: Check if user is a member
            member = await self.org_repo.find_member(db, leave_request.organization_id, user_id)
            if not member:
                raise ServiceException("User is not a member of this organization", 404)

            # Remove user from organization
            await self.org_repo.remove_member(db, member)
            
            return OrganizationLeaveResponse(
                success=True,
                message=f"Successfully left organization '{org.name}'"
            )

    async def get_user_organizations(self, db: AsyncSession, user_id: int) -> List[OrganizationResponse]:
        """Get organizations for a user"""
        organizations = await self.org_repo.get_user_organizations(db, user_id)
        return [self._to_organization_response(org) for org in organizations]
    
    async def get_user_pending_requests(self, db: AsyncSession, user_id: int) -> List[OrganizationMemberResponse]:
        """Get user's pending join requests"""
        from app.features.organization.dto.response import OrganizationMemberUserResponse
        
        members = await self.org_repo.get_user_pending_requests(db, user_id)
        return [
            OrganizationMemberResponse(
                id=member.id,
                organization_id=member.organization_id,
                user_id=member.user_id,
                role=member.role,
                status=member.status,
                joined_at=member.joined_at,
                invited_at=member.invited_at,
                is_active=member.is_active,
                user=OrganizationMemberUserResponse(
                    id=member.user.id,
                    email=member.user.email,
                    username=member.user.username,
                    first_name=member.user.first_name,
                    last_name=member.user.last_name,
                    is_active=member.user.is_active,
                    is_verified=member.user.is_verified,
                    phone_number=member.user.phone_number
                ) if member.user else None
            )
            for member in members
        ]

    async def get_organization_members(self, db: AsyncSession, organization_id: int) -> List[OrganizationMemberResponse]:
        """Get organization members"""
        from app.features.organization.dto.response import OrganizationMemberUserResponse
        
        members = await self.org_repo.get_organization_members(db, organization_id)
        return [
            OrganizationMemberResponse(
                id=member.id,
                organization_id=member.organization_id,
                user_id=member.user_id,
                role=member.role,
                status=member.status,
                joined_at=member.joined_at,
                invited_at=member.invited_at,
                is_active=member.is_active,
                user=OrganizationMemberUserResponse(
                    id=member.user.id,
                    email=member.user.email,
                    username=member.user.username,
                    first_name=member.user.first_name,
                    last_name=member.user.last_name,
                    is_active=member.user.is_active,
                    is_verified=member.user.is_verified,
                    phone_number=member.user.phone_number
                ) if member.user else None
            )
            for member in members
        ]
    
    async def get_pending_invitations(self, db: AsyncSession, organization_id: int) -> List[OrganizationMemberResponse]:
        """Get pending invitations for an organization"""
        from app.features.organization.dto.response import OrganizationMemberUserResponse
        
        members = await self.org_repo.get_pending_invitations(db, organization_id)
        return [
            OrganizationMemberResponse(
                id=member.id,
                organization_id=member.organization_id,
                user_id=member.user_id,
                role=member.role,
                status=member.status,
                joined_at=member.joined_at,
                invited_at=member.invited_at,
                is_active=member.is_active,
                user=OrganizationMemberUserResponse(
                    id=member.user.id,
                    email=member.user.email,
                    username=member.user.username,
                    first_name=member.user.first_name,
                    last_name=member.user.last_name,
                    is_active=member.user.is_active,
                    is_verified=member.user.is_verified,
                    phone_number=member.user.phone_number
                ) if member.user else None
            )
            for member in members
        ]
    
    async def accept_or_reject_invitation(
        self, 
        db: AsyncSession, 
        organization_id: int,
        member_id: int,
        action: str,
        admin_user_id: int
    ):
        """Accept or reject a pending invitation (admin only)"""
        from app.features.organization.dto.response import OrganizationInvitationActionResponse
        
        async with transaction(db):
            # Check if admin is actually an admin of the organization
            admin_member = await self.org_repo.find_member(db, organization_id, admin_user_id)
            if not admin_member or admin_member.role != "admin" or not admin_member.is_active:
                raise ServiceException("Only organization admins can accept/reject invitations", 403)
            
            # Get the member invitation
            member = await self.org_repo.find_member_by_id(db, member_id)
            if not member:
                raise ServiceException("Invitation not found", 404)
            
            if member.organization_id != organization_id:
                raise ServiceException("Invitation does not belong to this organization", 400)
            
            if member.status != "pending":
                raise ServiceException(f"Invitation is already {member.status}", 400)
            
            # Update status
            if action == "accept":
                member.status = "accepted"
                member.joined_at = datetime.utcnow()
            elif action == "reject":
                member.status = "rejected"
            else:
                raise ServiceException("Invalid action. Must be 'accept' or 'reject'", 400)
            
            await self.org_repo.update_member(db, member)
            
            # Refresh to get user data
            await db.refresh(member, ['user'])
            
            from app.features.organization.dto.response import OrganizationMemberUserResponse
            
            return OrganizationInvitationActionResponse(
                success=True,
                message=f"Invitation {action}ed successfully",
                member=OrganizationMemberResponse(
                    id=member.id,
                    organization_id=member.organization_id,
                    user_id=member.user_id,
                    role=member.role,
                    status=member.status,
                    joined_at=member.joined_at,
                    invited_at=member.invited_at,
                    is_active=member.is_active,
                    user=OrganizationMemberUserResponse(
                        id=member.user.id,
                        email=member.user.email,
                        username=member.user.username,
                        first_name=member.user.first_name,
                        last_name=member.user.last_name,
                        is_active=member.user.is_active,
                        is_verified=member.user.is_verified,
                        phone_number=member.user.phone_number
                    ) if member.user else None
                )
            )
    
    async def invite_member(
        self, db: AsyncSession, organization_id: int, invite_request, admin_user_id: int
    ):
        """Invite a user to join an organization (admin only)"""
        from app.features.organization.dto.response import OrganizationMemberResponse, OrganizationMemberUserResponse
        from app.features.user.repository.user import UserRepository
        
        async with transaction(db):
            # Check if admin is actually an admin of the organization
            admin_member = await self.org_repo.find_member(db, organization_id, admin_user_id)
            if not admin_member or admin_member.role != "admin" or admin_member.status != "accepted":
                raise ServiceException("Only organization admins can invite members", 403)
            
            # Check if organization exists and is active
            org = await self.org_repo.find_by_id(db, organization_id)
            if not org:
                raise ServiceException("Organization not found", 404)
            if not org.is_active:
                raise ServiceException("Organization is not active", 400)
            if org.is_blocked:
                raise ServiceException("Organization is blocked", 400)
            
            # Check if user exists
            user_repo = UserRepository()
            user = await user_repo.find_by_id(db, invite_request.user_id)
            if not user:
                raise ServiceException("User not found", 404)
            
            # Check if user is already a member
            existing_member = await self.org_repo.find_member(db, organization_id, invite_request.user_id)
            if existing_member:
                if existing_member.is_active and existing_member.status == "accepted":
                    raise ServiceException("User is already an active member of this organization", 409)
                elif existing_member.is_active and existing_member.status == "pending":
                    raise ServiceException("User already has a pending invitation", 409)
                else:
                    # Reactivate existing member record
                    existing_member.is_active = True
                    existing_member.status = "pending"
                    existing_member.role = invite_request.role
                    member = await self.org_repo.update_member(db, existing_member)
            else:
                # Add user to organization with pending status
                member = await self.org_repo.add_member(
                    db, 
                    organization_id=organization_id, 
                    user_id=invite_request.user_id, 
                    role=invite_request.role, 
                    status="pending"
                )
            
            # Refresh to get user data
            await db.refresh(member, ['user'])
            
            return OrganizationMemberResponse(
                id=member.id,
                organization_id=member.organization_id,
                user_id=member.user_id,
                role=member.role,
                status=member.status,
                joined_at=member.joined_at,
                invited_at=member.invited_at,
                is_active=member.is_active,
                user=OrganizationMemberUserResponse(
                    id=member.user.id,
                    email=member.user.email,
                    username=member.user.username,
                    first_name=member.user.first_name,
                    last_name=member.user.last_name,
                    is_active=member.user.is_active,
                    is_verified=member.user.is_verified,
                    phone_number=member.user.phone_number
                ) if member.user else None
            )
    
    async def update_member_role(
        self,
        db: AsyncSession,
        organization_id: int,
        member_id: int,
        new_role: str,
        admin_user_id: int
    ):
        """Update organization member role (admin only)"""
        from app.features.organization.dto.response import OrganizationMemberResponse, OrganizationMemberUserResponse
        
        async with transaction(db):
            # Check if admin is actually an admin of the organization
            admin_member = await self.org_repo.find_member(db, organization_id, admin_user_id)
            if not admin_member or admin_member.role != "admin" or not admin_member.is_active:
                raise ServiceException("Only organization admins can update member roles", 403)
            
            # Get the member to update
            member = await self.org_repo.find_member_by_id(db, member_id)
            if not member:
                raise ServiceException("Member not found", 404)
            
            if member.organization_id != organization_id:
                raise ServiceException("Member does not belong to this organization", 400)
            
            # Prevent admin from changing their own role
            if member.user_id == admin_user_id:
                raise ServiceException("Cannot change your own role", 400)
            
            # Update role
            member.role = new_role
            await self.org_repo.update_member(db, member)
            
            # Refresh to get user data
            await db.refresh(member, ['user'])
            
            return OrganizationMemberResponse(
                id=member.id,
                organization_id=member.organization_id,
                user_id=member.user_id,
                role=member.role,
                status=member.status,
                joined_at=member.joined_at,
                invited_at=member.invited_at,
                is_active=member.is_active,
                user=OrganizationMemberUserResponse(
                    id=member.user.id,
                    email=member.user.email,
                    username=member.user.username,
                    first_name=member.user.first_name,
                    last_name=member.user.last_name,
                    is_active=member.user.is_active,
                    is_verified=member.user.is_verified,
                    phone_number=member.user.phone_number
                ) if member.user else None
            )
