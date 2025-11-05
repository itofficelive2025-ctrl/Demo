using System.Security.Claims;
using CtoPlatform.Application.Interfaces;
using Microsoft.AspNetCore.Http;

namespace CtoPlatform.Infrastructure.Identity;

internal sealed class IdentityService : IIdentityService
{
    private readonly IHttpContextAccessor _httpContextAccessor;

    public IdentityService(IHttpContextAccessor httpContextAccessor)
    {
        _httpContextAccessor = httpContextAccessor;
    }

    public Task<Guid> GetCurrentUserIdAsync(CancellationToken cancellationToken = default)
    {
        var identifier = _httpContextAccessor.HttpContext?.User?.FindFirstValue(ClaimTypes.NameIdentifier);
        return Task.FromResult(Guid.TryParse(identifier, out var userId) ? userId : Guid.Empty);
    }

    public Task<bool> IsInRoleAsync(Guid userId, string role, CancellationToken cancellationToken = default)
    {
        var user = _httpContextAccessor.HttpContext?.User;
        if (user is null || userId == Guid.Empty)
        {
            return Task.FromResult(false);
        }

        return Task.FromResult(user.IsInRole(role));
    }
}
