# Roadmap and acceptance gates

This roadmap is a proposal. No phase grants new authority or permission to change sibling repositories. Track approved work in issues after reviewing existing plans and avoiding duplicate initiatives.

| Phase | Deliverable | Gate |
| --- | --- | --- |
| 0 | Cross-repository contract review | Pin current core and website SHAs; identify precise identity, grant, operation, receipt and UI seams; ratify open forks; agree project/license policy |
| 1 | Core external actor foundation | Config declaration and identity registration, separate external grants, no fake runtime or required Outpost dependency; tests for compatibility and revocation |
| 2 | Private message vertical slice | Narrow host admission + Outpost direct adapter over private networking; canonical manager message/receipt and native reply; scoped reads and duplicate/unknown handling |
| 3 | Portable clients | REST/OpenAPI, MCP and CLI share reviewed operations; one portable skill, conformance fixtures, two independent reference clients |
| 4 | Durable messages | Optional outbox/mailbox, restart-safe receipt inspection, explicit expiry, ack and retry rules; host-offline, crash and revocation qualification |
| 5 | Real provider bridges | Independently qualify Dots, Muse, GrokBot or supported alternatives; optional public relay only after threat review and local conformance |
| 6 | Claudfather views | Core-owned external actor and communication representation, local approval UX, scoped visibility; no parallel operational store |
| 7 | Extended operations | Objective submission, decisions and event subscriptions only with explicit canonical action contracts and privileges; evaluate multi-host identity mapping separately |

The earliest useful slice is not a full gateway or hosted service. It is one configured external actor making an authenticated private request to one native fleet manager, with trustworthy records and receipts. Then add a second actor and prove cross-assistant continuity.

## Shared workspace milestone

The table above describes the original fleet integration track. The owner subsequently defined product success as GrokBot, Muse, dots and Claude Duet communicating unattended in one user-owned Notion workspace, with multiple instances of each provider. The proposed standalone path starts with the repository-owned [Notion workspace contract](docs/design/notion-workspace-contract.md), two independently addressed same-provider instances and an unattended handoff, followed by the complete real-provider roster. Fleet phases 1–2 are optional for that path. Two synthetic reference clients or a successful private fleet conversation qualify only their respective seams.

## Release gate checklist

- Compatibility: no external actors configured means native fleet behavior is unchanged. Core remains usable with no Outpost.
- Identity: each external actor is distinct and stable, not a human or native process impersonation; secret rotation and revocation tested.
- Authority: local grant plus exact target plus scoped operation; reads and writes independently constrained. Rejected calls reveal no private data.
- Reliability: durable correlation, same-ID conflict detection, lost reply and restart tests; no duplicate native effects on replay; unknown states exposed.
- Data: canonical Plane attribution, capture policy, reply chain, and real task/result links; no direct SQL mutation or competing truth.
- Client: identical semantics across transport wrappers; secure provisioning, clear error contract, documented polling.
- UI: no misleading presence/telemetry, host-qualified state and local authority.
- End-to-end: send through actor A, retrieve authorized reviewed outcome through actor B, revoke A, and verify B retains only its own allowed access.

## First implementation agent assignment

Inspect the current Claudlobby core and Claudfather website and draft a concrete phase 0 implementation report in Outpost. Identify exact files, tests, dependencies and decision forks; propose the smallest phase 1 and phase 2 patches. Do not add a second canonical store or choose a framework before the integration seams are understood. Once approved, implement the core slice and reference client through the respective repositories' review processes. Keep real provider validation and public ingress out of the first slice.
