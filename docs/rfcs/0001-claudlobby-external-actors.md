# RFC 0001: First-class external actors in Claudlobby

Status: proposed implementation; direction endorsed. Requires core review before modifying Claudlobby.

## Context and current evidence

Claudlobby owns its fleet's configuration and runtime, a host-local Plane, a stable actor identity registry, and canonical communication, task and assignment records. Its current configuration distinguishes native bots and teams. Its Plane supports aliases resolved to canonical UIDs, strict contracts, body capture rules, and typed transmission evidence. Existing owner operations have purpose-specific local grants, and some explicitly require `human:` aliases. The transmission carrier vocabulary is closed. These are integration seams, not already-supported external-agent functionality.

Review the current default branch before implementation:

- [Project mission](https://github.com/Claudfather/Claudlobby/blob/main/PROJECT_MISSION.md)
- [Fleet configuration schema](https://github.com/Claudfather/Claudlobby/blob/main/documentation/fleet-yaml-schema.md)
- [Architecture](https://github.com/Claudfather/Claudlobby/blob/main/documentation/architecture/overview.md)
- [Observable Plane](https://github.com/Claudfather/Claudlobby/blob/main/documentation/architecture/observable-plane.md)
- [Website boundary](https://github.com/Claudfather/Claudlobby/blob/main/documentation/architecture/website-boundary.md)
- [Connected sessions](https://github.com/Claudfather/Claudlobby/blob/main/documentation/architecture/owner-connected-read.md)
- [`plane/contracts.py`](https://github.com/Claudfather/Claudlobby/blob/main/claudlobby/plane/contracts.py), [`plane/ids.py`](https://github.com/Claudfather/Claudlobby/blob/main/claudlobby/plane/ids.py), `plane/identity.py`, `operation_context.py`, `message_payload.py`, `commands/message_write.py`, `commands/task_write.py`.

Record the inspected commit SHA and exact supported APIs in the first implementation proposal. Do not rely on a stale design document as proof of runtime support.

## Concept

An external actor is an organizational participant whose runtime is not composed, launched, supervised or granted OS access by Claudlobby. It may represent a personal assistant, another organization's agent, a standalone local session or a different fleet. Being represented does not confer authority. An external actor is distinct from the human owner delegating limited authority to it.

### Candidate declaration (not current YAML)

```yaml
fleet:
  name: example-engineering
  manager: lead
  bots:
    lead:
      expertise: [orchestration]
    engineer:
      expertise: [software-engineering]
  external_agents:
    dot:
      name: Dot
      provider: openai
      role: personal_chief_of_staff
      transport: outpost
      permissions: [read_status, send_messages, submit_tasks, read_results]
    muse:
      name: Muse
      provider: meta
      role: personal_assistant
      transport: outpost
      permissions: [read_status, send_messages, read_results]
    grokbot:
      name: GrokBot
      provider: xai
      role: research_assistant
      transport: outpost
      permissions: [read_status, send_messages]
```

Treat declared permissions as a requested capability ceiling; a separate, locally approved and revocable binding grants actual access. Scope further by target host, fleet, project and action. Configuration and grants must never contain provider credentials in plaintext. Define how managed configuration changes intersect with existing grants; expanding a declaration must not expand an active grant silently.

## Identity contract

Candidate aliases: `external:dot`, `external:muse`, `external:grokbot`. These are examples, not a finalized global namespace; assess fleet-scoped names and collision behavior. Reuse the host's canonical actor UID authority rather than creating a second actor table in Outpost. Register explicit external identity type, metadata and status using the core registry's supported publication/reconciliation path. Bind actual credentials to exact actor UID and grant generation, not a user-supplied alias. A display name change or credential rotation must not fork identity; removal/re-add semantics and tombstones need a decision. Across hosts, correlate separately approved bindings to the same external principal, not by matching display names or assuming host-local UIDs are globally interchangeable.

External actors must not mint fake `bot_instance` records, Claude session IDs, runtime heartbeats or supervisor units. Distinguish external connectivity or last successful poll from managed process health. Organizational relationships are metadata, not authority. Preserve the original human owner and delegation provenance distinctly from the external sender.

## Canonical communication and lifecycle

| Plane family | Expected integration |
| --- | --- |
| identity_registry | Register/resolve approved external actors |
| registry_snapshots | Versioned external actor metadata and relationships |
| communications | Native sender/recipient attribution, body and reply chain |
| work_items / assignments | Canonical manager-led work after valid admission |
| events | Delivery, acknowledgement, progress, escalation, completion and review evidence where supported |
| workstreams | Optional ongoing collaborative responsibilities |
| comms_fts | Search only content allowed by capture and read policy |

Use shared core application command owners and canonical ingest. Do not write Plane SQLite tables directly or emit unverified external facts into the recorder socket. Add a narrow external operation context if existing human-only contexts cannot safely represent this case. Never label the external sender as the owner to reuse human grants. Identify changes to strict enums, provenance, alias resolution, registry reconciliation, read queries, privacy enforcement, migration and existing UI rendering. Keep native messages and existing history backward-compatible.

Start with an ordinary manager-directed message, not a new direct worker dispatch path. Determine if creating a task request is currently separate from actual work creation: a message asking for work is not proof of a work item or assignment. Attach a canonical work item ID only once the authoritative core creates it. Use existing delivery receipt semantics and preserve distinctions between recorded, sent, recipient-acknowledged, completed and reviewed. The request ID must survive retries and be inspectable without replaying effects.

For outbound replies, a native manager sends to a configured external actor using a reviewed route, and Plane records the communication. Outpost can hold a delivery envelope for later retrieval. Report the last confirmed step accurately; a mailbox write does not prove the external agent consumed a message.

## Acceptance and regression gates

- Existing configurations without `external_agents` behave as before. No new required daemon, network service, dependency or native runtime.
- Register a declared external actor with no service startup or fake session; stable identity across recompose, process restarts and supported renaming.
- Reject unapproved, disabled, revoked, wrong-host, wrong-fleet, wrong-project and spoofed sender requests.
- Native manager receives one authenticated message, recorded in Plane with the external sender and actual delegated provenance; reply joins the same conversation.
- Existing human-only and manager/worker authority paths continue to reject inappropriate external calls.
- Same request ID and payload returns original receipt; conflicting payload under same key fails; lost responses cannot cause blind duplicate dispatch.
- Capture modes, message bounds and read scopes apply to content, search, exports and reply data.
- Existing native actor, session, transport, task and org chart tests remain green. Add focused tests for external identity, registry changes, ingestion and absence of supervisor effects.

## Open design review

Decide whether metadata belongs in a new external actor registry facet or existing typed registry payload, how source claims are authenticated, and the precise existing command extension seam. Review core admission and migration policy before selecting implementation. Keep the entire first slice on one host; cross-host federation and native runtime expansion are not part of this RFC.
