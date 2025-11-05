from __future__ import annotations

import logging
import os
from typing import Protocol

import httpx

from .models import Notification

logger = logging.getLogger(__name__)

_FCM_ENDPOINT = "https://fcm.googleapis.com/fcm/send"


class NotificationSender(Protocol):
    async def send(self, notification: Notification) -> None:
        ...


class ConsoleNotificationSender:
    """Fallback sender that simply logs the notification payload."""

    async def send(self, notification: Notification) -> None:
        logger.info(
            "[dry-run] Push notification %s -> %s | %s",
            notification.id,
            notification.target_token,
            notification.title,
        )


class FCMNotificationSender:
    """Firebase Cloud Messaging implementation."""

    def __init__(self, server_key: str, timeout: float = 10.0) -> None:
        self._server_key = server_key
        self._timeout = timeout

    async def send(self, notification: Notification) -> None:
        payload = {
            "to": notification.target_token,
            "notification": {
                "title": notification.title,
                "body": notification.body,
            },
        }
        if notification.data:
            payload["data"] = notification.data

        headers = {
            "Authorization": f"key={self._server_key}",
            "Content-Type": "application/json",
        }

        async with httpx.AsyncClient(timeout=self._timeout) as client:
            response = await client.post(_FCM_ENDPOINT, json=payload, headers=headers)

        if response.status_code >= 400:
            raise RuntimeError(
                f"FCM request failed with status {response.status_code}: {response.text}"
            )


_sender: NotificationSender | None = None


def get_notification_sender() -> NotificationSender:
    global _sender
    if _sender is not None:
        return _sender

    server_key = os.getenv("FCM_SERVER_KEY")
    dry_run_flag = os.getenv("PUSH_NOTIFICATIONS_DRY_RUN", "false").lower()
    dry_run = dry_run_flag in {"1", "true", "yes", "on"}

    if server_key and not dry_run:
        logger.info("Using Firebase Cloud Messaging sender")
        _sender = FCMNotificationSender(server_key)
    else:
        if server_key and dry_run:
            logger.info("Dry-run mode enabled; using console sender instead of FCM")
        elif not server_key:
            logger.info("FCM server key not configured; using console sender")
        _sender = ConsoleNotificationSender()

    return _sender


def reset_notification_sender() -> None:
    """Reset the cached sender instance (useful for tests)."""

    global _sender
    _sender = None
