from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, validator


class NotificationStatus(str, Enum):
    """Lifecycle states for a notification."""

    PENDING = "pending"
    SCHEDULED = "scheduled"
    SENT = "sent"
    FAILED = "failed"


class NotificationBase(BaseModel):
    title: str = Field(
        ..., max_length=255, description="Short headline displayed to the user"
    )
    body: str = Field(
        ..., max_length=1024, description="Body message of the notification"
    )
    target_token: str = Field(
        ..., max_length=512, description="Push token or target identifier"
    )
    data: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional payload data"
    )
    scheduled_for: Optional[datetime] = Field(
        default=None,
        description="Optional ISO timestamp to send the notification later",
    )

    @validator("scheduled_for", pre=True)
    def _cast_scheduled_for(cls, value: Optional[Any]) -> Optional[datetime]:
        if value is None:
            return value
        if isinstance(value, datetime):
            dt = value
        else:
            if isinstance(value, str) and value.endswith("Z"):
                value = value.replace("Z", "+00:00")
            dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)


class NotificationCreate(NotificationBase):
    """Input payload for creating a notification."""


class Notification(NotificationBase):
    id: str = Field(..., description="Notification identifier")
    created_at: datetime = Field(..., description="Creation timestamp in UTC")
    status: NotificationStatus = Field(
        ..., description="Delivery status of the notification"
    )
    last_error: Optional[str] = Field(
        default=None, description="Last error message if delivery failed"
    )

    class Config:
        orm_mode = True
        json_encoders = {datetime: lambda dt: dt.astimezone(timezone.utc).isoformat()}
