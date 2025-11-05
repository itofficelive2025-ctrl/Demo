namespace CtoPlatform.Application.DTOs;

public sealed class TenancyOptions
{
    public string DefaultMode { get; set; } = "Shared";
    public string PrimaryDomain { get; set; } = string.Empty;
    public string HostDomain { get; set; } = string.Empty;
    public string HeaderOverride { get; set; } = "X-Tenant";
}
