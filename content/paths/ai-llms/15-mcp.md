---
title: "MCP (Model Context Protocol)"
weight: 15
---

## What Is MCP?

The **Model Context Protocol** (MCP) is an open standard for connecting AI models to external data sources and tools. Created by Anthropic and open-sourced in late 2024, it provides a universal interface between AI applications (clients) and integrations (servers), much like USB-C standardized device connectivity.

### The Problem MCP Solves

Before MCP, every AI application had to build custom integrations for each tool:

```mermaid
flowchart LR
    subgraph Before["Before MCP: N×M integrations"]
        A1["App 1"] --> T1["Tool 1"]
        A1 --> T2["Tool 2"]
        A1 --> T3["Tool 3"]
        A2["App 2"] --> T1
        A2 --> T2
        A2 --> T3
        A3["App 3"] --> T1
        A3 --> T2
        A3 --> T3
    end
```

```mermaid
flowchart LR
    subgraph After["After MCP: N+M integrations"]
        A1["App 1"] --> MCP["MCP Protocol"]
        A2["App 2"] --> MCP
        A3["App 3"] --> MCP
        MCP --> T1["Server 1"]
        MCP --> T2["Server 2"]
        MCP --> T3["Server 3"]
    end
```

**N apps × M tools = N×M custom integrations** becomes **N + M** — each app implements the client protocol once, each tool implements the server protocol once.

---

## Architecture

```mermaid
flowchart TB
    subgraph Host["Host Application (e.g., IDE, Chat UI)"]
        LLM["LLM / AI Model"]
        CLIENT["MCP Client"]
        LLM <--> CLIENT
    end
    
    CLIENT <-->|"MCP Protocol<br/>(JSON-RPC 2.0)"| SERVER1["MCP Server: Git"]
    CLIENT <-->|"MCP Protocol"| SERVER2["MCP Server: Database"]
    CLIENT <-->|"MCP Protocol"| SERVER3["MCP Server: Jira"]
    
    SERVER1 --> GIT["Git Repos"]
    SERVER2 --> DB["PostgreSQL"]
    SERVER3 --> JIRA["Jira API"]
```

### Roles

| Component | Role | Examples |
|-----------|------|----------|
| **Host** | The application the user interacts with | IDE, chat interface, CLI tool |
| **Client** | Protocol handler inside the host — manages connections to servers | Built into the host |
| **Server** | Exposes capabilities (tools, resources, prompts) via MCP | Git server, DB server, Slack server |
| **Transport** | Communication channel between client and server | stdio, SSE (HTTP), WebSocket |

---

## Protocol Fundamentals

MCP uses **JSON-RPC 2.0** as its wire format. All messages are either requests (with an `id`), responses (matching the `id`), or notifications (no `id`, no response expected).

### Request Lifecycle

The [2026-07-28 specification](https://modelcontextprotocol.io/specification/2026-07-28) defines a stateless protocol. A request carries its version and relevant client capabilities in `_meta`. A client can call `server/discover` up front or handle an unsupported-version response and retry with a shared version. If an operation needs state across calls, use an explicit handle. An open stdio process or network connection does not identify a conversation.

```mermaid
sequenceDiagram
    participant Client
    participant Server
    opt Discover capabilities first
        Client->>Server: server/discover
        Server-->>Client: Supported versions and server capabilities
    end
    Client->>Server: tools/list with request metadata
    Server-->>Client: Tool definitions
    Client->>Server: tools/call with request metadata and arguments
    Server-->>Client: Tool result
```

For example, a modern client can discover a server's tools with this JSON-RPC request. Over HTTP, send the matching `MCP-Protocol-Version` header and the routing headers required by the transport.

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list",
  "params": {
    "_meta": {
      "io.modelcontextprotocol/protocolVersion": "2026-07-28",
      "io.modelcontextprotocol/clientCapabilities": {}
    }
  }
}
```

### Compatibility

[Earlier revisions](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) use `initialize` and the `notifications/initialized` notification. SDKs may support both lifecycles, and their defaults can differ. The [TypeScript SDK version guide](https://ts.sdk.modelcontextprotocol.io/v2/protocol-versions) describes when to opt into modern discovery and when to keep the handshake for older hosts.

---

## The Three Primitives

MCP servers expose three types of capabilities:

### 1. Tools (Model-Controlled)

Functions the AI model can call to take actions. The model decides when to use them.

```json
{
  "name": "query_database",
  "description": "Execute a read-only SQL query against the application database",
  "inputSchema": {
    "type": "object",
    "properties": {
      "sql": { "type": "string", "description": "SQL SELECT query" }
    },
    "required": ["sql"]
  }
}
```

**Characteristics:**
- Model decides when to invoke
- Must be confirmed by user (human-in-the-loop for dangerous operations)
- Can have side effects (write to DB, send email, create file)
- Analogous to POST endpoints in a REST API

### 2. Resources (Application-Controlled)

Data the server makes available — files, database records, API responses. The application decides when to fetch them.

```json
{
  "uri": "file:///project/src/main.py",
  "name": "main.py",
  "mimeType": "text/x-python",
  "description": "Main application entry point"
}
```

**Characteristics:**
- Application/user controls when to load
- Read-only (no side effects)
- Identified by URI
- Can be subscribed to for real-time updates
- Analogous to GET endpoints

### 3. Prompts (User-Controlled)

Pre-written prompt templates that users can invoke. They structure interactions for specific workflows.

```json
{
  "name": "code-review",
  "description": "Review code changes for quality and security",
  "arguments": [
    { "name": "diff", "description": "The code diff to review", "required": true },
    { "name": "focus", "description": "What to focus on (security, performance, style)" }
  ]
}
```

**Characteristics:**
- User explicitly selects and invokes
- Template that expands with arguments
- Returns structured messages for the conversation
- Analogous to slash commands

### Primitive Comparison

| Primitive | Controlled By | Side Effects | Timing |
|-----------|--------------|--------------|--------|
| Tools | Model (AI decides) | Yes (can modify state) | During reasoning |
| Resources | Application (user/app decides) | No (read-only) | Before or during reasoning |
| Prompts | User (explicit invocation) | No | Before reasoning starts |

---

## Transport Mechanisms

### stdio (Standard I/O)

The server runs as a child process; communication happens over stdin/stdout:

```
Client → stdin → Server process
Client ← stdout ← Server process
           stderr → logs (not protocol)
