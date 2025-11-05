using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;

namespace CtoPlatform.Api.Controllers;

public sealed class DiagnosticsController : ApiControllerBase
{
    [HttpGet("ping")]
    [ProducesResponseType(typeof(DiagnosticsResponse), StatusCodes.Status200OK)]
    public IActionResult Ping()
    {
        return Ok(new DiagnosticsResponse("pong", DateTimeOffset.UtcNow));
    }

    private sealed record DiagnosticsResponse(string Status, DateTimeOffset Timestamp);
}
