---
title: Outpost first private connection and portable skill
type: decision
status: draft
owner: Outpost product owner
created: 2026-12-11
repos: [Claudfather/outpost, Claudfather/Claudlobby]
---

# Outpost first private connection and portable skill

## Product decision

Build for our own fleet first. An owner pairs one Outpost with one Claudlobby fleet. From an assistant with the Outpost skill, the owner can find the approved manager, send a question, close the assistant and later inspect the reply. A second, independently authorized assistant can recover a specific reviewed outcome that the host has released to it.

The owner has approved Notion as an optional complete system of record and requested Groundskeeper-style skill distribution inside Outpost. Claude and Codex desktop and CLI sessions are desired destinations. This specification proposes the first usable increment and the acceptance boundaries for each follow-on capability.

## What the owner configures

- **On Claudlobby**, select the fleet, project and manager, declare the participating external actors, and approve which Outpost installation and actor credentials may communicate. Set send, receipt lookup and reply/read access deliberately. Keep native operations and permissions at the host. A single installation can carry requests for more than one actor only if the host can verify each identity independently.
- **On Outpost**, select the Claudlobby adapter and supply the expected host identity, private endpoint, intended scope and private credential reference. Confirm the selected target on first contact. A successful authenticated exchange returns the current manager identity, contract version, allowed operations and generation for this actor. Store a reusable route bound to that target. Revalidate before use. The bootstrap can start on either side with an owner-provided reference. The exact invitation, credential and wire format belong in Forge.
- **On the assistant**, install the portable Outpost guidance and select a configured connection. The skill can explain setup and show the difference between a missing route, an unreachable host and denied access. Credentials stay in the host's or client's protected configuration. A skill package, a Tailscale address or a shared Notion account cannot enroll an individual assistant.

## What the first pair does

1. Over the private route, an enrolled actor sees only its approved manager and operations. The manager can identify the real external sender and the selected Outpost connection. The same installation with a different actor credential receives only that actor's grants.
2. The actor sends a Bottle with a stable request ID. Core admits it at the message owner and sends it to the selected manager. The reply is recorded against that parent. Outpost retrieves the reply over the existing connection. This direction needs no publicly reachable listener at Outpost. A private send while disconnected reports unavailable or uncertain according to the evidence.
3. Sending a message and admitting an objective are distinct. The proposed policy allows the manager to admit an objective only under a separately enabled, actor- and project-specific delegation grant and matching team policy. Otherwise a delivered human request is required to start native work. The manager chooses assignments and existing owner gates apply to protected effects. The first communications test needs only a question and a reply.
4. If the owner publishes a reviewed result to a second actor, it can retrieve the selected revision after the first actor disconnects or loses access. The second actor sees its own permitted projection. Completion, review and receipt of the answer are separate facts.
5. Rotating or revoking access, replacing the host or selecting a different manager invalidates stale authority. Check the current grant at send and before returning private data. If delivery may already have happened, inspect the original request on the original host. An ambiguous effect remains unknown until there is receiver evidence.

## What ships in the skill pack

Outpost owns one canonical Agent Skills directory with the instructions and bundled references needed for target selection, send, inspect and result recovery. Use Groundskeeper's five native manifest/catalog layouts with Outpost identity, synchronized versions, upstream attribution, reproducible exports and a verification manifest. A private pinned checkout or verified release asset is sufficient for our own installations. Package creation grants no runtime permissions.

Start native qualification on the local Codex and Claude Code clients we use. Keep independent rows for desktop and CLI. Generate the Grok private-registration and personal Muse editions from the same source, and qualify Cursor's native metadata. Where a system uses shared instructions or a connector, distribute a versioned edition it can load. The goal is broad availability. For every claimed integration, record which release installed, how the agent found the skill in normal language, which reference it loaded, and which scoped operation succeeded. An unfamiliar surface can consume the shared contract without a bespoke runtime adapter.

## Notion and other destinations

- **Notion-owned project.** A standalone instance may keep projects, requests, replies, receipts and reviewed results in the selected workspace. A user can submit from one supported connector and recover an authorized result from another. Bind explicit submission to the actor, exact revision and destination. The proposed default treats a shared connector as a single named integration and requires separate approval before it starts work. Protect receiver and reviewer evidence from ordinary page edits. A private host can pull approved submissions outbound.
- **Fleet work requested through Notion.** The Notion request links to the host-issued work and receipt IDs. The host owns fleet grants, facts and dispatch. Expose in Notion only the result explicitly released to that workspace audience.
- **Native session route.** Separately enroll an existing session with its host, profile, native surface, stable conversation ID and allowed action. First prove receipt and correlated reply in the original, already-open Codex thread. Qualify Claude Code, Claude Desktop Code and other surfaces individually. Opening, queuing, delivery, waking and steering are distinct capabilities. The proposed first release leaves unattended wake and steering disabled. A manager starting a fresh message to a native session requires its own send and receive authority.
- **Later harnesses.** Use the same pairing requirements and operation/receipt meanings. Each adapter reports the operations its destination actually supports. Add a second backend against fixtures or a real user workflow before extracting a general adapter framework.

## Acceptance before calling it usable

| Demonstration | Observable result |
| --- | --- |
| Pair from clean configurations | One approved host, manager, Outpost and actor agree on the same scope. An older core with no external-actor support reports the capability unavailable. A second host with the same display name cannot receive a request. |
| Send, reply and reconnect | The original actor and manager appear in the host record. Interrupt after possible delivery and reconnect with the same request ID. Observe one native effect or an explicit unknown. A queued or recorded request alone cannot claim receiver delivery. |
| Revoke and share | The revoked actor loses send and private read access immediately for later admissions. The second actor can fetch only its explicitly shared reviewed revision. |
| Install the skill | On our chosen first native client, install from a pin, use ordinary wording to select the skill, verify its loaded supporting reference and perform the scoped request. Repeat on the second client before claiming it. Verify update and removal for each claimed install route. |
| Qualify the optional targets | In a separate Notion-owned project, recover the result without Claudlobby. For a native session, verify the actual receiver, wrong-host/wrong-profile denial, and recovery after a lost acknowledgement. Each target earns its own support record. |

## Delivery and approval

The first build goal is the Claudlobby pairing and private manager round trip exercised by a real local client with the packaged skill. Notion, extended vendor qualification and unattended session operations are independent of that first milestone. Keep the decision in #1, the host actor and grant in #2, the private round trip in #3, and the portable distribution and parity work in #4. Forge will choose the bootstrap mechanism, credential binding and initial package/language with the owning maintainers. The next approval is this product specification.

[Phase 0 review](https://github.com/Claudfather/outpost/pull/5) · [Existing issues](https://github.com/Claudfather/outpost/issues/1) · [Groundskeeper scaffold provenance](https://github.com/chrisrogers37/groundskeeper/blob/db1b15cf6103929e243f73d6e344eba81000a0d9/UPSTREAM.md) · [Groundskeeper installation evidence](https://github.com/chrisrogers37/groundskeeper/blob/db1b15cf6103929e243f73d6e344eba81000a0d9/docs/support.md) · [Claudlobby message routing](https://github.com/Claudfather/Claudlobby/blob/bc9a9c1936b00302c63ad69caf2f0f0b9fcb0857/claudlobby/message_context.py#L104)
