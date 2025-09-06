from enum import Enum


class ServiceStatus(str, Enum):
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"


class UserRole(str, Enum):
    ADMIN = "ADMIN"
    USER = "USER"
    MODERATOR = "MODERATOR"


class TokenType(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"
