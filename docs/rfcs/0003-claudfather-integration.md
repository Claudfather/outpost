# RFC 0003: Claudfather workspace and external actor representation

Status: proposed implementation; direction endorsed. Core contract review required.

## Existing boundary

Claudfather.ai supplies public/account and workspace navigation. The host owns operational UI, records, local workspace approval and action grants. Existing connected reads and actions do not imply arbitrary programmatic external access. Review the current [Claudlobby website boundary](https://github.com/Claudfather/Claudlobby/blob/main/documentation/architecture/website-boundary.md) and [connected session contract](https://github.com/Claudfather/Claudlobby/blob/main/documentation/architecture/owner-connected-read.md), and the reciprocal website implementation when available. Its exact current code was not verified when this seed was drafted.

## Proposed experience

Show external actors as peers in organizational/communication views, visibly distinguished from managed bots. Display provider label, declared role, admitted hosts/fleets, capabilities, current grant status, last confirmed communication or poll, and links to authorized canonical work and conversations. Do not render an external actor as a running or stopped native process. Unknown connectivity remains unknown. A user may initiate pairing and see requested permission scope, but the host owner independently approves or denies the exact identity and grant. Revocation is locally authoritative; a remote request pending host delivery must be displayed as pending.

Use the same operational UI/query owners as existing views; avoid a parallel website renderer or database containing copies of Plane tasks. Website account/workspace membership is not authorization to message a host. Reuse established host-qualified target and receipt binding; do not resend on navigation, reconnect or switching a host.

## Implementation slices

1. Read-only render of registered external actors using core-owned schema; distinguish native presence, external reachability and unknown states.
2. Human-facing setup and grant inspection through a reviewed host-owned approval path.
3. Communication threads, linked work items and delivery states; scoped inbox access and revocation status.
4. Optional multi-host presentation with explicit identity mapping and per-host access checks. No new automatic cross-host execution implied.

## Acceptance

- UI shows external actors without changing native bot status, utilization or service actions.
- Unapproved/unauthorized hosts reveal no private operational content. Account or host access loss fences stale views and streams.
- Grant changes are not represented as applied until confirmed by the host; no hidden broadening by UI.
- Original message and task identities survive navigation and reconnect; recorded, delivered and reviewed remain distinct.
- Existing standalone and connected views remain compatible.
