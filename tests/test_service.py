from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from push_notifications import models, service
from push_notifications.database import init_db
from push_notifications.push import reset_notification_sender


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    db_path = tmp_path / "notifications.db"
    monkeypatch.setenv("PUSH_NOTIFICATIONS_DB_PATH", str(db_path))
    reset_notification_sender()
    init_db()
    yield
    if db_path.exists():
        db_path.unlink()


def test_create_and_retrieve_notification():
    payload = models.NotificationCreate(
        title="Hello",
        body="World",
        target_token="device-token",
        data={"foo": "bar"},
    )

    created = service.create_notification(payload)
    stored = service.get_notification(created.id)

    assert created.id == stored.id
    assert stored.status == models.NotificationStatus.PENDING
    notifications = service.list_notifications()
    assert notifications
    assert notifications[0].id == created.id


@pytest.mark.asyncio
async def test_send_notification_marks_as_sent():
    payload = models.NotificationCreate(
        title="Immediate",
        body="Dispatch",
        target_token="device-token",
    )

    created = service.create_notification(payload)
    sent = await service.send_notification(created.id)

    assert sent.status == models.NotificationStatus.SENT
    refreshed = service.get_notification(created.id)
    assert refreshed.status == models.NotificationStatus.SENT


@pytest.mark.asyncio
async def test_scheduled_notification_cannot_be_sent_before_time():
    future_time = datetime.now(timezone.utc) + timedelta(hours=1)
    payload = models.NotificationCreate(
        title="Future",
        body="Wait for it",
        target_token="device-token",
        scheduled_for=future_time,
    )

    created = service.create_notification(payload)

    with pytest.raises(service.NotificationNotReadyError):
        await service.send_notification(created.id)


@pytest.mark.asyncio
async def test_failed_delivery_updates_status(monkeypatch):
    payload = models.NotificationCreate(
        title="Boom",
        body="This will fail",
        target_token="device-token",
    )

    created = service.create_notification(payload)

    class FailingSender:
        async def send(
            self, notification
        ):  # pragma: no cover - specific to failure path
            raise RuntimeError("provider failure")

    monkeypatch.setattr(service, "get_notification_sender", lambda: FailingSender())

    with pytest.raises(service.NotificationDeliveryError):
        await service.send_notification(created.id)

    refreshed = service.get_notification(created.id)
    assert refreshed.status == models.NotificationStatus.FAILED
    assert refreshed.last_error is not None
