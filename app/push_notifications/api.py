from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter, HTTPException, Query, status

from .models import Notification, NotificationCreate, NotificationStatus
from .service import (NotificationAlreadySentError, NotificationDeliveryError,
                      NotificationNotFoundError, NotificationNotReadyError,
                      NotificationServiceError, create_notification,
                      get_notification, list_notifications, send_notification)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/notifications", tags=["notifications"])


async def _dispatch_in_background(notification_id: str) -> None:
    try:
        await send_notification(notification_id)
    except NotificationServiceError as exc:  # pragma: no cover - logging side-effect
        logger.warning("Background delivery failed for %s: %s", notification_id, exc)


@router.post("", response_model=Notification, status_code=status.HTTP_201_CREATED)
async def create_notification_endpoint(
    payload: NotificationCreate,
    dispatch_immediately: bool = Query(
        True,
        description="Whether to dispatch the notification right after creation "
        "(ignored if the notification is scheduled for the future)",
    ),
) -> Notification:
    notification = create_notification(payload)

    should_dispatch = (
        dispatch_immediately and notification.status == NotificationStatus.PENDING
    )

    if should_dispatch:
        # Run the delivery in the background to keep the request responsive
        asyncio.create_task(_dispatch_in_background(notification.id))

    return notification


@router.get("", response_model=list[Notification])
async def list_notifications_endpoint() -> list[Notification]:
    return list_notifications()


@router.get("/{notification_id}", response_model=Notification)
async def get_notification_endpoint(notification_id: str) -> Notification:
    try:
        return get_notification(notification_id)
    except NotificationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc


@router.post("/{notification_id}/send", response_model=Notification)
async def send_notification_endpoint(notification_id: str) -> Notification:
    try:
        return await send_notification(notification_id)
    except NotificationNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except NotificationAlreadySentError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
    except NotificationNotReadyError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
    except NotificationDeliveryError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)
        ) from exc
