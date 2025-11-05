from __future__ import annotations

import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, List, Optional
from uuid import uuid4

from .models import Notification, NotificationCreate, NotificationStatus


def _db_path() -> Path:
    override = os.getenv("PUSH_NOTIFICATIONS_DB_PATH")
    if override:
        return Path(override).expanduser().resolve()
    return (Path(__file__).resolve().parent / "notifications.db").resolve()


def init_db() -> None:
    """Initialise the SQLite database if it does not already exist."""

    db_path = _db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS notifications (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                target_token TEXT NOT NULL,
                data TEXT NULL,
                scheduled_for TEXT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL,
                last_error TEXT NULL
            )
            """
        )
        connection.commit()


@contextmanager
def _get_connection() -> Iterator[sqlite3.Connection]:
    db_path = _db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
    finally:
        connection.close()


def _parse_datetime(value: Optional[str]) -> Optional[datetime]:
    if value is None:
        return None
    if value.endswith("Z"):
        value = value.replace("Z", "+00:00")
    return datetime.fromisoformat(value)


def _row_to_notification(row: sqlite3.Row) -> Notification:
    return Notification(
        id=row["id"],
        title=row["title"],
        body=row["body"],
        target_token=row["target_token"],
        data=json.loads(row["data"]) if row["data"] else None,
        scheduled_for=_parse_datetime(row["scheduled_for"]),
        created_at=_parse_datetime(row["created_at"]).astimezone(timezone.utc),
        status=NotificationStatus(row["status"]),
        last_error=row["last_error"],
    )


def create_notification(payload: NotificationCreate) -> Notification:
    """Persist a new notification and return the stored model."""

    notification_id = str(uuid4())
    created_at = datetime.now(timezone.utc)
    scheduled_for = (
        payload.scheduled_for.astimezone(timezone.utc)
        if payload.scheduled_for
        else None
    )

    if scheduled_for and scheduled_for > created_at:
        status = NotificationStatus.SCHEDULED
    else:
        status = NotificationStatus.PENDING

    with _get_connection() as connection:
        connection.execute(
            """
            INSERT INTO notifications (
                id,
                title,
                body,
                target_token,
                data,
                scheduled_for,
                created_at,
                status,
                last_error
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                notification_id,
                payload.title,
                payload.body,
                payload.target_token,
                json.dumps(payload.data) if payload.data is not None else None,
                scheduled_for.isoformat() if scheduled_for else None,
                created_at.isoformat(),
                status.value,
                None,
            ),
        )
        connection.commit()

    return Notification(
        id=notification_id,
        title=payload.title,
        body=payload.body,
        target_token=payload.target_token,
        data=payload.data,
        scheduled_for=scheduled_for,
        created_at=created_at,
        status=status,
        last_error=None,
    )


def list_notifications() -> List[Notification]:
    with _get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM notifications ORDER BY datetime(created_at) DESC"
        ).fetchall()
    return [_row_to_notification(row) for row in rows]


def get_notification(notification_id: str) -> Optional[Notification]:
    with _get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM notifications WHERE id = ?",
            (notification_id,),
        ).fetchone()
    if row is None:
        return None
    return _row_to_notification(row)


def update_notification_status(
    notification_id: str,
    status: NotificationStatus,
    last_error: Optional[str],
) -> Optional[Notification]:
    with _get_connection() as connection:
        cursor = connection.execute(
            "UPDATE notifications SET status = ?, last_error = ? WHERE id = ?",
            (status.value, last_error, notification_id),
        )
        connection.commit()
        if cursor.rowcount == 0:
            return None
    return get_notification(notification_id)
