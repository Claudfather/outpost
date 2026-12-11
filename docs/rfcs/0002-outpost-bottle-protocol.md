# RFC 0002: Outpost and Message in a Bottle

Status: proposed implementation; direction endorsed.

## Architecture

```
External assistant (portable skill, CLI, REST or MCP)
                 |
       Authenticated Outpost boundary
                 |
     Tailscale private transport (preferred)
                 |
     Host-owned external actor admission
                 |
  Claudlobby canonical commands and Plane
                 |
            Fleet manager -> workers
```

A cloud-only assistant may use a separately authenticated mailbox/relay reached over public HTTPS. A trusted host-side client makes outbound connections to that relay. The relay has delivery state only, not operational authority. Direct clients on the tailnet need no relay. Do not assume an agent's provider cloud can route to a private Tailscale address simply because its owner can.

## Bottle concept

A Bottle is a versioned asynchronous request or response envelope carrying a stable request identity, target, content, and correlation. It is not a second work item. Initial candidate envelope (for discussion, not a valid implemented contract):

```json
{
  "version": 1,
  "bottle_id": "<uuid>",
  "kind": "message",
  "target": {
    "host_uid": "<canonical host uid>",
    "fleet_uid": "<canonical fleet uid>",
    "recipient_uid": "<canonical actor uid>"
  },
  "correlation_id": "<opaque correlation id>",
  "reply_to": null,
  "expires_at": "<UTC timestamp>",
  "payload": {"text": "Investigate the failing authentication tests. Report findings; do not deploy."}
}
```

The host derives verified sender identity, delegation provenance and effective authority from credentials and locally approved grant state. Client-supplied identity/scope metadata is not proof. Pin target UID, actor, grant generation, canonical payload fingerprint, protocol version and request identity at admission. Use a canonical encoding for conflict checks. Exact wire fields, expiry clock handling and signature strategy are open decisions. Reject unknown versions, unsupported operations and oversized messages. Do not put raw access tokens, shell commands or provider credentials in envelope content or logs.

### Delivery and receipts

Keep these stages distinct:

| Stage | Meaning |
| --- | --- |
| queued | Durable delivery envelope accepted by transport, not host authorization |
| host accepted / refused | Host verified target, principal and current local grant or refused it |
| recorded | Canonical communication/operation recorded, with host receipt |
| delivery confirmed | Existing core evidence confirms recipient delivery at its stated strength |
| work linked | Authoritative work item exists and is linked to the request |
| result available | Canonical outcome can be retrieved by an authorized actor |
| acknowledged | External recipient confirmed receipt at the documented boundary |
| unknown | Effect may have occurred; inspect original request before further action |
| expired | Not eligible for new admission; does not cancel already-started effects |

Transport retry is at-least-once; no exactly-once claim. Deduplicate at the canonical operation owner using existing request UUID/receipt patterns, not solely a relay queue. Retries must retain identity and payload; same ID with incompatible context/payload fails closed. An uncertain effect is resolved by receipt inspection, not automatically resubmitted. A missing receipt is not proof of no effect. No silent failover to a different host or fleet. Do not infer completion from a provider acknowledgement. Keep request and result references separate from execution state, and expose explicit unknown/unavailable states.

A direct private path need not introduce a durable cloud queue. Offline delivery requires a durable sender outbox or relay, with documented storage, expiry, quotas, restart recovery and deletion behavior. The first direct mode may simply return unavailable if the host is offline. For outbound messages, permit polling first; provider-specific push is optional and qualified separately. Consume/acknowledge with durable cursors, not destructive fetches. Recheck active grants on delivery and retrieval, including queued items; revocation stops future admission, not already-started effects.

## Proposed API capability surface

Names below are conceptual; specify one canonical contract, then generate REST/OpenAPI, MCP and CLI wrappers. Avoid independent provider-specific behavior.

| Capability | Intended behavior |
| --- | --- |
| `list_fleets`, `list_projects` | Discover only admitted targets and allowed operations |
| `get_fleet_status`, `get_briefing` | Scoped canonical host reads |
| `send_message` | Initial ordinary message to a permitted manager or actor |
| `inspect_receipt` | Recover original operation outcome without replay |
| `list_inbox`, `ack_message` | Retrieve/ack authorized outbound communications |
| `get_task`, `get_result` | Read exact canonical work item and its evidence |
| `submit_task` | Later scoped objective submission through canonical core owner |
| `list_decisions`, `respond_to_decision` | Later explicitly granted decision workflow; do not imply human consent |
| `get_events` | Later bounded cursor-based updates with explicit source identities |

Define result envelopes for invalid, denied, conflict, unavailable and unknown separately. No arbitrary endpoint proxying, unrestricted query/SQL or shell. Reads cannot confer writes. A statement such as "do not deploy" is useful intent, but actual prevention requires enforceable host-side privileges and policy; do not advertise a guarantee based on prompt text alone.

## Private and cloud transport

1. Private mode: service bound to local socket/loopback, selectively exposed via Tailscale Serve or another reviewed tailnet-only mechanism. Apply tailnet policy and independent application grants. A tsnet node is an option, not a selected implementation.
2. Optional cloud mode: public HTTPS endpoint with bounded request interface, authentication, rate limits and no generic network forwarding. Private host polls or connects outbound; host rechecks local authority. Evaluate encryption, retention, relay compromise and response privacy before deployment. Tailscale Funnel is a separate public exposure option, not the default and not an authentication system.

## Portable skill and provider wrappers

One `SKILL.md` should teach discovery, target selection, authorization semantics, task versus message distinction, receipt inspection, polling, privacy, and the prohibition against guessing a target or claiming unconfirmed success. Secrets are provisioned through supported credential stores, never in a skill. Use capability discovery rather than provider-name branches. Provide a sample CLI client and conformance suite before adding vendor wrappers. Validate MCP and REST/connector support with real accounts; see provider validation plan.

## Minimal vertical slice

On one host and one fleet: register and locally approve two test external actors; use a private endpoint to submit an ordinary message; inspect the canonical receipt; deliver a native reply to the sender; retrieve an explicitly shared canonical result through the second authorized actor. Exercise a lost reply, duplicate request, wrong target, and revoked credentials. Only after this slice should we add durable cloud mailboxes or productize providers.
