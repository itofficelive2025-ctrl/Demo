from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import List

from . import database
from .models import Notification, NotificationCreate, NotificationStatus
from .push import get_notification_sender


class NotificationServiceError(Exception):
    """Base class for service errors."""


class NotificationNotFoundError(NotificationServiceError):
    """Raised when a notification could not be located."""


class NotificationAlreadySentError(NotificationServiceError):
    """Raised when attempting to send an already delivered notification."""


class NotificationNotReadyError(NotificationServiceError):
    """Raised when a notification is not ready to be dispatched."""


class NotificationDeliveryError(NotificationServiceError):
    """Raised when the external push provider rejects the notification."""


def create_notification(payload: NotificationCreate) -> Notification:
    """Create and persist a notification."""

    database.init_db()
    return database.create_notification(payload)


def list_notifications() -> List[Notification]:
    database.init_db()
    return database.list_notifications()


def get_notification(notification_id: str) -> Notification:
    database.init_db()
    notification = database.get_notification(notification_id)
    if notification is None:
        raise NotificationNotFoundError(
            f"Notification '{notification_id}' was not found"
        )
    return notification


def _assert_ready_to_send(notification: Notification) -> None:
    if notification.status == NotificationStatus.SENT:
        raise NotificationAlreadySentError(
            f"Notification '{notification.id}' has already been delivered"
        )
    if (
        notification.status == NotificationStatus.SCHEDULED
        and notification.scheduled_for
    ):
        now = datetime.now(timezone.utc)
        if notification.scheduled_for > now:
            raise NotificationNotReadyError(
                f"Notification '{notification.id}' is scheduled for {notification.scheduled_for.isoformat()}"
            )


def _update_status(
    notification_id: str, status: NotificationStatus, error: str | None
) -> Notification:
    updated = database.update_notification_status(notification_id, status, error)
    if updated is None:
        raise NotificationNotFoundError(
            f"Notification '{notification_id}' was not found"
        )
    return updated


async def send_notification(notification_id: str) -> Notification:
    """Send a notification using the configured delivery backend."""

    notification = get_notification(notification_id)
    _assert_ready_to_send(notification)

    sender = get_notification_sender()

    try:
        await sender.send(notification)
    except (
        Exception
    ) as exc:  # pragma: no cover - defensive, depends on external services
        updated = _update_status(notification.id, NotificationStatus.FAILED, str(exc))
        raise NotificationDeliveryError(str(exc)) from exc
    else:
        return _update_status(notification.id, NotificationStatus.SENT, None)


def send_notification_sync(notification_id: str) -> Notification:
    """Synchronous wrapper around :func:`send_notification`."""

    return asyncio.run(send_notification(notification_id))
