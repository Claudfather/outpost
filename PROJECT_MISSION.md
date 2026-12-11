# Project mission

## North star

Make a self-hosted agent organization reachable from any sufficiently capable personal AI assistant, without surrendering host authority or duplicating its operational state. An owner can ask an assistant to coordinate work, leave the session, then retrieve the same reviewed outcome through another authorized assistant.

The first product is Outpost for Claudlobby. The longer-term opportunity is interoperability with other agent backends through explicit adapters, without making the initial implementation a generic orchestration framework.

## Owner-endorsed direction (December 2026)

| Decision | Direction |
| --- | --- |
| Product and repository | Outpost, intended for `Claudfather/Outpost` |
| Messaging metaphor | Message in a Bottle; the portable unit is a Bottle |
| Default networking | Private Tailscale connectivity |
| Cloud connectivity | Optional authenticated relay, not unrestricted host access |
| External identities | Configurable first-class actors, separately authorized |
| Communication | Bidirectional, asynchronous, observable in the Plane |
| Operational truth | Existing host-owned Claudlobby Plane and command owners |
| Interfaces | REST, MCP, CLI and portable skills against a shared contract |
| Skill distribution | Ship Outpost guidance from Outpost using Groundskeeper's multi-system packaging scaffold. Qualify each agent surface separately. |
| Optional system of record | A standalone instance may keep its full work record in Notion. When a Notion project commissions Claudlobby work, its request links to the fleet's host-owned task and receipt. |
| First adopter | Pair our own Outpost and Claudlobby first. Let later harness adapters reuse the pairing and operation contract as their capabilities allow. |
| Ecosystem | Optional Outpost, core Claudlobby remains standalone |
| Management | External participants are not supervised native processes |
| Presentation | External actors belong in organizational and operational views |

The owner endorsed the direction in discussion. This does not ratify each proposed technical field, scope or deployment mechanism, or authorize cross-repository changes without the normal project approval process.

## Ownership

- **Claudlobby:** fleet composition, native runtime supervision, actor identities, local grants, operational commands and Plane records.
- **Outpost:** external protocol, connection adapters, delivery and receipt transport, portable client interface and its skill packaging. A Notion-backed instance uses the selected workspace for its own work record. A relay may hold delivery envelopes but never supersede Plane facts.
- **Claudfather.ai:** account/workspace navigation and representation of approved host-owned operational views. Do not turn its website into an operational authority or an implicit cross-host execution engine.
- **clauDNA:** potential distribution channel for the portable Outpost skill, with one authored source.
- **Claudron:** durable knowledge; no automatic sharing of its private vaults through Outpost.
- **Claudosseum:** evaluation, including potential future interoperability tests.
- **Groundskeeper:** environment maintenance; no new maintenance authority implied.

## Non-goals

No arbitrary shell, SSH, tmux or SQL exposed to external assistants. No new mandatory hosted dependency, fake native sessions, duplicate task store, new general-purpose workflow engine, direct SQLite mutation, automatic broad delegation, provider lock-in, or unsupported promise of exactly-once external effects. Do not change Claudlobby's managed runtime admission policy to admit an external provider.

## Success

An approved external actor sends a scoped request to a manager on an authorized host. The host records the authentic sender and communication, the manager assigns native work, and an independently authorized second external actor can retrieve the canonical reviewed result. The original request survives disconnection and retry without duplicate dispatch. A revoked actor cannot make new authorized requests, and unrelated project data remains inaccessible.

## Decisions still open

- Exact actor declaration grammar, lifecycle and stable identity reconciliation, including any cross-host mapping.
- Host-owned external action admission and how it reuses existing command owners.
- Minimal Bottle wire schema, transport receipt vocabulary, request expiry and retry contracts.
- Private service layout and networking; whether a local process uses Tailscale Serve, tsnet or a different supported carrier.
- Authentication mechanism, scope grammar and secure secret storage per deployment mode.
- Durable mailbox and result retention, encryption and privacy constraints; public relay optional and deferred.
- Which provider surfaces actually allow secure credentials, networking, polling, notifications and skill/MCP registration.
- Implementation language, packaging, license, compatibility and release policy.
