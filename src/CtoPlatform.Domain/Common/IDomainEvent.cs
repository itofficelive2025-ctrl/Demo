namespace CtoPlatform.Domain.Common;

public interface IDomainEvent
{
    DateTimeOffset OccurredOn { get; }
}
