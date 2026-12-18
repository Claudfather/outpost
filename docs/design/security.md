# Security and reliability review checklist

Outpost is a privileged interface to autonomous software agents. A seemingly harmless message can prompt a manager to execute tools available to its OS identity. Treat untrusted message content as data and authorization as independent from instruction text. Scope and constrain the downstream runtime where a requested policy requires enforcement.

| Threat | Required control or design review |
| --- | --- |
| Assistant impersonation | Individually revocable credentials bound to canonical external actor identity; host checks exact target and grant generation |
| Confused deputy | Separate owner, sender and recipient; capability and project scopes at admission and reads; no implicit human authority |
| Prompt injection | Do not let retrieved content grant permissions or direct unrelated actions; enforce protected operations outside prompts; test injected instructions |
| Broad native access | No generic shell, tmux, SSH, filesystem, database, network proxy or arbitrary core endpoint exposure; least-privilege OS/process identity |
| Replay and duplicate work | Stable request identity, canonical conflict checks, durable receipts and inspection; no automatic replay after unknown effects |
| Revocation race | Recheck local grants at relevant admission/delivery/read boundaries; specify in-flight behavior, distinguish requested from applied revocation |
| Cross-host data leak | Host-qualified target and receipt IDs, no fallback to another host, no display-name authorization |
| Relay compromise | Treat relay as untrusted for authority; host verifies requests and scopes; minimize stored data; design authenticated envelope integrity and confidentiality before cloud rollout |
| Secret exposure | Never embed credentials in config samples, skills, message contents, URLs, logs or commits; rotate independently; use provider-supported secure credential stores |
| Sensitive content leakage | Respect Plane capture modes and content limits, minimize data in external responses, enforce reads on search/results/events; relay retention separately constrained |
| Availability and abuse | Request bounds, rate limits, quotas, timeouts, expiry, backpressure and controlled recovery; no unbounded queue or retry loops |
| Misleading success | Record only observed delivery/result states; distinguish transport acceptance from core admission and review |

## Standalone checkout and time integrity

- A monitor cannot turn a chat instruction or an owner recovery grant into a directed checkout. Require a verified human with explicit project direction permission, the designated assistant’s own current claim grant, both current enrollments and the exact task revision and request. Reject substitution before consuming the direction. Recheck the accepted mode before work. Restoring a receipt cannot revive permission.
- A renamed Notion property keeps its ID. Reject a replacement that merely has the expected label. A rounded display date cannot establish the ordering of two events in one minute. Require independent exact evidence for legacy upgrades and hold pickup on gaps. Matching text and dates checks representation only. An editor can change both, so these fields cannot establish authorship or authority.
- The [v2 conformance checks](../../contracts/v2/README.md) use synthetic authorization and a single writer. The live admission and claim-race proofs remain separate gates.

## First-slice review

Document what authority the local host adapter runs under, how a principal proves identity, which core operation it may call, what process actually enforces project restrictions, and how results are filtered. If existing core reads expose a whole deployment or existing command owners require a human caller, do not proxy them as-is to external agents. First design a scoped, explicit extension.

Private network admission is not an application grant. Tailscale ACLs/tags limit reachability; separate host-owned application policy limits what authenticated clients can do. Public ingress and relay qualification are deferred until local security tests pass. Do not log raw credentials, bypass existing approval steps, or imply an external actor's approval is a human decision. Include a threat model update and negative tests in each implementation PR.

## Personal discussion

A shared editor can change a profile, relation, writer label or proof field. Treat the whole board as shared input. Keep current owner policy, original evidence and logical-to-physical bindings independently of those rows. The [Personal fixture](../../contracts/v3/README.md) separates structural import from assessment. Reject a mismatched scope, task, pair, revision or page. Hold an unconfirmed binding, changed key or failed proof for inspection. Never turn a reported read or an editable label into authority. A paused profile may retain direct access through its Notion connection. Test that withdrawal separately from any decision to revoke the underlying connection.

### Personal setup and invitations

