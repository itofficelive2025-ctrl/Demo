using CtoPlatform.Application.Interfaces;
using Microsoft.EntityFrameworkCore;

namespace CtoPlatform.Infrastructure.Persistence;

public class PlatformDbContext : DbContext, IApplicationDbContext
{
    public PlatformDbContext(DbContextOptions<PlatformDbContext> options)
        : base(options)
    {
    }
}