```

- **Best for:** Local tools, CLI-based servers, development
- **Pros:** Simple, fast, no network overhead
- **Cons:** Must run locally, one client per server process

### Streamable HTTP

Use [Streamable HTTP](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports) for networked servers. The server can respond with JSON or stream events through SSE where supported. The older standalone HTTP+SSE transport used separate endpoints and remains relevant for older clients. Modern Streamable HTTP carries protocol routing headers and does not use protocol session IDs.

---

## Building an MCP Server

### Local TypeScript Server

Use the [TypeScript SDK v2](https://ts.sdk.modelcontextprotocol.io/v2/serving/stdio) with Node.js. Install dependencies with `npm install @modelcontextprotocol/server@2 'zod@^4.2.0'` in your project and save this example as `books.ts`.

```typescript
import { McpServer } from "@modelcontextprotocol/server";
import { serveStdio } from "@modelcontextprotocol/server/stdio";
import * as z from "zod/v4";

serveStdio(() => {
  const server = new McpServer({ name: "books", version: "1.0.0" });
  server.registerTool(
    "get_book",
    {
      description: "Find a book in a small local catalog",
      inputSchema: z.object({ id: z.enum(["intro", "practice"]) }),
    },
    async ({ id }) => ({
      content: [{ type: "text", text: id === "intro" ? "Introduction" : "Practice" }],
    }),
  );
  return server;
});
```

A host can launch the server with `npx tsx books.ts`. Use [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector) to list tools and call `get_book` with `{"id":"intro"}`. Confirm the Inspector version supports the protocol revision you want to test.

### Local Python Server

The [Python SDK v2](https://github.com/modelcontextprotocol/python-sdk) exposes `MCPServer` for registering typed tools. Use Python 3.11 or newer. Save this as `books.py`, then run `uv run --with 'mcp[cli]>=2,<3' mcp dev books.py` to inspect it locally.

```python
from typing import Literal

from mcp.server import MCPServer

mcp = MCPServer("books")


@mcp.tool()
def get_book(id: Literal["intro", "practice"]) -> str:
    """Find a book in a small local catalog."""
    return {"intro": "Introduction", "practice": "Practice"}[id]
```

---

## Client Configuration

Each host defines its own configuration schema. For example, a host with an `mcpServers` section can launch the TypeScript sample over stdio with a configuration like this.

```json
{
  "mcpServers": {
    "books": {
      "command": "npx",
      "args": [
        "tsx",
        "/absolute/path/to/books.ts"
      ]
    }
  }
}
```

For a remote deployment, follow your host's Streamable HTTP configuration and the [MCP authorization specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization). Keep credentials outside checked-in configuration.

---

## Common MCP Servers

| Server | Provides |
|--------|----------|
| **Filesystem** | Read/write files, search, directory listing |
| **Git** | Commits, diffs, branches, blame, log |
| **PostgreSQL / MySQL** | Query databases, list schemas |
| **Slack** | Send messages, read channels |
| **GitHub / GitLab** | Issues, PRs, reviews, repos |
| **Jira** | Tickets, boards, sprints |
| **Confluence** | Pages, search, create/update |
| **Docker** | Container management |
| **Kubernetes** | Pod listing, logs, describe |
| **AWS** | Service operations via CLI |
| **Browser** | Navigate, screenshot, interact with web pages |

---

## Security Considerations

| Risk | Mitigation |
|------|-----------|
| **Prompt injection via tool results** | Treat tool output as untrusted data; don't execute instructions from it |
| **Credential exposure** | Use environment variables or credential stores, never hardcode tokens |
| **Excessive permissions** | Servers should implement least-privilege (read-only where possible) |
| **Data exfiltration** | Validate that the model isn't sending sensitive data to unexpected tools |
| **Uncontrolled actions** | Human-in-the-loop for destructive operations (delete, deploy, send) |
| **Server impersonation** | Verify server identity; use HTTPS for remote servers |

---

## Key Takeaways

1. **MCP standardizes tool integration** — write the integration once, use it in any MCP-compatible AI application
2. **Three primitives:** Tools (model-invoked actions), Resources (app-controlled data), Prompts (user-invoked templates)
3. **Transports** include stdio for local execution and Streamable HTTP for remote servers.
4. **JSON-RPC 2.0** carries requests. Modern revisions declare the version and relevant capabilities on each request.
5. **Security requires care** — tool results are untrusted, credentials must be secured, human approval for dangerous actions
6. **The ecosystem is growing rapidly** — hundreds of community MCP servers available for common services
7. **Client + Server is the model** — your AI app (client) connects to many servers, each exposing specific capabilities
