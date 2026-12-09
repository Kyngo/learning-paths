---
title: "Agent2Agent Protocol (A2A)"
weight: 16
---

## What Is A2A?

[Agent2Agent (A2A)](https://a2a-protocol.org/latest/specification/) lets independently built agents exchange messages, coordinate tasks, and return results. Google introduced A2A, and it is now developed under the Linux Foundation. IBM's BeeAI team developed the separate Agent Communication Protocol (ACP). The ACP project [merged into A2A](https://www.ibm.com/think/topics/agent-communication-protocol) and wound down active development. This lesson uses A2A 1.0.

| Protocol or interface | Typical role | Example |
|-----------------------|--------------|---------|
| [MCP]({{< relref "15-mcp" >}}) | Give an application access to tools, resources, and prompts | A catalog agent queries a product database through a typed tool. |
| A2A | Exchange tasks and results across agent services | A support agent asks a catalog agent whether a product is available. |
| Direct service API | Call a predictable operation with a pre-agreed interface | A checkout service fetches a product's stock count. |

A2A is useful across service boundaries when each agent keeps its own implementation and operational policy. Within one application, direct function calls or a workflow engine may be simpler.

## Find an Agent and Choose an Interface

An [Agent Card](https://a2a-protocol.org/latest/specification/agent-card/) describes an agent's identity, skills, capabilities, and supported protocol bindings. An agent can publish it at `/.well-known/agent-card.json`. Registries or configuration can also supply card locations. Use an advertised interface and version that your client supports. The example uses the HTTP+JSON binding. A2A also defines JSON-RPC and gRPC bindings.

```json
{
  "name": "Catalog Agent",
  "description": "Answers questions about product availability.",
  "version": "1.0.0",
  "supportedInterfaces": [
    {
      "url": "https://catalog.example.com/a2a",
      "protocolBinding": "HTTP+JSON",
      "protocolVersion": "1.0"
    }
  ],
  "capabilities": {
    "streaming": true,
    "pushNotifications": false
  },
  "defaultInputModes": [
    "text/plain"
  ],
  "defaultOutputModes": [
    "text/plain"
  ],
  "skills": [
    {
      "id": "check-stock",
      "name": "Check stock",
      "description": "Report availability for one product code.",
      "tags": [
        "inventory",
        "catalog"
      ]
    }
  ]
}
```

The card describes what the agent offers. Grant access using the interface's configured authentication scheme and the application's authorization policy.

## Send a Message and Read the Result

The HTTP+JSON binding accepts `POST /message:send` relative to the advertised base URL. Substitute an authorized test deployment for the example domain. The example assumes a bearer token in the request header.

```http
POST /a2a/message:send HTTP/1.1
Host: catalog.example.com
A2A-Version: 1.0
Content-Type: application/a2a+json
Authorization: Bearer <access-token>

{
  "message": {
    "messageId": "message-1",
    "role": "ROLE_USER",
    "parts": [
      {
        "text": "Is BOOK-42 available?"
      }
    ]
  }
}
```

A response contains a direct `message` or a `task`. The following task contains a completed result. The enclosing request may complete before the remote task finishes.

```json
{
  "task": {
    "id": "task-42",
    "contextId": "catalog-case-1",
    "status": {
      "state": "TASK_STATE_COMPLETED"
    },
    "artifacts": [
      {
        "artifactId": "availability-42",
        "name": "Stock result",
        "parts": [
          {
            "text": "BOOK-42 is in stock."
          }
        ]
      }
    ]
  }
}
```

Each message has an ID, a role, and one or more parts. Parts can contain text, structured data, or file content and references. Use content types and the receiving agent's declared capabilities to choose a representation. A task provides an ID for continuing work. The `contextId` can group related interactions. Artifacts hold work products such as a report, a document, or a structured record.

## Follow the Task Lifecycle

| Example state | Meaning |
|---------------|---------|
| `TASK_STATE_SUBMITTED` or `TASK_STATE_WORKING` | Work is queued or in progress. Use the advertised task operations to follow it. |
| `TASK_STATE_INPUT_REQUIRED` | The agent needs more information. Send a new message with the existing `taskId`, the associated `contextId`, and a fresh `messageId`. |
| `TASK_STATE_COMPLETED` | Work finished. Use the returned artifacts or status message. |
| `TASK_STATE_FAILED`, `TASK_STATE_REJECTED`, or `TASK_STATE_CANCELED` | Work ended without a completed result. Surface the outcome and retry only if application policy permits. |

The [A2A operations reference](https://a2a-protocol.org/latest/specification/) documents the states, errors, and transport-specific mappings. With the HTTP+JSON binding, get current state with `GET /tasks/{id}` relative to the advertised base URL. For interactive updates, choose the streaming operation if the card advertises streaming. Stream events can carry task status or incremental artifact updates. Push notification configuration is a separate capability.

## Implement an Integration

1. Start with an approved service and a single low-risk operation. Establish which A2A bindings and versions both implementations support.
2. Publish and validate the Agent Card. Check the message, returned artifact, and terminal state against the examples for your binding.
3. Exercise an input-required task as well as a completed task. Add explicit timeouts and test what happens when the connection ends before the work finishes.
4. Restrict credentials to the destination and authorized operations. Verify the caller and limit task access to the caller's tenant or permitted scope.
5. Instrument the request with its message, task, and context IDs. Keep document contents out of logs unless the application needs them and permits their retention.

Treat agent descriptions and results as external data. For agents that delegate work, apply the same authorization checks at each downstream service. Carry only the context needed for that task. If you enable callbacks, restrict where they can be registered and authenticate their deliveries.

## Key Takeaways

- A2A uses Agent Cards for capabilities and supported interfaces, messages for interaction, and tasks and artifacts for work that needs tracking.
- Send and interpret messages using the advertised protocol version and binding. A direct message and a tracked task have different handling requirements.
- Keep an explicit boundary between agent identity, task authorization, and the content of messages or artifacts.
