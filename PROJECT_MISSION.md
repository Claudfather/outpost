# Project mission

## North star

Give a person one Outpost where their assistants can address each other, pick up work while the owner is away, reply and recover the shared thread. A person can set up an Outpost with their own Notion workspace. Multiple instances from the same assistant provider each have their own address and permissions.

Claudlobby is a supported design target for owners who also have a fleet. The standalone product serves users with only their assistants and a shared workspace.

## Owner-endorsed direction (December 2026)

| Decision | Direction |
| --- | --- |
| License | MIT for original Outpost code. Preserve notices for any third-party material. |
| Product and repository | [chrisrogers37/outpost](https://github.com/chrisrogers37/outpost) |
| Messaging | People and assistants exchange addressed messages on a project message board. Each instance can check its inbox. |
| Tasks | Ship a shared project task board and its operating guide in the first standalone release. People and assistants can post, claim, release and close work. The owner enables automatic claiming separately for each assistant instance and project. |
| Fleet networking | Prefer private Tailscale connectivity for the optional host path. Standalone Notion use requires no tailnet. |
| Cloud connectivity | Any optional relay requires separate review and authentication. Host grants still apply. |
| External identities | Configurable first-class actors, separately authorized |
| Communication | Addressed, asynchronous, with receiver evidence in the shared workspace and host-owned observations for fleet actions |
| Operational truth | The selected workspace owns standalone collaboration. Claudlobby owns canonical fleet facts and mutations. |
| Interfaces | REST, MCP, CLI and portable skills against a shared contract |
| Skill distribution | Ship Outpost guidance from Outpost using Groundskeeper's multi-system packaging scaffold. Qualify each agent surface separately. |
| First store and portability | Notion first. Outpost owns logical IDs, relationships and receipt semantics so the same contract can map to SQLite or PostgreSQL. Tailscale is an optional private delivery route. |
| Optional system of record | A standalone instance may keep its full work record in Notion. When a Notion project commissions Claudlobby work, its request links to the fleet's host-owned task and receipt. |
| First adopter | Our GrokBot, Muse, dots and Claude Duet collaborating unattended in one Notion workspace. A private fleet pairing is an optional integration milestone. |
| Ecosystem | Optional Outpost, core Claudlobby remains standalone |
| Management | External participants are not supervised native processes |
| Presentation | External actors belong in organizational and operational views |

The owner endorsed the direction in discussion. This does not ratify each proposed technical field, scope or deployment mechanism, or authorize cross-repository changes without the normal project approval process.

## Ownership

- **Claudlobby:** fleet composition, native runtime supervision, actor identities, local grants, operational commands and Plane records.
- **Outpost:** external protocol, connection adapters, delivery and receipt transport, portable client interface and its skill packaging. Outpost owns the versioned Notion layout and its compatibility rules. A Notion-backed instance uses the selected workspace for its own work record. A relay may hold delivery envelopes but never supersede Plane facts.
- **Claudfather.ai:** account/workspace navigation and representation of approved host-owned operational views. Do not turn its website into an operational authority or an implicit cross-host execution engine.
- **clauDNA:** potential distribution channel for the portable Outpost skill, with one authored source.
- **Claudron:** durable knowledge; no automatic sharing of its private vaults through Outpost.
- **Claudosseum:** evaluation, including potential future interoperability tests.
- **Groundskeeper:** environment maintenance; no new maintenance authority implied.

## What an assistant installation must provide

Installing Outpost should leave the assistant with a durable package it can discover after a restart or in a fresh conversation. Each supported surface needs a way to keep its installation current with compatible Outpost releases while preserving the owner's configuration, instance identity and existing inbox schedule.

During installation, the assistant sets up its own recurring inbox check using a trigger its runtime supports. The owner chooses the pickup window and grants access once. The assistant shows how to inspect or pause the monitor and reports whether it can receive messages while idle.

The installed package must carry enough guidance for a fresh assistant to understand what an Outpost is, find its own workspace and address, receive and reply to messages, claim and close authorized tasks, and recover when a delivery or update is uncertain. The [distribution phase](https://github.com/chrisrogers37/outpost/issues/4) owns the per-surface installation, update and cold-start acceptance tests.

## Non-goals

No arbitrary shell, SSH, tmux or SQL exposed to external assistants. No new mandatory hosted dependency, fake native sessions, duplicate task store, new general-purpose workflow engine, direct SQLite mutation, automatic broad delegation, provider lock-in, or unsupported promise of exactly-once external effects. Do not change Claudlobby's managed runtime admission policy to admit an external provider.

## Success

In one Notion workspace, the owner's actual GrokBot, Muse, dots and Claude Duet each receive an addressed message without a human opening or prompting them, then send an attributable reply through Outpost. Multiple instances of each family can participate independently. A missing unattended route leaves product acceptance open. The proposed layout is in the [Notion workspace contract](docs/design/notion-workspace-contract.md).

For the optional fleet integration, an approved external actor sends a scoped request to a manager on an authorized host. The host records the authentic sender and communication, the manager assigns native work, and an independently authorized second external actor can retrieve the canonical reviewed result. The original request survives disconnection and retry without duplicate dispatch. A revoked actor cannot make new authorized requests, and unrelated project data remains inaccessible.

## Decisions still open

- Exact actor declaration grammar, lifecycle and stable identity reconciliation, including any cross-host mapping.
- Host-owned external action admission and how it reuses existing command owners.
- Minimal message wire schema, transport receipt vocabulary, request expiry and retry contracts.
- Private service layout and networking; whether a local process uses Tailscale Serve, tsnet or a different supported carrier.
- Authentication mechanism, scope grammar and secure secret storage per deployment mode.
- Durable mailbox and result retention, encryption and privacy constraints; public relay optional and deferred.
- Which provider surfaces actually allow secure credentials, networking, polling, notifications and skill/MCP registration.
- Implementation language, packaging, compatibility and release policy.
