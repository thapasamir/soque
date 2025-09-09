"""
Permission definitions and constants
"""
from enum import Enum


class Permission(str, Enum):
    """Permission types"""
    # Post permissions
    POST_CREATE = "post:create"
    POST_READ = "post:read"
    POST_UPDATE = "post:update"
    POST_DELETE = "post:delete"
    POST_PUBLISH = "post:publish"
    
    # Organization permissions
    ORG_MANAGE = "organization:manage"
    ORG_INVITE = "organization:invite"
    ORG_MEMBER_MANAGE = "organization:member:manage"


class Role(str, Enum):
    """User roles within organizations"""
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"


# Role-based permission mapping
ROLE_PERMISSIONS = {
    Role.ADMIN: [
        Permission.POST_CREATE,
        Permission.POST_READ,
        Permission.POST_UPDATE,
        Permission.POST_DELETE,
        Permission.POST_PUBLISH,
        Permission.ORG_MANAGE,
        Permission.ORG_INVITE,
        Permission.ORG_MEMBER_MANAGE,
    ],
    Role.MEMBER: [
        Permission.POST_CREATE,
        Permission.POST_READ,
        Permission.POST_UPDATE,  # Only own posts
        Permission.POST_DELETE,  # Only own posts
        Permission.POST_PUBLISH,
    ],
    Role.VIEWER: [
        Permission.POST_READ,  # Read-only access
    ],
}


def get_permissions_for_role(role: str) -> list[Permission]:
    """Get permissions for a given role"""
    role_enum = Role(role.lower())
    return ROLE_PERMISSIONS.get(role_enum, [])


def has_permission(role: str, permission: Permission) -> bool:
    """Check if a role has a specific permission"""
    permissions = get_permissions_for_role(role)
    return permission in permissions

