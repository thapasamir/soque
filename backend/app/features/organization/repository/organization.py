from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, func
import logging

from app.features.organization.models.organization import Organization, OrganizationMember
from app.features.organization.dto.request import (
    OrganizationCreateRequest, OrganizationUpdateRequest, OrganizationListRequest
)
from app.shared.exceptions import ServiceException

logger = logging.getLogger(__name__)


class OrganizationRepository:
    """
    Repository for Organization database operations.
    
    Note: This repository does NOT handle transactions (commit/rollback).
    Transaction management should be handled at the service layer.
    All methods accept a database session as a parameter for consistency.
    """

    async def find_by_id(self, db: AsyncSession, organization_id: int) -> Optional[Organization]:
        """Find organization by ID"""
        result = await db.execute(select(Organization).where(Organization.id == organization_id))
        return result.scalar_one_or_none()

    async def find_by_name(self, db: AsyncSession, name: str) -> Optional[Organization]:
        """Find organization by name"""
        result = await db.execute(select(Organization).where(Organization.name == name))
        return result.scalar_one_or_none()

    async def find_by_email(self, db: AsyncSession, email: str) -> Optional[Organization]:
        """Find organization by email"""
        result = await db.execute(select(Organization).where(Organization.email == email))
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, org_data: dict) -> Organization:
        """
        Create new organization (pure data operation).
        
        Args:
            db: Database session
            org_data: Dictionary with organization fields
            
        Returns:
            Created organization object
        """
        db_org = Organization(**org_data)
        db.add(db_org)
        await db.flush()
        await db.refresh(db_org)
        return db_org

    async def update(self, db: AsyncSession, organization: Organization, update_data: dict) -> Organization:
        """
        Update organization information (pure data operation).
        
        Args:
            db: Database session
            organization: Organization object to update
            update_data: Dictionary of fields to update
            
        Returns:
            Updated organization object
        """
        for field, value in update_data.items():
            setattr(organization, field, value)

        db.add(organization)
        await db.flush()
        await db.refresh(organization)
        return organization

    async def list_organizations(self, db: AsyncSession, list_request: OrganizationListRequest) -> List[Organization]:
        """Get list of organizations with search, filter, sort, and pagination"""
        query = select(Organization)
        
        # Build where conditions
        conditions = []
        
        # Search condition
        if list_request.search:
            search_term = list_request.search.lower()
            conditions.append(
                or_(
                    func.lower(Organization.name).contains(search_term),
                    func.lower(Organization.description).contains(search_term)
                )
            )
        
        # Filter conditions
        if list_request.is_active is not None:
            conditions.append(Organization.is_active == list_request.is_active)
        
        if list_request.is_blocked is not None:
            conditions.append(Organization.is_blocked == list_request.is_blocked)
        
        # Apply conditions
        if conditions:
            query = query.where(and_(*conditions))
        
        # Sorting
        sort_column = getattr(Organization, list_request.sort_by, Organization.created_at)
        if list_request.sort_order.lower() == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        
        # Pagination
        query = query.limit(list_request.limit).offset(list_request.offset)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def count_organizations(self, db: AsyncSession, list_request: OrganizationListRequest) -> int:
        """Count organizations with same filters as list"""
        query = select(func.count(Organization.id))
        
        # Build where conditions (same as list_organizations)
        conditions = []
        
        if list_request.search:
            search_term = list_request.search.lower()
            conditions.append(
                or_(
                    func.lower(Organization.name).contains(search_term),
                    func.lower(Organization.description).contains(search_term)
                )
            )
        
        if list_request.is_active is not None:
            conditions.append(Organization.is_active == list_request.is_active)
        
        if list_request.is_blocked is not None:
            conditions.append(Organization.is_blocked == list_request.is_blocked)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await db.execute(query)
        return result.scalar()

    # Organization Member operations
    async def find_member(self, db: AsyncSession, organization_id: int, user_id: int) -> Optional[OrganizationMember]:
        """Find organization member"""
        result = await db.execute(
            select(OrganizationMember)
            .where(
                and_(
                    OrganizationMember.organization_id == organization_id,
                    OrganizationMember.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none()

    async def add_member(self, db: AsyncSession, organization_id: int, user_id: int, role: str = "member", status: str = "pending") -> OrganizationMember:
        """
        Add member to organization (pure data operation).
        
        Args:
            db: Database session
            organization_id: ID of organization
            user_id: ID of user to add
            role: Member role (default: "member")
            status: Member status - "pending", "accepted", or "rejected" (default: "pending")
            
        Returns:
            Created organization member object
        """
        member = OrganizationMember(
            organization_id=organization_id,
            user_id=user_id,
            role=role,
            status=status
        )
        db.add(member)
        await db.flush()
        await db.refresh(member)
        return member

    async def remove_member(self, db: AsyncSession, member: OrganizationMember) -> OrganizationMember:
        """
        Remove (deactivate) member from organization (pure data operation).
        
        Args:
            db: Database session
            member: OrganizationMember object to remove
            
        Returns:
            Updated organization member object
        """
        member.is_active = False
        db.add(member)
        await db.flush()
        await db.refresh(member)
        return member

    async def get_organization_members(self, db: AsyncSession, organization_id: int) -> List[OrganizationMember]:
        """Get organization members (only accepted members) with user data"""
        from sqlalchemy.orm import selectinload
        
        result = await db.execute(
            select(OrganizationMember)
            .options(selectinload(OrganizationMember.user))
            .where(
                and_(
                    OrganizationMember.organization_id == organization_id,
                    OrganizationMember.is_active == True,
                    OrganizationMember.status == "accepted"
                )
            )
        )
        return result.scalars().all()

    async def get_user_organizations(self, db: AsyncSession, user_id: int) -> List[Organization]:
        """Get organizations for a user (only accepted memberships)"""
        # Debug: Check all memberships first
        from app.features.organization.models.organization import OrganizationMember
        all_memberships = await db.execute(
            select(OrganizationMember)
            .where(OrganizationMember.user_id == user_id)
        )
        all_members = all_memberships.scalars().all()
        logger.debug(f"User {user_id} has {len(all_members)} total memberships")
        for member in all_members:
            logger.debug(f"  - Org {member.organization_id}: role={member.role}, status={member.status}, is_active={member.is_active}")
        
        result = await db.execute(
            select(Organization)
            .join(OrganizationMember)
            .where(
                and_(
                    OrganizationMember.user_id == user_id,
                    OrganizationMember.is_active == True,
                    OrganizationMember.status == "accepted",
                    Organization.is_active == True
                )
            )
        )
        orgs = result.scalars().all()
        logger.debug(f"User {user_id} has {len(orgs)} accepted organizations")
        return orgs
    
    async def get_user_pending_requests(self, db: AsyncSession, user_id: int) -> List[OrganizationMember]:
        """Get user's pending join requests (memberships with status='pending')"""
        from sqlalchemy.orm import selectinload
        
        result = await db.execute(
            select(OrganizationMember)
            .options(selectinload(OrganizationMember.organization))
            .where(
                and_(
                    OrganizationMember.user_id == user_id,
                    OrganizationMember.is_active == True,
                    OrganizationMember.status == "pending"
                )
            )
        )
        return result.scalars().all()
    
    async def get_pending_invitations(self, db: AsyncSession, organization_id: int) -> List[OrganizationMember]:
        """Get pending invitations for an organization with user data"""
        from sqlalchemy.orm import selectinload
        
        result = await db.execute(
            select(OrganizationMember)
            .options(selectinload(OrganizationMember.user))
            .where(
                and_(
                    OrganizationMember.organization_id == organization_id,
                    OrganizationMember.status == "pending",
                    OrganizationMember.is_active == True
                )
            )
        )
        return result.scalars().all()
    
    async def find_member_by_id(self, db: AsyncSession, member_id: int) -> Optional[OrganizationMember]:
        """Find organization member by ID with user data"""
        from sqlalchemy.orm import selectinload
        
        result = await db.execute(
            select(OrganizationMember)
            .options(selectinload(OrganizationMember.user))
            .where(OrganizationMember.id == member_id)
        )
        return result.scalar_one_or_none()
    
    async def update_member(self, db: AsyncSession, member: OrganizationMember) -> OrganizationMember:
        """
        Update organization member (pure data operation).
        
        Args:
            db: Database session
            member: OrganizationMember object to update
            
        Returns:
            Updated organization member object
        """
        db.add(member)
        await db.flush()
        await db.refresh(member)
        return member
