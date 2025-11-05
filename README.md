# Push Notification Service

[![CI Pipeline](https://github.com/{{ repository }}/actions/workflows/ci.yml/badge.svg)](https://github.com/{{ repository }}/actions/workflows/ci.yml)
[![Coverage](https://codecov.io/gh/{{ repository }}/branch/main/graph/badge.svg)](https://codecov.io/gh/{{ repository }})

A lightweight FastAPI service that allows applications to create, manage, and dispatch push notifications. It stores notifications in a local SQLite database and can optionally deliver messages through Firebase Cloud Messaging (FCM) when a server key is provided.

## Features

- Create push notifications with a title, body, custom payload, and optional schedule.
- List and inspect stored notifications.
- Trigger delivery for existing notifications.
- Automatic asynchronous dispatch after creation (optional, enabled by default).
- Fallback "dry run" sender that logs the payload when no FCM server key is configured.
- Docker support with multi-stage builds.
- Comprehensive CI/CD pipeline with automated testing and deployment.

## CI/CD Pipeline

This project includes a comprehensive GitHub Actions workflow that provides:

### Workflow Stages

1. **Build & Test**
   - Python 3.11 setup with dependency caching
   - Code linting (flake8, black, isort)
   - Unit tests with pytest and coverage reporting
   - Coverage artifacts uploaded for review

2. **Database Migrations Check**
   - Alembic migrations validation
   - Automatic migration generation detection
   - Ensures database schema is up to date

3. **Docker Build & Deploy**
   - Multi-stage Docker builds
   - Container registry integration (GitHub Container Registry)
   - Image tagging with commit SHA and branch names
   - Conditional pushing to registry (main branch and tags)

4. **Security Scanning**
   - Dependency vulnerability scanning (safety)
   - Code security analysis (bandit)

5. **Deployment**
   - Staging environment deployment (main branch)
   - Production deployment (tags)
   - Environment-specific approval gates

### Required Repository Secrets

To enable full CI/CD functionality, configure these repository secrets:

| Secret Name | Description | Required For |
|-------------|-------------|--------------|
| `GITHUB_TOKEN` | GitHub authentication token (auto-provided) | Container registry push |
| `FCM_SERVER_KEY` | Firebase Cloud Messaging server key | Production push notifications |
| `JWT_SIGNING_KEY` | JWT signing key for authentication | API security |
| `GOOGLE_APPLICATION_CREDENTIALS` | Google service account credentials | Google services integration |

### Environment-Specific Configuration

- **Staging**: Automatic deployment on main branch pushes
- **Production**: Manual approval required for tag-based deployments
- **Pull Requests**: Docker builds and tests, no deployment

## Getting Started

### Prerequisites

- Python 3.10+
- Docker (optional, for containerized deployment)
- (Optional) An FCM Server Key if you want to deliver real push notifications.

### Installation

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -e .
```

For development tools (formatters, tests, etc.), install the optional dependencies:

```bash
pip install -e .[dev]
```

Or use the Makefile:

```bash
make install-dev
```

### Running the API

#### Local Development

```bash
uvicorn app.main:app --reload
```

Or using the Makefile:

```bash
make docker-run  # For Docker-based development
```

#### Docker Deployment

```bash
# Build the image
make docker-build

# Run the container
make docker-run

# Or manually
docker build -t push-notification-service:latest .
docker run -p 8000:8000 -e PUSH_NOTIFICATIONS_DRY_RUN=true push-notification-service:latest
```

#### Docker Compose

```bash
docker-compose up --build
```

The API will be available at [http://localhost:8000](http://localhost:8000). Interactive documentation is provided via Swagger UI at [http://localhost:8000/docs](http://localhost:8000/docs).

### Configuration

| Environment Variable           | Description                                                                 | Default |
| ------------------------------ | --------------------------------------------------------------------------- | ------- |
| `FCM_SERVER_KEY`               | Firebase Cloud Messaging server key used to deliver notifications.         | _unset_ |
| `PUSH_NOTIFICATIONS_DRY_RUN`   | When set to `true`, forces console logging instead of contacting FCM.      | `false` |
| `PUSH_NOTIFICATIONS_DB_PATH`    | Custom path for the SQLite database file.                                  | _auto_  |

### Database Migrations

This project uses Alembic for database migrations:

```bash
# Generate a new migration
make migrate

# Apply migrations
make migrate-up

# Or manually
alembic revision --autogenerate -m "Description of changes"
alembic upgrade head
```

### Testing

```bash
# Run tests with coverage
make test

# Run full CI test suite
make ci-test

# Run linting
make lint

# Format code
make format
```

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
    "body": "Don'\''t forget our meeting",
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

## Project Structure

```
.
├── .github/workflows/       # GitHub Actions CI/CD pipelines
├── alembic/                 # Database migration files
├── app/                     # Application source code
│   └── push_notifications/
│      ├── api.py           # HTTP routes
│      ├── database.py      # SQLite persistence
│      ├── models.py        # Pydantic models & enums
│      ├── models_sqlalchemy.py  # SQLAlchemy models for migrations
│      ├── push.py          # Delivery backends (FCM / console)
│      └── service.py       # Domain logic
├── tests/                   # Test files
├── Dockerfile              # Container build definition
├── docker-compose.yml      # Local development environment
├── Makefile               # Development tasks
├── alembic.ini            # Alembic configuration
└── pyproject.toml         # Project configuration
```

## Development Workflow

1. **Setup**: Clone repository and run `make install-dev`
2. **Feature Development**: Create feature branch, implement changes
3. **Testing**: Run `make ci-test` to ensure quality
4. **Migration**: If database changes needed, run `make migrate`
5. **Pull Request**: Open PR with `docker-build` label for Docker testing
6. **Merge**: Automated deployment to staging on main branch merge
7. **Release**: Tag for production deployment with manual approval

## Production Deployment

### Docker Images

Images are built and pushed to GitHub Container Registry:

```bash
# Pull latest image
docker pull ghcr.io/{{ repository }}:latest

# Pull specific commit
docker pull ghcr.io/{{ repository }}:main-<commit-sha>
```

### Environment Variables for Production

- `FCM_SERVER_KEY`: Required for actual push notification delivery
- `PUSH_NOTIFICATIONS_DRY_RUN=false`: Enable real FCM delivery
- `JWT_SIGNING_KEY`: For API authentication (if implemented)

## Monitoring and Observability

- Health check endpoint: `GET /health`
- Test results and coverage uploaded as GitHub Actions artifacts
- Security scan results available in workflow logs
- Container image scanning available through GitHub Container Registry

## License

Distributed under the MIT License.
