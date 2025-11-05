# Push Notification Service

A lightweight FastAPI service that allows applications to create, manage, and dispatch push notifications. It stores notifications in a local SQLite database and can optionally deliver messages through Firebase Cloud Messaging (FCM) when a server key is provided.

## Features

- Create push notifications with a title, body, custom payload, and optional schedule.
- List and inspect stored notifications.
- Trigger delivery for existing notifications.
- Automatic asynchronous dispatch after creation (optional, enabled by default).
- Fallback "dry run" sender that logs the payload when no FCM server key is configured.

## Getting Started

### Prerequisites

- Python 3.10+
- (Optional) An FCM Server Key if you want to deliver real push notifications.

### Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -e .
```

For development tools (formatters, tests, etc.), install the optional dependencies:

```bash
pip install -e .[dev]
```

### Running the API

```bash
uvicorn app.main:app --reload
```

The API will be available at [http://localhost:8000](http://localhost:8000). Interactive documentation is provided via Swagger UI at [http://localhost:8000/docs](http://localhost:8000/docs).

### Configuration

| Environment Variable           | Description                                                                 | Default |
| ------------------------------ | --------------------------------------------------------------------------- | ------- |
| `FCM_SERVER_KEY`               | Firebase Cloud Messaging server key used to deliver notifications.         | _unset_ |
| `PUSH_NOTIFICATIONS_DRY_RUN`   | When set to `true`, forces console logging instead of contacting FCM.      | `false` |

### Example Requests

Create a new notification (dispatched immediately because `scheduled_for` is omitted):

```bash
curl -X POST http://localhost:8000/notifications \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Welcome",
    "body": "Thanks for joining our platform!",
    "target_token": "example-device-token",
    "data": {"navigate_to": "dashboard"}
  }'
```

Create a notification scheduled for the future (will remain scheduled until the time has passed, after which you can trigger `/send`):

```bash
curl -X POST "http://localhost:8000/notifications?dispatch_immediately=false" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Tomorrow reminder",
    "body": "Don't forget our meeting",
    "target_token": "example-device-token",
    "scheduled_for": "2023-12-31T10:00:00Z"
  }'
```

List notifications:

```bash
curl http://localhost:8000/notifications
```

Trigger delivery manually:

```bash
curl -X POST http://localhost:8000/notifications/<notification_id>/send
```

### Running Tests

```bash
pytest
```

## Project Structure

```
app/
├─ main.py                # FastAPI application entry point
└─ push_notifications/
   ├─ __init__.py
   ├─ api.py              # HTTP routes
   ├─ database.py         # SQLite persistence
   ├─ models.py           # Pydantic models & enums
   ├─ push.py             # Delivery backends (FCM / console)
   └─ service.py          # Domain logic
```

## License

Distributed under the MIT License.
