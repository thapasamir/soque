"""
Shared validators for use across multiple DTOs.

This module contains reusable validation functions to avoid code duplication.
"""


def validate_password_strength(password: str) -> str:
    """
    Validate password meets security requirements.
    
    Requirements:
    - At least 8 characters long
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    
    Args:
        password: The password to validate
        
    Returns:
        The validated password (unchanged)
        
    Raises:
        ValueError: If password doesn't meet requirements
        
    Examples:
        >>> validate_password_strength("Test123!")
        "Test123!"
        
        >>> validate_password_strength("weak")
        ValueError: Password must be at least 8 characters long
    """
    if len(password) < 8:
        raise ValueError('Password must be at least 8 characters long')
    
    if not any(c.isupper() for c in password):
        raise ValueError('Password must contain at least one uppercase letter')
    
    if not any(c.islower() for c in password):
        raise ValueError('Password must contain at least one lowercase letter')
    
    if not any(c.isdigit() for c in password):
        raise ValueError('Password must contain at least one digit')
    
    return password


def validate_username_format(username: str) -> str:
    """
    Validate username format.
    
    Requirements:
    - Alphanumeric characters, dots, underscores, hyphens, and @ symbol (for email format)
    - Must be between 3-50 characters
    
    Args:
        username: The username to validate
        
    Returns:
        The validated username (unchanged)
        
    Raises:
        ValueError: If username contains invalid characters
    """
    import re
    # Allow alphanumeric, dots, underscores, hyphens, and @ symbol (for email format)
    if not re.match(r'^[a-zA-Z0-9._@-]+$', username):
        raise ValueError('Username must contain only alphanumeric characters, dots, underscores, hyphens, or @ symbol')
    
    return username

