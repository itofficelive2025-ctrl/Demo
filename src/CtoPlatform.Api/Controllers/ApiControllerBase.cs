using Microsoft.AspNetCore.Mvc;

namespace CtoPlatform.Api.Controllers;

[ApiController]
[Produces("application/json")]
[Route("api/v1/[controller]")]
public abstract class ApiControllerBase : ControllerBase
{
}
