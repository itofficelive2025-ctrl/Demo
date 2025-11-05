# CtoPlatform

A baseline ASP.NET Core (.NET 8) solution organised using clean architecture principles. The API project is pre-wired with Serilog logging, health checks, Swagger, correlation identifiers, and placeholders for future infrastructure integrations.

## Solution layout

```
CtoPlatform.sln
├── src
│   ├── CtoPlatform.Api
│   │   ├── Controllers
│   │   ├── Configuration
│   │   ├── Endpoints
│   │   ├── Extensions
│   │   └── Middleware
│   ├── CtoPlatform.Application
│   │   ├── Behaviors
│   │   ├── DTOs
│   │   └── Interfaces
│   ├── CtoPlatform.Domain
│   │   └── Common
│   └── CtoPlatform.Infrastructure
│       ├── Identity
│       ├── Persistence
│       └── Services
└── tests
    └── CtoPlatform.Tests
```

## Getting started

```bash
# restore dependencies
 dotnet restore

# verify the solution builds without warnings
 dotnet build

# run the API
 dotnet run --project src/CtoPlatform.Api
```

Once running:

- Swagger UI is hosted at `https://localhost:{PORT}/swagger`
- Health check endpoint responds at `https://localhost:{PORT}/health`
- A diagnostic ping endpoint is available at `https://localhost:{PORT}/api/v1/diagnostics/ping`

## Configuration

Configuration is composed from the following files (in addition to environment variables):

- `appsettings.json` – shared defaults committed to source control.
- `appsettings.Development.json` – development-time overrides.
- `appsettings.Local.json` – optional local overrides (not required in production environments).

Key configuration sections:

- `ConnectionStrings.PlatformDb` and `ConnectionStrings.SharedTenantDb`
- `Tenancy` (default mode, domains, header override)
- `Jwt` (issuer, audience, token lifetimes, signing key)
- `GoogleAuth` (OAuth client information)
- `Serilog` (structured logging and console sink configuration)

### Environment variables

| Variable | Description |
| --- | --- |
| `ASPNETCORE_ENVIRONMENT` | ASP.NET Core hosting environment (e.g. `Development`, `Production`). |
| `PLATFORM_DB_CONNECTION` | Overrides `ConnectionStrings:PlatformDb`. |
| `SHARED_TENANT_DB_CONNECTION` | Overrides `ConnectionStrings:SharedTenantDb`. |
| `JWT_SIGNING_KEY` | Overrides `Jwt:SigningKey`. |
| `GOOGLE_CLIENT_ID` | Overrides `GoogleAuth:ClientId`. |
| `GOOGLE_CLIENT_SECRET` | Overrides `GoogleAuth:ClientSecret`. |
| `TENANCY_DEFAULT_MODE` | Overrides `Tenancy:DefaultMode` (`Shared` \| `Sharded`). |

### Sample configuration

**Shared tenancy (single database):**

```json
{
  "ConnectionStrings": {
    "PlatformDb": "Host=shared.db.local;Port=5432;Database=cto_platform;Username=platform;Password=secure",
    "SharedTenantDb": "Host=shared.db.local;Port=5432;Database=cto_tenants;Username=platform;Password=secure"
  },
  "Tenancy": {
    "DefaultMode": "Shared",
    "PrimaryDomain": "platform.example.com",
    "HostDomain": "app.platform.example.com",
    "HeaderOverride": "X-Tenant"
  }
}
```

**Sharded tenancy (per-tenant database):**

```json
{
  "ConnectionStrings": {
    "PlatformDb": "Host=primary.db.local;Port=5432;Database=cto_platform;Username=platform;Password=secure",
    "SharedTenantDb": "Host=tenant-shard-01.db.local;Port=5432;Database=tenant_shard_01;Username=tenant;Password=secure"
  },
  "Tenancy": {
    "DefaultMode": "Sharded",
    "PrimaryDomain": "platform.example.com",
    "HostDomain": "tenants.platform.example.com",
    "HeaderOverride": "X-Tenant"
  }
}
```

> Environment variables override the values in these files, enabling secure secrets management in hosted environments.

## Logging & observability

Serilog is configured as the logging pipeline with console output, environment enrichment, and correlation identifiers. Custom middleware injects a `X-Correlation-Id` header (generating one when absent) and ensures it is present within structured logs.

## Health checks

A baseline `/health` endpoint verifies that the required database connection string placeholders have been configured. Additional checks can be appended in `AddHealthChecks` as infrastructure is expanded.

## Further development

- Register application and domain services in `CtoPlatform.Application` and `CtoPlatform.Infrastructure` as new features are introduced.
- Extend the `PlatformDbContext` with entity configurations and migrations once persistence requirements are defined.
- Implement JWT issuance and token validation using the `JwtOptions` abstraction when authentication is added.
