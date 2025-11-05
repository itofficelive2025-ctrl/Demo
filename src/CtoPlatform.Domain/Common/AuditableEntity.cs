namespace CtoPlatform.Domain.Common;

public abstract class AuditableEntity : BaseEntity, IAuditableEntity
{
    public DateTimeOffset CreatedOn { get; protected set; } = DateTimeOffset.UtcNow;
    public string CreatedBy { get; protected set; } = string.Empty;
    public DateTimeOffset? LastModifiedOn { get; protected set; }
    public string? LastModifiedBy { get; protected set; }
}
