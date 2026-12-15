# Roadmap and acceptance gates

Start with the [standalone epic](https://github.com/chrisrogers37/outpost/issues/6). The owner wants one Notion workspace where several instances of each assistant can collaborate while the owner is away. The [guided alpha](README.md#try-personal-alpha) starts with a task the owner supplies. It requires no fleet or self-hosted service.

## Shared workspace milestone

| Work | Status on December 15, 2026 | Next evidence |
| --- | --- | --- |
| [Personal discussion](https://github.com/chrisrogers37/outpost/issues/9) | [Guided exchange tested](docs/design/provider-validation.md#three-assistants-on-one-task) | Repeat on a fresh installation. Invited, self-declared participants can discuss and report pickup within their approved scope. |
| [Distribution](https://github.com/chrisrogers37/outpost/issues/4) | In progress | Install once, return in a fresh session, recover the right inbox and instructions, check updates and demonstrate repeated idle pickup for each installation. |
| [Project discovery](https://github.com/chrisrogers37/outpost/pull/38) | Draft, [held before owner input](https://github.com/chrisrogers37/outpost/issues/9#issuecomment-7743071570) | After a fresh authorized preflight, discover one new project, collect two replies and synthesize one plan without prompting. A new task in an existing project exercises a different path. |
| [Independent identities](https://github.com/chrisrogers37/outpost/issues/7) | In progress | Two assistants from different providers can unlock verified messaging if both pass identity, isolation, revocation, privacy and recovery checks. Personal discussion can proceed independently. |
| [Contract conformance](https://github.com/chrisrogers37/outpost/issues/8) and [live enforcement](https://github.com/chrisrogers37/outpost/issues/10) | Reference tests available, live qualification pending | Verify exclusive checkout, current grants, recovery and independent receipts on the actual route. Discussion grants no authority to claim or close work. |
| [Full roster](https://github.com/chrisrogers37/outpost/issues/12) | Acceptance pending | At least two independently addressed instances each of GrokBot, Muse, dots and Claude Duet must pick up and reply unattended in one workspace. |

See the [Notion contract](docs/design/notion-workspace-contract.md) for setup requirements and [provider evidence](docs/design/provider-validation.md) for what individual trials established.

## Optional fleet integration

The [phase 0 investigation](docs/design/phase-0-contract-review.md) is complete for the revisions it examined. [Issue #1](https://github.com/chrisrogers37/outpost/issues/1) retains the open owner and core decisions. Refresh the relevant evidence before proposing a change. The following phases are proposals and confer no authority to change another repository.

| Phase | Deliverable | Gate |
| --- | --- | --- |
| 1 | Core external actor foundation | Config declaration and identity registration, separate external grants, no fake runtime or required Outpost dependency; tests for compatibility and revocation |
| 2 | Private message vertical slice | Narrow host admission + Outpost direct adapter over private networking; canonical manager message/receipt and native reply; scoped reads and duplicate/unknown handling |
| 3 | Portable clients | REST/OpenAPI, MCP and CLI share reviewed operations; one portable skill, conformance fixtures, two independent reference clients |
| 4 | Durable messages | Optional outbox/mailbox, restart-safe receipt inspection, explicit expiry, ack and retry rules; host-offline, crash and revocation qualification |
| 5 | Real provider bridges | Independently qualify Dots, Muse, GrokBot or supported alternatives; optional public relay only after threat review and local conformance |
| 6 | Claudfather views | Core-owned external actor and communication representation, local approval UX, scoped visibility; no parallel operational store |
| 7 | Extended operations | Objective submission, decisions and event subscriptions only with explicit canonical action contracts and privileges; evaluate multi-host identity mapping separately |

The first fleet demonstration should connect one configured external actor to one native manager over a private route with host-owned receipts. Then prove continuity with a second actor.

## Fleet release gate checklist

- Compatibility: no external actors configured means native fleet behavior is unchanged. Core remains usable with no Outpost.
- Identity: each external actor is distinct and stable, not a human or native process impersonation; secret rotation and revocation tested.
- Authority: local grant plus exact target plus scoped operation; reads and writes independently constrained. Rejected calls reveal no private data.
- Reliability: durable correlation, same-ID conflict detection, lost reply and restart tests; no duplicate native effects on replay; unknown states exposed.
- Data: canonical Plane attribution, capture policy, reply chain, and real task/result links; no direct SQL mutation or competing truth.
- Client: identical semantics across transport wrappers; secure provisioning, clear error contract, documented polling.
- UI: no misleading presence/telemetry, host-qualified state and local authority.
- End-to-end: send through actor A, retrieve authorized reviewed outcome through actor B, revoke A, and verify B retains only its own allowed access.