An attachment or a copied project link can be forwarded. Use the [starter](../setup/personal-package.md#prepare-a-local-copy) on demand only. Check the intended installation, latest project approval, actual sharing and the independently saved mapping before joining. Only explicit owner setup can create a workspace or its databases. A direct private owner request can [add one project row](../../skills/outpost/references/personal.md#add-a-project-to-home) in an existing approved directory. A scheduled check, invitation or board message cannot authorize that request. Keep personal mappings out of the distribution. A guest with a missing invitation must stop instead of creating another board. Confirm the owner approved the audience before sharing even a project link.

### Interrupted Personal writes

A routine can continue with an in-memory draft despite an empty save. A restored journal can also appear unused. Keep the first reservation independently of editable content and the journal's rollback domain. Compare the committed record from a fresh reader before any post. A matching old reservation permits inspection only. Stop on missing independent evidence, a mismatch or changed permission. If the journal and its witness can both roll back undetected, leave automation off.

The [discussion tests](../../contracts/v3/tests/test_personal.py) interrupt a process before and after a simulated board write and exercise loss, substitution and an identical retry after restore. They model independent evidence and current permission checks. They cannot establish atomic enforcement by a remote writer or recovery on a provider.

### Resuming an existing project

The [comment preview](../setup/project-inbox-trial.md#resume-one-existing-project) is narrower than normal page access. Names, account bylines and text never authorize a write. Before an early synthesis match the winning native opening to this installation's private receipt from an earlier visit. Neither an operator recap nor an earlier grant qualifies. Never infer revocation of a Notion connection from stopping this procedure.

Keep one independent sequence of three slots per run, project and participating writer. Role changes and split threads share the sequence. Verify the earlier committed slots against independent evidence before advancing. Keep a reservation spent even if input or budget changes before the final read. A provider without safe independent storage must leave automatic comments off. Native writes by different participants can overlap. Keep both originals, hold contradictory answers and record the limitation.

### Installing a monitor

An interrupted install can leave a running job after the provider loses its reply. Check the [native schedule](../setup/personal-package.md#where-the-inbox-check-lives) by the stable binding, including paused jobs, before creating one. Require duplicate prevention across simultaneous installers. Leave an unknown outcome unresolved. A package update must preserve pause and requalify changed controls before resuming. Setup status never grants access to messages or work. Recheck the actual installation and current scope on every wake.

### Personal helper boundary

The [reservation rehearsal](../setup/reply-helper.md) supports reserve and inspect for replies and, by explicit CLI selection, organizer questions and final notes. Only the trusted launcher selects the binding, approved discussion, private journal and independently provisioned approval database. It must retain the same discussion across restarts, check the original brief and eligible replies, and invalidate stale approvals. Choosing a new discussion would bypass duplicate detection. The helper can consume an exact current approval and compare a saved intent. It has no connector, message content, general file tool, task authority or delivery operation.

The two paths must be ordinary files in disjoint directories. Disjoint paths on one computer cannot guarantee independence from the same restore, owner or account. An actor able to replace the executable, change launcher arguments, edit either store or use a separate native connector is outside this check. The binding fingerprint is public context for matching, never an authenticator. Do not expose this configuration to untrusted callers or point it at real approvals. Protect current owner decisions, original reply bytes, caller identity and the write boundary separately before any production use.

A failed local commit after consuming an approval can leave a spent step with no local copy. Hold for inspection even if the same request is submitted. A complete rollback of both stores remains undetectable here. Never issue replacement approval to repair an unknown send.

### Personal package updates

A message, board attachment or shared software directory cannot choose a release. Protect the bootstrap launcher and both approved hashes independently of staged bytes. Review the full guide text for policy changes before pinning it. The [one-patch rehearsal](../setup/personal-package.md#rehearse-a-staged-update) checks the exact archives without extracting or executing candidate code. Enforce the existing file set, a forward patch version and unchanged scripts, operations, permissions and notices. A failed check preserves the verified bootstrap. A damaged active installation blocks use. Directory locking coordinates cooperating processes on one filesystem only. It cannot isolate Bots with the same OS access or detect whole-store rollback. Keep authorization, reservations and private per-instance state outside the software store. Recheck permission independently on every wake.
