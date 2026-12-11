# Outpost

**Any assistant. Your infrastructure.**

Outpost is a provider-independent gateway between personal AI assistants and self-hosted agent organizations. Its first native backend is Claudlobby. External assistants such as a personal dot, Muse or GrokBot should be able to discover an authorized fleet, communicate with its manager, delegate an objective, and recover the resulting work through a different assistant later.

Outpost is not another agent runtime, scheduler, organization database, or workflow engine. It connects agents whose runtime you do not control to an organization whose execution and authority you do control.

## Direction

- External agents are first-class, configured Claudlobby actors, not anonymous callers, humans, or fake local workers.
- Claudlobby's host-owned Plane remains authoritative for identities, communications, assignments, task outcomes and review evidence.
- Outpost is an optional transport and integration layer. Standalone Claudlobby must continue working without it.
- Tailscale is the preferred private network. An optional, independently authenticated relay can bridge cloud-only clients and disconnected hosts.
- **Message in a Bottle** is the asynchronous communication concept; a **Bottle** is its durable request or reply envelope.
- REST/OpenAPI, MCP, a CLI and portable skills share one contract and authorization model. Provider-specific adapters are optional conveniences, not the architecture.

## Planning documents

| Document | Purpose |
| --- | --- |
| [Project mission](PROJECT_MISSION.md) | Approved direction, non-goals, and decisions still open |
| [RFC 0001: External actors](docs/rfcs/0001-claudlobby-external-actors.md) | Core identity, configuration, routing and Plane integration |
| [RFC 0002: Outpost and Bottles](docs/rfcs/0002-outpost-bottle-protocol.md) | Interface, transport, receipts and asynchronous delivery |
| [RFC 0003: Claudfather integration](docs/rfcs/0003-claudfather-integration.md) | Workspace and organizational representation |
| [Threat model](docs/design/security.md) | Trust boundaries, permissions and failure cases |
| [Implementation roadmap](ROADMAP.md) | Dependency-ordered milestones and acceptance gates |
| [Provider validation](docs/design/provider-validation.md) | How to qualify real external clients without assuming capabilities |
| [Agent instructions](AGENTS.md) | Handoff for Codex and other implementation agents |

## Status

Planning only. The owner has endorsed the architectural direction; example fields, endpoints, credentials, language, schemas and protocol choices are proposals pending review against the current repositories. No provider connectivity, live deployment or code implementation is implied. No license has been selected in this seed; align it with ecosystem policy before releasing code.
