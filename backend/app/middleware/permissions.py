"""
Permission-based access control middleware
"""
from typing import Optional, List
from fastapi import HTTPException, status, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_db
from app.core.permissions import Permission, Role, has_permission
from app.middleware.auth import get_current_user
from app.features.organization.repository.organization import OrganizationRepository


async def get_user_organization_role(
    user_id: int,
    organization_id: Optional[int],
    db: AsyncSession
) -> Optional[str]:
    """
    Get user's role in an organization.
    Returns None if user is not a member or membership is not accepted.
    """
    if not organization_id:
        return None
    
    org_repo = OrganizationRepository()
    member = await org_repo.find_member(db, organization_id, user_id)
    
    if not member or not member.is_active or member.status != "accepted":
        return None
    
    return member.role


def require_permission(permission: Permission, organization_id: Optional[int] = None):
    """
    Dependency factory to require a specific permission.
    
    Args:
        permission: The permission required
        organization_id: Optional organization_id to check. If None, will be extracted from request.
                         If provided, will check permissions for that organization.
    """
    async def permission_checker(
        current_user = Depends(get_current_user),
        request: Request = None,
        db: AsyncSession = Depends(get_async_db)
    ):
        # Extract organization_id from request if not provided
        org_id = organization_id
        
        if not org_id and request:
            # Try to get from query params
            if hasattr(request, 'query_params'):
                org_id = request.query_params.get('organization_id')
                if org_id:
                    try:
                        org_id = int(org_id)
                    except (ValueError, TypeError):
                        org_id = None
            
            # Try to get from path params
            if not org_id and hasattr(request, 'path_params'):
                org_id = request.path_params.get('organization_id')
                if org_id:
                    try:
                        org_id = int(org_id)
                    except (ValueError, TypeError):
                        org_id = None
            
            # Try to get from request body (for POST/PUT requests)
            if not org_id and request.method in ['POST', 'PUT', 'PATCH']:
                try:
                    body = await request.json()
                    org_id = body.get('organization_id')
                    if org_id:
                        try:
                            org_id = int(org_id)
                        except (ValueError, TypeError):
                            org_id = None
                except:
                    pass
        
        # If organization_id is provided, enforce organization-based permissions
        # If no organization_id, allow (for personal resources)
        if org_id:
            # Get user's role in the organization
            user_role = await get_user_organization_role(current_user.id, org_id, db)
            
            # If user has no organization role, deny access
            if not user_role:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission denied: {permission.value}. User must be an accepted member of this organization."
                )
            
            # Check if user's role has the required permission
            if not has_permission(user_role, permission):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Permission denied: {permission.value}. Required role: admin"
                )
            
            # Store user role in request state for use in route handlers
            if request:
                request.state.user_role = user_role
                request.state.organization_id = org_id
        else:
            # No organization - allow (for personal resources)
            if request:
                request.state.user_role = None
                request.state.organization_id = None
        
        return current_user
    
    return permission_checker


async def check_resource_access(
    resource_owner_id: int,
    resource_organization_id: Optional[int],
    user_id: int,
    user_role: Optional[str],
    user_organization_id: Optional[int],
    require_admin_for_org: bool = True
) -> bool:
    """
    Check if user can access a resource.
    
    Args:
        resource_owner_id: ID of user who owns the resource
        resource_organization_id: Organization ID of the resource (None for personal)
        user_id: ID of user trying to access
        user_role: Role of user in organization (None if not in org)
        user_organization_id: Organization ID user belongs to
        require_admin_for_org: If True, requires admin role for org resources
        
    Returns:
        True if access allowed, False otherwise
    """
    # User can always access their own resources
    if resource_owner_id == user_id:
        return True
    
    # If resource is personal (no organization), only owner can access
    if not resource_organization_id:
        return False
    
    # If user is not in an organization, cannot access org resources
    if not user_organization_id or not user_role:
        return False
    
    # Resource must be in same organization
    if resource_organization_id != user_organization_id:
        return False
    
    # Admin can access any resource in their organization
    if user_role == Role.ADMIN.value:
        return True
    
    # If require_admin_for_org is False, members can access org resources
    if not require_admin_for_org:
        return True
    
    return False

