from typing import Any, Optional
from pydantic import BaseModel

from app.shared.constants import ServiceStatus


class ServerResponse(BaseModel):
    status: ServiceStatus
    message: str
    data: Optional[Any] = None

    @classmethod
    def success(cls, data: Any = None, message: str = "Operation successful") -> "ServerResponse":
        return cls(status=ServiceStatus.SUCCESS, message=message, data=data)

    @classmethod
    def failure(cls, message: str, data: Any = None) -> "ServerResponse":
        return cls(status=ServiceStatus.FAILURE, message=message, data=data)

    def to_dict(self) -> dict:
        return {
            "status": self.status.value,
            "message": self.message,
            "data": self.data,
        }
