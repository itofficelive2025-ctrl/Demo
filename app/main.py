from __future__ import annotations

import logging

from fastapi import FastAPI

from push_notifications import database
from push_notifications.api import router as notifications_router

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Push Notification Service", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    database.init_db()


def get_app() -> FastAPI:
    """Return the configured FastAPI application."""

    return app


app.include_router(notifications_router)
