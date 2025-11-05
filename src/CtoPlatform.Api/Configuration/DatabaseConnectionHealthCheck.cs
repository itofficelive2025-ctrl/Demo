using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Diagnostics.HealthChecks;

namespace CtoPlatform.Api.Configuration;

public sealed class DatabaseConnectionHealthCheck : IHealthCheck
{
    private readonly IConfiguration _configuration;

    public DatabaseConnectionHealthCheck(IConfiguration configuration)
    {
        _configuration = configuration;
    }

    public Task<HealthCheckResult> CheckHealthAsync(HealthCheckContext context, CancellationToken cancellationToken = default)
    {
        var platformConnection = _configuration.GetConnectionString("PlatformDb");
        var sharedConnection = _configuration.GetConnectionString("SharedTenantDb");

        if (string.IsNullOrWhiteSpace(platformConnection))
        {
            return Task.FromResult(HealthCheckResult.Unhealthy("Platform database connection string has not been configured."));
        }

        if (string.IsNullOrWhiteSpace(sharedConnection))
        {
            return Task.FromResult(HealthCheckResult.Unhealthy("Shared tenant database connection string has not been configured."));
        }

        return Task.FromResult(HealthCheckResult.Healthy("Database connection placeholders are configured."));
    }
}
