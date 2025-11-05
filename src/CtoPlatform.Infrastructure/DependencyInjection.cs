using CtoPlatform.Application.Interfaces;
using CtoPlatform.Infrastructure.Identity;
using CtoPlatform.Infrastructure.Persistence;
using CtoPlatform.Infrastructure.Services;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;

namespace CtoPlatform.Infrastructure;

public static class DependencyInjection
{
    public static IServiceCollection AddInfrastructure(this IServiceCollection services, IConfiguration configuration)
    {
        services.AddDbContext<PlatformDbContext>(options =>
        {
            var connectionString = configuration.GetConnectionString("PlatformDb");
            options.UseNpgsql(string.IsNullOrWhiteSpace(connectionString)
                ? "Host=localhost;Port=5432;Database=cto_platform;Username=postgres;Password=postgres"
                : connectionString);
        });

        services.AddScoped<IApplicationDbContext>(serviceProvider => serviceProvider.GetRequiredService<PlatformDbContext>());
        services.AddScoped<IDateTimeProvider, SystemDateTimeProvider>();
        services.AddScoped<IIdentityService, IdentityService>();

        return services;
    }
}
