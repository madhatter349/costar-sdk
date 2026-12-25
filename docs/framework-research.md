# MCP framework research (2026-12-25)

## Shortlist

| Option | Current release | Scale | License | Fit |
|---|---:|---:|---|---|
| [Official MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) | `mcp` 2.4.1 on PyPI | ★25,251 | MIT | Primary recommendation: local Python, official spec, type-hinted tools, stdio and Streamable HTTP |
| [FastMCP](https://github.com/PrefectHQ/fastmcp) | 4.2.11 on PyPI | ★29,119 | Apache-2.0 | Strong alternative if we want a higher-level server/client framework, apps, or richer tool composition |
| [Official MCP TypeScript SDK](https://github.com/modelcontextprotocol/typescript-sdk) | server package 2.6.0 | ★13,990 | Apache-2.0 | Good if the implementation lives next to a JS browser bridge |
| [MCP specification — Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) | 2026-07-28 | — | — | Defines tool names, input/output schemas, annotations and structured results |

## What the official Python SDK gives us

- Python 3.11+; tools, resources and prompts defined as typed Python functions.
- Schema generation and argument validation from type hints.
- stdio, Streamable HTTP and SSE transports.
- In-memory testing from pytest without a subprocess or port.
- Standard authorization/OpenTelemetry hooks for later deployment.
- The README describes it as the official SDK; current release is 2.4.1.

Recommended shape for this project:

```python
from mcp.server import MCPServer

mcp = MCPServer("costar-mcp")

@mcp.tool()
def costar_search_properties(criteria: dict, page_size: int = 100) -> dict:
    """Search properties through the authorized read-only bridge."""
    ...
```

The final function signatures should mirror
[`schemas/tool-contracts.json`](../schemas/tool-contracts.json).

## What FastMCP adds

- A full MCP application framework with servers, clients and interactive apps.
- It was originally incorporated into the official Python SDK in 2024 and is
  now actively maintained as a standalone project by Prefect.
- Useful if the product grows beyond a handful of tools or needs FastMCP's
  client/app ergonomics.

It is a reasonable alternative, not a required dependency for this blueprint.
We should not pull in both frameworks in the first implementation.

## TypeScript option

The v2 TypeScript SDK (`@modelcontextprotocol/server`) is Apache-2.0, runs on
Node/Bun/Deno, and uses Standard Schema-compatible validators (Zod v4, Valibot,
ArkType, etc.). It is the natural choice only if the bridge stays in
TypeScript. The canonical CoStar repository is Python, so Python is the lower
integration-risk choice.

## MCP contract choices

The blueprint follows the 2026-07-28 tools specification:

- Each tool has a unique name, description, JSON Schema `inputSchema`, and an
  `outputSchema` for structured results.
- Every proposed tool has `annotations.readOnlyHint: true`,
  `destructiveHint: false`, `idempotentHint: true`, `openWorldHint: true`.
- Tools return tool-specific structured output, not prose-only text.
- Errors use MCP `isError: true` with a structured JSON text body.
- No tool performs login, save, delete, email, or export in v1.

## Recommendation

Use the **official Python MCP SDK** first, over **stdio**, for a local
read-only server. Keep the domain/tool layer independent of the transport so a
later Streamable HTTP deployment is mechanical. Use FastMCP only if its
higher-level ergonomics become a measured benefit.

### Sources

- <https://github.com/modelcontextprotocol/python-sdk>
- <https://github.com/PrefectHQ/fastmcp>
- <https://github.com/modelcontextprotocol/typescript-sdk>
- <https://modelcontextprotocol.io/specification/2026-07-28/server/tools>
- PyPI metadata for `mcp` 2.4.1, `fastmcp` 4.2.11, and
  `@modelcontextprotocol/server` 2.6.0, read 2026-12-25.
