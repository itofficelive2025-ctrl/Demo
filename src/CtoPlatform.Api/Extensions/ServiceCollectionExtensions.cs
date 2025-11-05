using CtoPlatform.Api.Configuration;
using CtoPlatform.Application;
using CtoPlatform.Application.DTOs;
using Microsoft.AspNetCore.Authentication.Google;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.OpenApi.Models;

namespace CtoPlatform.Api.Extensions;

public static class ServiceCollectionExtensions
{
    public static IServiceCollection AddPresentation(this IServiceCollection services, IConfiguration configuration)
    {
        services.AddRouting(options =>
        {
            options.LowercaseUrls = true;
            options.LowercaseQueryStrings = true;
        });

        services.AddControllers();
        services.AddEndpointsApiExplorer();
        services.AddSwaggerGen(options =>
        {
            options.SwaggerDoc("v1", new OpenApiInfo
            {
                Title = "CtoPlatform API",
                Version = "v1",
                Description = "Baseline API for the CTO Platform."
            });
        });

        services.AddProblemDetails();

        services.AddHealthChecks()
            .AddCheck<DatabaseConnectionHealthCheck>("database_connections");

        services.Configure<TenancyOptions>(configuration.GetSection("Tenancy"));
        services.Configure<JwtOptions>(configuration.GetSection("Jwt"));

        services.AddApplication();
        services.AddHttpContextAccessor();
        services.AddAuthorization();

        services
            .AddAuthentication(options =>
            {
                options.DefaultScheme = GoogleDefaults.AuthenticationScheme;
                options.DefaultChallengeScheme = GoogleDefaults.AuthenticationScheme;
            })
            .AddGoogle(options =>
            {
                options.ClientId = configuration["GoogleAuth:ClientId"] ?? string.Empty;
                options.ClientSecret = configuration["GoogleAuth:ClientSecret"] ?? string.Empty;
            });

        return services;
    }
}
