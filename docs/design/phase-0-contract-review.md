---
title: Outpost phase 0 contract review
type: review
status: draft
owner: Outpost architecture review
created: 2026-12-11
repos: [Claudfather/outpost]
---

# Outpost phase 0 contract review

## Summary

Keep Outpost as an optional protocol and client package. For a Claudlobby fleet, put the first private endpoint and its admission checks in Claudlobby. The proposed first demonstration is for a client on an approved device to send a message to one manager, reconnect, inspect the original request and read the manager's replies. The durable offline Bottle service is a later decision.

The owner also wants an optional instance whose entire work record lives in Notion, and wants to reach existing Claude and Codex desktop and CLI sessions. These directions can work together. A person could submit a request in Notion for an enrolled Codex thread and later read its reply in Notion from Claude. The two proofs that matter are who authorized the request and what the addressed session actually received. The backend and session designs below are proposals. [Notion as the system of record](#notion-as-the-system-of-record) · [Routing into an existing session](#routing-into-an-existing-session)

**The smallest missing piece is a host-recognized external sender.** The current parser can absorb the proposed YAML without creating an actor. Send accepts a bound human or a generated bot, and a recorded reply without a native destination requires a human parent sender. Core already owns much of what happens between those two boundaries, including a locked request receipt, canonical communication and receiver evidence. [Fleet parser][config] · [Route binding][route] · [Receipt codec][receipts] · [Send workflow][appmsg]

**Messaging and delegation need separate acceptance tests.** The packaged starter team admits work only on an explicit delivered human request. Delivering an external message can satisfy the communication milestone while leaving work unstarted. An independently authorized second assistant needs an explicit publication of a particular result. The first reply can be an acknowledgement, and closing the task alone proves neither publication nor independent review. [Starter mission][starter] · [Reply reader][queries] · [Reviewed text return precedent][reviewreturn]

**Review status.** The owner endorsed the product, private-first connectivity, independently authorized external actors, manager-led work, host authority and optional interfaces. The grammar, credential, grant scopes, package, license and service layout below are recommendations awaiting review. Issue #1 is the decision gate. The tests described below exercised existing contracts. Acceptance on a real host or provider remains outstanding. [Mission][outmission] · [Phase 0 issue][one]

## Evidence

### Sources and boundaries

Default-branch snapshots retrieved through GitHub on 2026-12-11. The core, website and clauDNA pins below include merges through 22:54 UTC. The deltas from initial inspection involved core CI/test setup and documentation, website build and test tooling, and clauDNA worktree maintenance. [Core delta][coredelta] · [Website delta][sitedelta] · [clauDNA delta][dnadelta]

Links below point to those revisions unless they identify an issue, PR or external standard. Reviewed the nine seed files and the full bodies of Outpost issues #1–4. GitHub search covered open and closed issues and PRs using mailbox, external agent/actor/assignee, A2A, operation context, identity, receipt, recorded reply, transport, workspace and related terms. Search is lexical. Issue proposals and authors' reports supply history, while the pinned implementations and local checks establish the baseline.

| Repository at review | Owning contract and consequence |
| --- | --- |
| [Outpost at 13e6331][outroot] | Nine planning files and four issues. The RFC examples describe candidate behavior. The roadmap places portable clients before cloud durability, provider qualification and extended actions. [Roadmap][roadmap] |
| [Claudlobby at 8e40478][coreroot] | Python compositor, configuration, runtime selection, grants, command owners, Plane persistence and both operational UI modes. The mission requires owner review for identity provisioning, dispatch changes, required dependencies and cross-host coordination. Claude Code execution ships. F18 admits Codex by name, while the validator gates its execution adapter. External membership is independent of that runtime decision. [Instructions][coreagents] · [Mission][coremission] · [Validator][validator] · [F18 decision][f18] |
| [Claudfather.ai at 4a328a3][siteroot] | Next.js owns account sessions, workspace membership and exact saved targets. A separate publisher in the same repo verifies the core UI. The connected document and workspace-entry tickets have different audiences and purposes. The website rechecks membership and target generations around issuance. The host verifies its own local binding and grants. The demo is synthetic. Both UI locks point to core `a9627ecdc3e0b0a3c4d8401bb2529879977a6e74`, older than the inspected core tip. The setup release lock explicitly says `cold_start_qualified: false`. A future UI change needs a reviewed publisher pin. [Site instructions][siteagents] · [Host contract][hostcontract] · [Entry issuer][entry] · [Publisher][publisher] · [Connected lock][uilock] · [Setup lock][setuplock] |
| [clauDNA at 5f2e184][dnaroot] | Upstream describes v0.36.1. This review used the installed v0.36.0 Codex package with 37 declared skill paths. clauDNA owns methodology, package routing, private artifacts and scoped continuity. Its session IDs identify engineering sessions. Use a single authored client skill and, if accepted by maintainers, package or pin it through the catalog. Treat execution on each host as a separate qualification. [Mission][dnamission] · [Installed-release Codex mapping][codexguide] · [Release manifest][dnamanifest] |
| [Claudron at a82238a][vaultroot] | Capture/edit, note scope and Git-backed knowledge have an existing owner. A project grant to fetch a reviewed result must never traverse a vault or grant recall, capture, file access or cross-session discovery. If a canonical result references a note, share only a separately approved representation. [Ownership decision][boundary] · [Capture engine][capture] |
| [Claudosseum at f62a8a0][arenaroot] | Historical arena, skill promotion contract, tenant-scoped tooling and an MCP package. GitHub reports the repo archived. Current clauDNA retains promotion validation and can release without the arena. Use local wire fixtures first. Reusing the arena's registry or tenant model would add a second authority. [Arena mission][arenamission] · [Promotion contract][promotion] · [clauDNA mission][dnamission] |
| [Groundskeeper at db1b15c][gkroot] | Independently housed under `chrisrogers37`. Reads exact targets and native recovery evidence through existing authorized connections. Reuse the support practice of recording target, route, check time and unresolved effects. Its provider packaging and acceptance records give Outpost a tested starting point for skill loading on Muse and Grok. Those records concern Groundskeeper v0.2.0 at the listed pins. [Native acceptance][gkaccept] [Mission][gkmission] · [Connection procedure][gkconnections] |

### Where the contracts actually meet

| Concern | Implemented behavior | Consequence for Outpost |
| --- | --- | --- |
| Configuration and publication | Authored and sealed inputs share `_fleet_document`. `FleetConfig`, bot coercion, teams and the manager drive validation, composition and supervision. `activation_identity._validate_roster` checks an exact per-fleet keys-and-UIDs shape. Git selections carry revision/fingerprint and sealed selections carry activation/plan/release. [Parser][config] · [Public validation][configval] · [Activation bindings][activation] · [Selection][route] | Introduce an optional, strictly parsed external section. Keep external keys out of bot/manager bindings. Either validate its own host-owned facet against the same selection or version both binding writers and readers. A package upgrade and explicit feature negotiation must precede enabling the capability. |
| Identity and registry | `identity.resolve` allocates provisional rows keyed by kind and alias. The parent conflict check prevents reparenting. Registry scan assembles typed snapshots and applies scoped tombstones on complete scans. A bot snapshot confirms a `bot_instance` and a separate actor. The registered snapshot types and SQLite constraint exclude external actors. Parent derivation for parties recognizes `bot:`. [Identity][identity] · [Snapshot codec][contracts] · [Emitter][regemit] · [Ingest][ingest] · [DDL][regddl] | Use the existing `actor_` UID, explicit fleet parent and confirmed external facet. Seeing a string in an event, a provisional identity, an old snapshot or a provider name cannot establish admission. Extend both emission and current/tombstone reads. |
| Ingress and authorization | Native Serve ingress resolves the actual source through Tailscale WhoIs and checks its realm. The human path checks user/node identity. Connector/member paths have separate peer bindings. Direct and connected owner sessions and message, nudge, feedback and permission grants have distinct checks. Tagged workspace-connector reads require separate local approval and signed workspace context. [Ingress][ingress] · [Local authority][owneraccess] · [Connector][connector] · [Workspace contract][workspace] | Reuse the private transport verification and generation-checking patterns. A verified tailnet peer, browser token, website assertion, tagged reader or owner setup card alone lacks an external-actor grant. Two assistants on one device need distinguishable application credentials. |
| Sender and destination | `bind_task_context` resolves a generated bot or an existing human. Mutation paths can register a local human on first contact. `resolve_message_route` positively requires the human context when there is no generated origin and freezes both recipient and manager native destinations. `OwnerMessages.send` rechecks authority after route resolution, requires durable reservation, then calls the shared application owner. [Operation context][context] · [Route][route] · [Owner send/inspect][ownermsg] · [Application owner][appmsg] | Add a purpose-specific external principal and route constructor inside core. Keep common manager route selection, mutation admission and delivery. Calling local CLI as the OS owner, supplying `--by` or wrapping the website's existing endpoint would give the wrong identity or scope. |
| Request, recording and transport | RequestStore locks a fleet/UUID, freezes parties, route, semantic digest and expected facts, and persists stage/attempt state. The message envelope sets `source_ref=request:<uuid>`. Reconciliation checks committed content. Native send can continue with degraded recording even when a durable reservation was required. Current receipt provenance accepts absent, setup-finish or a specific connected shape and sits outside the immutable intent comparison. [Receipt codec][receipts] · [Encoder][payload] · [Record/send order][msgops] · [Request read][reqread] | Bind actor, grant generation, operation, target and effective scope **inside** external request equality. The existing communication payload's optional `idempotency_key` is a stored field. The operation owner must reserve the UUID before a native effect. Require a committed communication and durable reservation before the first native send. Preserve ambiguous attempts for inspection. Keep ordinary native semantics compatible. |
| Replies and scoped reads | The positive human-reply path records an answer to the original parent with one recording stage and no native transmission. `wait_for_reply` returns the earliest direct reply. Message list pages omit bodies and use a bounded window and scoped cursor. Row visibility recognizes a human operator or participating native bot. Owner-connected reads also expose broad surfaces including search, org and stream. [Reply command][msgwrite] · [Reply codec][receipts] · [Point/list/wait queries][queries] · [Connected reads][conread] | Add positive external-parent and exact-participant predicates before selection, counts and pagination. Read all later authorized replies to that parent with a scoped cursor. Avoid a general owner read proxy. |
| Results and UI | Ordinary chat encoding omits task and assignment links. Manager-side `task.admit` and `assign` create distinct records. Reviews can depend on independent evidence about an exact revision. Some review queries intentionally span fleets on one host. Org tree folds fleet keyframe bot edges; the native roster feeds counts and actions. [Payload][payload] · [Task writer][taskcmd] · [Task owner][tasks] · [Review query][reviews] · [Org tree][org] · [Renderer][renderer] | A reviewed result needs a canonical work link, evidence and its own sharing decision. Keep external actors visible as organizational participants with distinct connectivity and capability fields. Extend the host renderer that reads the org projection and test both direct and published views. Keep service controls, utilization, heartbeats and per-bot counts on managed actors. |

### Decisions and overlapping work

- **Resolve the outbound ownership question once.** Open Claudlobby #2340 proposes a local whitelist, ACK/leases, bounded redelivery, a WebSocket/long-poll carrier and a Git mirror. The author explicitly asks whether existing messages/tasks can replace the mailbox. Recommend one declaration and canonical conversation in core. A later Outpost outbox may store only transport state. An ACK can redeliver an envelope under a defined policy, never rerun manager dispatch. No mailbox implementation was established at the pin. [Mailbox proposal][mailbox]
- **Reserve objective admission for its current owner.** Open #1739 records a prior external filing and the owner's objection to parallel task writers. Its historical batch is evidence of demand. The pinned task owner already performs canonical admission. The first slice sends ordinary chat, and future objective intake should use that owner after a manager decision. Runtime observation #2145, execution adapter #2149, cold first-team acceptance #2002 and restart continuity #986 have their own gates. [Admission decision][filed] · [Task owner][tasks] · [Observability][obsissue] · [Execution][execissue] · [First team][coldissue] · [Recovery][restartissue]
- **Reuse the reply and delivery work already merged.** #2095 delivered carrier-free human replies, #3061 scoped message listings and #3192 a starter-team practice for returning reviewed text in the original conversation. Open #3249 concerns native file handling, #2436 ambiguous receipt errors and #2397 interpretation of attempts/evidence. Preserve their semantics. External clients receive approved result content or references, never a host pathname to read. [Human replies][humanreply] · [Message list][listpr] · [Reviewed return][reviewreturn] · [File follow-up][filefollow] · [Receipt causes][errorissue] · [Attempt interpretation][attemptissue]
- **Identity labels and operator fallbacks have known costs.** Open #3297 describes Telegram username reassignment. #2064 describes ambient timer invocations attributed to a local human. Both argue for binding credentials to a confirmed UID and for a dedicated origin that cannot select a fallback identity. [Telegram identity][tgissue] · [Timer origin][timerissue]
- **Keep setup and presentation on their existing tracks.** Core #3188 proposes editing team settings through the existing host configuration owner. Website #342 is a team-design vision, and website PR #345 already updates the pinned core release. External actor enrollment and status should extend the host contract after the private slice. A saved address, pinned browser transport or completed setup gives no evidence of external-agent access. [Core settings][settingsissue] · [Site vision][sitevision] · [Publisher pin][pinpr]

## Proposed contract for owner review

### Declaration and principal lifecycle

A proposed declaration for a single project might read as follows. Names identify example capabilities for discussion. They have no current parser or wire compatibility.

```yaml
fleet:
  external_agents:
    research-assistant:
      display_name: Research assistant
      requested_actions: [message.send_manager, receipt.inspect_own, reply.read_own]
      projects: [manual]
```

The map key is a stable local identifier. A qualified alias such as `external:<fleet>/<key>` prevents equal keys in distinct fleets from sharing a row. Reject duplicates during YAML decoding, malformed keys, unknown fields/actions, references outside the active project's registry, collisions and references from native teams, manager, workers or supervision. A display label or optional provider description may change without changing the UID. Only core registers a confirmed `actor_` under the exact fleet. Its external snapshot has no instance, session, account path or native unit. An omitted section means zero external participants.

Effective access is the intersection of the current declaration, the live local grant and the requested operation's target. Expansion requires fresh local approval. Shrinkage, disablement and removal fence the old generation immediately on publication. An incomplete registry scan cannot establish removal or revive access: require agreement between the selected active configuration, a confirmed current facet and the local grant before acting. Retain a tombstone and historical message attribution. Recommend reserving the old key, requiring explicit local reactivation and a fresh grant for the same principal, and assigning a new key/UID to a different principal. Reissue after credential rotation preserves the actor and fences the old credential. Cross-host sameness needs a separate later owner binding.

An alternative with a smaller schema change stores the participant list in the fleet keyframe and has its host ingest owner confirm actor UIDs. That avoids adding a snapshot type but couples every identity lifecycle to a fleet payload revision and needs explicit per-actor retirement and current-membership lookup. The separate facet is preferable if org, grants and historical queries need actor-level lifecycle. Core should choose between these representations before changing the schema.

### Admission and manager workflow

1. The local operator approves the exact actor UID, host/fleet/project UIDs, manager recipient, allowed operations, verified peer restriction, expiry and grant generation. Start with an individually issued high-entropy credential over authenticated private TLS, stored in the client's credential store and verified using a host-held digest. Provision through a local operator action. The host records the approving principal separately. The credential proves possession of that enrollment, without attesting which human typed a prompt or which model ran. A shared provider account needs a distinct approved identity or is ineligible.
2. A purpose-specific core endpoint accepts only a versioned send, inspect or read-replies operation. A sample send contains a canonical request UUID, exact target, bounded UTF-8 text and expiry. Resolve one current host/fleet/project/manager tuple. Derive sender, approving principal, action and active generation at the host. Reject unknown fields, versions and oversized input. Treat a supplied actor, root, filesystem path, command, permission grant or forwarding URL as invalid. Use exact private origin, bounded body/time, per-grant quotas and generic denial before disclosing target existence.
3. Under core's mutation admission, recheck the same binding immediately before committing/dispatching. Serialize the authority check and the irreversible dispatch decision against revocation, or define and test an equivalent reservation boundary. Revocation blocks every later admission and private response. An operation already admitted may finish and keeps its original attribution. This is a new caller type on the existing message workflow. It carries no general `TaskOperationContext` authority to admit, assign, approve or deploy.
4. Route an ordinary chat to the configured native manager and retain core's real sender/recipient UIDs, canonical message ID, capture policy and tmux receiver evidence. The external ingress is provenance; the manager delivery is still tmux. No new carrier enum is needed for that leg. Record the request reference and a bounded, host-derived admission reference that lets an authorized host reader resolve actor, approving principal, target and generation. Use a public-safe admission identifier separate from the private verifier. Keep raw credentials, private grant handles and full receipt internals out of clients, logs, skills and native prompts. Version the Plane projection/receipt codec where needed. Existing connected provenance cannot supply this evidence.
5. For a native reply, require the exact original message, the original recipient as replying manager and the verified original external sender as addressee. Extend the carrier-free recorded-reply path. Poll an authorized **thread**, with host/fleet/actor/parent/generation-bound pagination, ordered by a stable host-local ingest position. The client can resume from its last observed cursor; pulling is non-destructive. If a cursor falls behind retained history, return an explicit gap. Receiving the first acknowledgement may precede a later reviewed result. An explicit consumption ACK, if later needed, is idempotent transport evidence only.
6. A send authorizes communication. The first demonstration can ask the manager a question and receive an answer. Starting work from an external objective needs a separately ratified manager policy and enforceable limits on protected operations. Core's permission check executes nothing. Each effect adapter must check the actual operation and scope, and tools outside that adapter require independent confinement. The current starter's human-only rule would otherwise conflict with the product promise. When work is admitted, preserve original requester separately from admitting manager, worker, reviewer and approver. Link the real work/assignment IDs only after creation. [Starter mission][starter] · [Host permission boundary][permissions]

### Privacy, reliability and the second assistant

- **Receipt identity.** Use the Bottle request UUID as the core request UUID for the direct slice. The core message ID, parent message ID, ingest event IDs, work item ID and assignment ID retain their different meanings. Carry correlation and causation at the Plane envelope owner. Do not mint a task ID or use a provider conversation ID for authorization. Compute the semantic fingerprint on the host from the validated versioned operation and content, including scope, target, expiry and parent. Freeze the original grant binding separately in the compared intent. The current core digest already handles canonical semantic inputs; adapters need shared test vectors if they also calculate it. [Request codec][receipts] · [Plane envelope][contracts]
- **Recover the original effect.** Reserve under the existing fleet/UUID lock. With matching identity/semantics and current authorization, return the retained observation. A collision returns a conflict without exposing another caller's record. Require committed attribution before first dispatch. A lost response, crash during transport, unavailable store, pruned proof or missing receiver receipt cannot authorize another send. Inspect the exact request on the original host. A new grant for the same UID must not resurrect an old send. Keep any policy for reading old history after regrant explicit. Expiry prevents new admission; the host still retains evidence of previously admitted work subject to access and retention.
- **State represents evidence.** Distinguish invalid, denied, conflict, and unavailable before admission from an unknown effect after a possible send. Return recording, native attempt and receiver integrity as separate fields. A carrier submission is weaker than a receiver's matching byte proof. A recorded reply becomes available subject to read policy. Work linkage, completion, independent review and client acknowledgement are separate observations. Direct offline mode can report unreachable before attempting delivery, or unknown after transmission starts. Queue acceptance exists only in a future durable mode. [Native outcomes][appmsg] · [Receipt and reply reads][queries]
- **Minimize every read.** Enforce permissions in the host query before rows, totals, cursor construction or streaming, and check current authority again before releasing private bytes. Point lookups must take full IDs. A manager can see many projects; an ordinary chat carries no inherently trusted project scope. Require a host-recorded scope on external admissions and their replies, and refuse when it cannot be proven. Keep search/FTS, inventory, raw events, whole-fleet snapshots, private file paths and vaults outside the first interface. Preserve metadata/withheld/partial content. The inspected capture policy defaults to full when configuration is absent; a metadata-only record cannot yield a recoverable reply body. If full text is required, obtain an explicitly approved, captured result or show it as withheld. [Capture policy][cap] · [Query scope][queries] · [Communication payload][contracts]
- **Share a result with B.** Add a host-approved exact result reference that binds B's own live read grant, project, work item, reviewed revision or content digest, evidence of review and the disclosed fields. B can retrieve that projection through a different credential even if A has been revoked. Knowing A's UUID, thread title or work ID gives B no access to A's receipt or private thread. If the selected work has only a completion report, a missing review, a different reviewed revision or withheld content, return the facts that can be proved. A project-wide grant or general credential shared between assistants is too broad for this demonstration. [Canonical task read][taskquery] · [Review attribution][reviews]

### Direct transport and existing standards

Use a reference CLI on one authorized tailnet device and a separately scoped host handler on a protected local socket. Expose that handler through a reviewed private Serve mapping with verified peer provenance and independent application authentication. The host handler runs inside the core authority boundary, with access to its local grant store and admitted operation owner. Keep parsing bounded before dispatch. The remote Outpost client gets no local OS account, data-root access, recorder socket or native transport credential. If a sidecar becomes necessary, give it a separate OS identity and only the same authenticated calls. The adapter may call only the bounded operations above. Reject ordinary local connections claiming proxy identity headers. Keep the original target pinned through timeouts and reconnects. First run stand-alone contract fixtures, then use an expressly authorized private host and inspect real receipt evidence. This review configured no listener.

| Option | What to reuse | Cost or missing guarantee |
| --- | --- | --- |
| HTTPS with OpenAPI and JSON Schema | Describe the small typed operations, bounds, errors and version once. CLI and MCP can consume the same schema and evidence vectors. Problem Details is a standard HTTP error envelope. | Core must still enforce grant, deduplication and authorized disclosure. A response code alone cannot express partial delivery evidence. [OpenAPI 3.1][oas] · [RFC 9457][problem] |
| A2A | Agent Cards, message IDs, contextual conversations, immediate message responses and task artifacts fit optional interoperation. An A2A adapter could return an immediate message or expose a task only after the manager creates one. | Send idempotency is optional in the specification. Public agent discovery, task state and history need narrowing before exposing a private fleet. Compare a restricted A2A profile against the same two-client tests before standardizing an additional wire format. [A2A operations and idempotency][a2a] |
| MCP and Agent Skills | A local stdio adapter can invoke the same client. For remote MCP pick a negotiated protocol revision and apply that revision's resource/audience-bound authorization requirements. A single portable skill can teach exact selection, sending and inspection. | A tool call ID, model session, skill install or listed tool confers no host permission or durable request identity. Never forward an upstream token to a different audience. [MCP authorization][mcp] · [Agent Skills][skillspec] |
| CloudEvents | For later event export, the source/ID pair can identify redeliveries of the same event. Core already has typed events. | An event identifier does not supply command admission, recipient delivery or task review. No event bus in the direct slice. [CloudEvents 1.0.2][ce] |
| Tailscale Serve, tsnet, WebSocket and relay | Serve fits a host already using Tailscale. A dedicated tsnet node is an option if independent node identity/lifecycle justifies a Go component. Outbound WebSocket or long-poll may help peers that cannot accept inbound traffic. | Serve requires a qualified proxy boundary. tsnet adds node state. Durable cloud delivery adds expiry, key management, revocation, retention and outage recovery. Funnel provides public reach. The browser's bounded owner SSH carrier and the tagged workspace reader are purpose-specific precedents. [Serve][serve] · [tsnet][tsnet] · [Funnel][funnel] · [Host carrier][ssh] · [Mailbox proposal][mailbox] |

**Provider qualification as of this review.** Groundskeeper already records personal Muse 14.1 ZIP installation in its Linux VM with a byte-verified 14-file snapshot. For Grok Bot 1.3.0 it records user-scoped skills loaded across Bots on a shared cloud computer, with 17 staged source files verified after desktop restart. A subsequent cloud-reset observation remained ambiguous. Use its derived Muse packaging and its distinction between native loading, byte verification, target access and observed operation. A credential accessible to all Bots in that environment cannot authenticate one Bot individually. Before promising per-Bot actors, demonstrate native credential isolation or enroll a single clearly labeled shared integration. These are prior upstream observations, not Outpost runs. [Groundskeeper evidence][gkaccept] · [Muse exporter][gkexport]

OpenAI documents a dot's cloud computer and separately enabled local computer/skills. Meta documents Muse connected apps/skills and the Charm device. Grok documents cloud computers and shared Team Bots. None of these documents establishes that an individual Outpost credential can reach this private endpoint, survive reconnect, poll authorized replies, or be revoked on the user's account. Prove each path with its actual client, identity and network, including Charm separately from a desktop interaction. The two-client milestone can use independent synthetic principals without claiming a named integration. [OpenAI Dots][dots] · [Meta Muse][muse] · [Grok Bot][grok] · [Qualification matrix][qualification]

### Notion as the system of record

Offer a standalone Notion-backed instance. Let people and authorized assistants use their existing Notion connectors to find projects, submit work, follow replies and recover reviewed results. The workspace can hold every durable Outpost work record, including request IDs, relationships, outcomes and receipt evidence. A Notion-only workflow can involve a Notion Custom Agent or a small Notion-hosted Worker if the workspace supports it. Qualify that path before requiring a separately hosted service or database. Notion documents connectors for Claude Desktop, Claude Code and Codex CLI, plus tools for shared skills and Custom Agents. Each client's actual operations and identity still need checking. [Notion MCP clients][notionclients] · [Skills and Custom Agents][notionskills] · [Workers][notionworkers]

Select one owner for each project or route in package configuration. Pin the backend, workspace and data-source IDs, schema version, allowed operations and any enrolled destination. Keep credential references in private deployment configuration. For a Notion-owned project, the selected workspace holds the original record. For a Claudlobby-owned project, an explicitly shared Notion page may submit a proposal or show an approved result. Any fleet task, grant or receipt still originates at its host. If a Notion project commissions fleet work, link the Notion request to the separate host-issued ID and evidence. A change of owner requires explicit migration and reconciliation of outstanding requests. An outage leaves the original owner in place.

Make **draft** and **submit** distinct operations. A connector can prepare a draft with its usual page permissions. Dispatch needs an explicit submission, a verifiable submitting principal with the relevant grant, and a fixed request body and target. An individually identified connection can qualify for unattended submission. With a shared integration identity, attribute the request to that integration or obtain approval from an independently identified actor. A page edit alone cannot identify which assistant used a shared credential. Bind receiver and review evidence to the request ID and submitted content revision. Verify evidence against its issuer before accepting a status edited by a workspace member. For a Notion-only deployment, test separate write permissions for submissions, receiver receipts and review records. Place protected results where only their intended readers have access. For a linked fleet, authorize each field exported to the workspace and test what happens when a page moves or its sharing expands. [Notion authorization and identities][notionauth]

For a private desktop destination, let its enrolled adapter make outbound reads to the selected Notion workspace. This works with a Tailscale-first host without requiring Notion to reach into the tailnet. Enrollment, locally held credentials and the native conversation stay with their owners. Notion can retain all work and receipt records. On reconnect, re-read current records and permissions, reconcile by request ID and account for rate limits. Notion documents aggregated events and recommends fetching current content. A crash after a native send but before the Notion receipt is a distinct failure: reconcile against the destination or report delivery unknown. Retrying on the strength of an editable status can send the same request twice. [Notion event delivery][notionevents] · [API limits][notionlimits]

### One skill for Outpost clients

Ship one optional, versioned Outpost skill under existing [issue #4][four]. Teach the caller to select the configured owner and exact destination, submit one request, inspect its receipt after reconnecting and retrieve an authorized result. Give it examples for both a Notion-only assistant and a direct client. Keep schemas, authorization, routing and receipt interpretation in the tested package. Distribute the same instructions in client-supported formats. A shared Notion Skill is a promising distribution option for a workspace that already uses Notion MCP. Test both editions against the same fixtures and expose their contract version. A CLI, an MCP client or a human can use the contract independently of the skill. [Agent Skills][skillspec] · [Notion shared Skills][notionskills]

### Routing into an existing session

Enroll a destination with its owner, device or server, signed-in profile, native surface, workspace where applicable and exact native conversation ID. Bind allowed actions at enrollment. Opening a conversation, queuing a message, delivering it to a running turn and waking a dormant session have different effects. Preserve the request's correlation ID through the reply. Neither selecting a window nor receiving a queue acknowledgement demonstrates that the running conversation saw the message.

| Destination | Candidate for qualification | Evidence still needed |
| --- | --- | --- |
| Codex CLI | The documented `codex queue` targets an existing thread. Require its UUID and the selected server. The optional resume operation can warn and still exit successfully. | Observe the original thread receive the request and emit a correlated reply. Exercise a sleeping thread and failed wake separately. [Codex CLI][codexqueue] |
| Codex Desktop | Prove the open desktop conversation and the enrolled server refer to the same thread. The app-server protocol provides thread and turn operations. This Codex Desktop environment also advertises a permissioned send-to-thread tool to its own caller. | Confirm the message in the intended visible thread and an independent receiver readback. The in-app tool's presence does not establish an externally callable package API. Active-turn steering needs a separately granted action and the expected turn ID. [Codex app server][codexserver] |
| Claude Code CLI | Anthropic documents a per-session local inbox with inbound policy and an optional channels interface for events in a running session. Prefer a qualified inbox on an enrolled host. | Prove exact-session acceptance, expiry or refusal, and correlated reply. Honor account and organization settings. Starting a copy of an existing conversation cannot satisfy this route. [Claude Code messaging][claudeinbox] · [Channels][claudechannels] |
| Claude Desktop | Qualify the Code surface first. Groundskeeper verified opening the correct existing Code conversation on Desktop 18.57950.1, including ambiguous titles and wrong accounts. Anthropic also documents Desktop limits on approval for incoming Code messages. | Prove delivery in the specific open Code conversation with its inbound policy. Keep Chat and Cowork as distinct targets pending their own supported route and receipt. [Groundskeeper native acceptance][gknativepr] · [Claude Desktop][claudedesktop] · [Inbound policy][claudeinbox] |

The smallest end-to-end proof is one Notion request addressed to an already open Codex thread, using a local adapter and exact UUID. Observe the marked message and its reply in that original desktop thread, record the reply evidence in Notion, then read it from a second authorized client. Repeat with the same title in another project, a closed app, revoked access and a lost receipt. Where exact delivery is unavailable, offer a clearly labeled assisted open or leave the request pending. Never select the last active window, silently fork, or start another conversation to complete an existing-session send.

### Migration and release compatibility

New core first, external declaration second, local approval third, client enablement last. Existing native configurations must still parse and compose identically with no extra unit, required dependency or network service. Never interpret a silently ignored declaration on an older core as support. Discovery must report the host's contract version before a send. Mixed versions fail closed. Handle sealed and Git-managed inputs and current selection changes. A fleet or package change must either preserve an explicitly compatible binding or invalidate it.

Introduce a forward migration for snapshot constraints and indexes if using a new facet. Preserve all historical UIDs, validated tombstones, old receipts without external provenance and both sealed/Git receipt shapes. Include upgrade from the previous schema, interruption during managed update, old-reader refusal on a newer unsupported schema and recovery through the core project's release process. Do not rewrite historical communications to fill in unobserved provenance. On rollback disable ingress and grants first and preserve the original receipt and recorded evidence. A reader unable to interpret it returns unavailable. Distinguish an ordinary restart from a replacement-host restore. Core's backup restores the operational database and selected configuration evidence. Its scope excludes the private request and authority state needed to resume an external admission. Restored Plane history must never re-enable an old binding or justify retrying an uncertain dispatch. Qualify backup/restore on a disposable host before a live migration. [Backup scope][backup] · [Permission recovery][permissions] [Registry DDL][regddl] · [Migrations][migrations] · [Receipt compatibility tests][receipttests]

## Decision forks

All forks are **open**. F1, F2, F9 and F10 contain product decisions for Kindle. The remaining recommendations are inputs to Forge after specification approval. Each ratifier is the product owner with the named repository maintainer for changes to that repository.

| Fork | Alternatives and recommendation | Decision needed from |
| --- | --- | --- |
| F1. What may an external request start? | A. Conversation only, with explicit human approval before creating work. B. A separate local delegation grant lets the manager admit a bounded objective. Recommend A for the first private proof and B as a subsequent opt-in. Define whether an owner-approved external request satisfies that team's intake policy and which effects still require the human. | Product + core |
| F2. What may a second assistant recover? | A. An explicitly shared reviewed result. B. A whole authorized project/thread. Recommend A. Select who can publish the result, the evidence needed to call it reviewed, and how long the shared reference survives revocation or pruning. | Product + core |
| F3. Where is Outpost packaged? | A. Separate client/contract repo, bounded endpoint and command owners in core. B. Optional client inside the core package. C. Separate daemon for every direct send. Recommend A. B simplifies a single release but couples provider tooling to core. C adds another privileged hop before offline transport needs it. Resolve ownership of #2340 and its later transport state explicitly. | Outpost + core |
| F4. What is the identity lifecycle? | A. Fleet-qualified stable key, typed registry snapshot mapped to actor UID, separate generation-bound local grant. B. Installation-wide principal with multiple fleet memberships. Recommend A for one fleet. Decide key retirement, explicit reactivation versus replacement, and whether a credential rotation may inspect earlier receipts. Defer cross-host linkage. | Core |
| F5. How is the actor authenticated and fenced? | A. Protected Serve ingress plus a host-issued per-actor credential bound to an approved peer. B. Per-actor proof-of-possession/mTLS. C. Federated OAuth client with an audience-bound token and local grant. Recommend A for private fixtures; select B or C where a qualified client needs stronger device proof or supports standard delegated authorization. If it cannot store any suitable credential, that client remains unqualified. Select project-binding semantics, grant invalidation and dispatch/revoke ordering. | Core + Outpost |
| F6. What does a Bottle guarantee? | A. Private direct send, exact inspection, non-destructive reply retrieval, no offline acceptance. B. Durable mailbox with ACK/lease, expiry, redelivery and dead-letter policy from day one. Recommend A and a strict record-before-dispatch core path. Decide retention, capture behavior and uncertain-effect recovery before B. | Product + core + Outpost |
| F7. What wire surface and language ship first? | A. Versioned small HTTPS operation schema, Python client/CLI using the standard library where practical, optional MCP adapter later. B. A2A-first profile plus the same host invariants. C. Go binary with tsnet, or TypeScript/Node SDK for connector-first clients. Recommend A for low dependency cost and alignment with the Python host. Compare A2A interoperability using the same fixtures; independent packaging must never import core private modules across releases. | Outpost + core |
| F8. What release policy applies? | Core, clauDNA and Claudron identify Apache-2.0. Groundskeeper identifies MIT. Outpost has no license at the pin. Recommend an owner-selected Apache-2.0 release with appropriate notices, independent package versions, pinned protocol compatibility and install tests. Alternatives are MIT or retaining private unreleased status pending policy. This document selects no license. | Outpost owner |
| F9. Which Notion submissions may start work? | Offer a standalone Notion system of record. A. Drafts require an identified approver to submit. B. A separately enrolled and attributable integration may also submit within its grant. Recommend both, with A for shared credentials that cannot distinguish callers demanding separate grants. Decide whether a shared integration principal may ever start work on its own. | Product + destination owner |
| F10. What may routing do to an existing session? | A. Open the selected conversation for a person. B. Queue to the enrolled session and observe delivery. C. Wake a dormant session or steer an active turn. Recommend B for the first exact-session proof, A as a distinct assisted action, and separate explicit grants and qualification for each C action. Choose the first surface and whether unattended wake belongs in the initial release. | Product + destination owner |

## Implementation Plan

### Dependencies

Owner review of #1 precedes Kindle ratification, Forge publication, Ironclad review and any source change. Sibling owners must accept their own issues/PRs. The following patch order estimates the seams and regressions for that review.

### Blocks

The private round trip depends on the external caller, reply and scope contracts. Returning a reviewed result to B also depends on result publication and B's independent read grant. Website pinning, real provider bridges and a cloud mailbox can progress only against qualified underlying contracts.

### Steps

| Order and existing tracker | Smallest proposed patch | Merge or activation evidence |
| --- | --- | --- |
| 1 · Core, tracked by [Outpost #2][two] | First actionable patch after approval: strict optional declaration, confirmed external actor facet, fleet-parent resolution, tombstone and current-selection handling. Separate native roster and empty default. No network code. | Parse authored and sealed inputs, register one UID after compose/update, preserve it on label change, remove it from current reads on confirmed retirement. Diff actual native units, bot config and registry rows with the feature absent. |
| 2 · Core, same #2 | Local enrollment/revocation plus purpose-specific external operation context. Use pure authorization and selection fixtures before connecting any writer. | Deny an undeclared actor, stale generation, transferred credential, mismatched project/manager/host and an external attempt to use any human or native operation. Confirm reapproval/rotation policy and independent principals. |
| 3 · Core, tracked by [Outpost #3][three] | Add external manager send with record-before-dispatch, immutable scope/provenance, original request inspection, carrier-free reply and exact-parent reads. Update codecs with old-format fixtures. | Crash and concurrent-request trials preserve canonical IDs and one attempted dispatch. One acknowledgement followed by a later answer remains recoverable. Config or grant change during selection/response fences access. |
| 4 · Core + Outpost, same #3 | Core exposes only the reviewed operations on opt-in private ingress. Outpost adds a minimal direct client. First exercise in-process fixtures, then a real private host with manager and actor A. | Record exact revisions, topology, sender/recipient and redacted canonical IDs; observe receipt strength and native reply. Stop at an unknown effect and inspect it. An unreachable host cannot silently queue. |
| 5 · Outpost with a separately approved core sharing patch, tracked by [Outpost #4][four] | One schema, CLI/REST/MCP fixtures and one authored skill. Prove parity with two credentials. The core patch publishes the exact reviewed result to B; expose only the approved projection. | A requests work under the ratified policy, manager admits it, reviewer signs off on the exact revision, B retrieves the authorized result after reconnect, A is revoked, B's unrelated reads remain denied. |
| Optional Outpost path, after F9/F10 and contract review in [#4][four] | First exercise a Notion-owned request and reviewed result with two clients. Then enroll a disposable Codex thread, qualify queue and receiver readback, and repeat against Claude Code. The standalone proof can proceed independently of the fleet admission patch. | Original thread and Notion request each show a matching correlation ID. A reconnect, concurrent poll and lost acknowledgement preserve a single observed effect or an explicit unknown. Record evidence separately for each native surface. |
| Later · Existing roadmap | Qualify provider surfaces, evaluate #2340 and optional offline delivery. Core adds participant-aware org/Rooms rendering, then website publisher tests and updates its pin. Consider clauDNA distribution after client conformance. | Separate real-provider receipts, private-network evidence, expiry/retention tests and UI parity. Cross-host federation, public relay and extended actions each need their own approval. |

## Test Plan

| Boundary | Required future controls |
| --- | --- |
| Identity and release | Empty/old fleet, malformed/duplicate actor, same key in two fleets, active/sealed/Git views, rename, remove/re-add, stale/partial scan, rollback, host reinstall. Test foreign or provisional identity and manager-as-external rejection. Compare supervision, registry and UI counts. |
| Authority and data | Two actors on one node, two Bots sharing a provider computer, stolen credential from another peer, revoked or rotated generation, wrong host/fleet/project/manager, mismatched read versus send scope, modified clock/expired request, account or connector token on external endpoint, unsigned claimed sender, withheld body and forged/stale cursor. Inspect response bodies, totals, logs and caches for private data. |
| Atomicity and retries | Concurrent identical and conflicting UUIDs; change semantics, scope, parent or target; recorder loss before initial send; crash after reservation and after native send; delayed or altered receiver evidence, lost response, host restart, generation change mid-call and revoked retrieval. Count actual native sends and canonical rows. |
| Manager boundary | Validate the first message as untrusted text. Exercise refusal of an unauthorized protected effect independently of the model's wording. Validate question-only, authorized objective, rejected objective, work admitted but unreviewed, different reviewed revision, multiple replies on one parent and cross-client result-only read. |
| Networking and UI | Same-host fixtures, then two approved tailnet devices with independent app credentials. Test direct backend access, wrong peer, DNS/host mismatch, outage, payload limit, rate limit and reconnect. Test publisher/core version skew, native counts, no external service controls, workspace/access loss and standalone without website or Outpost. |
| Notion and native sessions | Run a standalone Notion project with two separately authorized clients, plus a linked fleet request. Exercise shared credentials, moved or reshared pages, edits after submission, forged receipt, duplicate polls, competing consumers, lost create response, rate limits and crash after send. Verify a duplicate title, wrong host/profile, unavailable inbox, held or expired message and failed wake never produce a delivered receipt. Count receiver observations in the original conversation and recover one authorized reply in Notion. |

### Checks actually exercised

Against the SHA-pinned source exports on macOS, prepared the core wheel resources in an isolated checkout using the repository's test helper. An initial pytest invocation stopped before collection because assets were absent. After preparation, the initial two batches completed at core `001d6d65`. At the final core pin `8e404782`, the same eight files passed together, **293 passed in 136.78 seconds**. The parser/model probe was also repeated at the final pin.

- **190 passed** across `test_operation_context.py`, `test_message_context.py`, `test_request_receipts.py`, `test_plane_owner_messages.py` and `test_message_queries.py`. Includes negative owner authorization, grant replacement during routing, interrupted receipt recovery and receiver proof. [Owner tests][ownertests] · [Receipt tests][receipttests] · [Query tests][querytests]
- **103 passed** across `test_plane_registry.py`, `test_plane_capture_default.py` and `test_message_operations.py`. Includes incomplete scans, scoped tombstones, degraded recording, conflicting UUID and replay of uncertain native submissions. [Registry tests][regtests] · [Operation tests][optests]
- A synthetic `load_fleet_snapshot` comparison with one valid native lead produced equal decoded fleet/defaults with and without the RFC key. A Pydantic external-actor snapshot was refused with `literal_error`. The observed carrier tuple was `tmux`, `telegram-tgpost`, `telegram-bridge`. This probe concerned decoding and contract validation; it did not exercise a full fleet publication.
- **96 passed** running the website publisher's `node --test tests/connected-document.test.mjs tests/pinned-fetch.test.mjs` inside `plane/` at website `4a328a32`, repeating the initial passing run at `655e845f`. These exercised fixture ticket/origin/pin behavior. The website account/database suite, hosted browser, Tailscale and native fleet acceptance were outside the run. [Document tests][sitetests] · [Pin tests][pintests]

The evidence establishes existing positive and negative behavior. There was no external-agent implementation to test. No live host, cloud relay, account UI, production deployment or real provider message was used.

For the Notion and native-session extension, inspected vendor documentation, Groundskeeper's upstream acceptance record and locally installed help for Codex CLI `0.177.0-alpha.2.1` and Claude Code `2.1.341`. No Notion workspace or native conversation was exercised in this extension. The standalone backend, exact-session round trip and cross-client readback remain proposed acceptance tests.

## Verification Checklist

- [x] Pin each source and distinguish current core from the publisher's consumed revision.
- [x] Identify current command, schema, registry, grant, route, receipt and UI owners.
- [x] Map existing issues and decisions to the proposed patch order.
- [x] Exercise selected existing contracts and record test scope.
- [ ] Owner reviews the boundary, resolves the product questions and ratifies a Kindle specification.
- [ ] Core maintainer reviews admission, package/compatibility and hardening gates before any implementation.

## What NOT To Do

Keep native supervision, task permissions and Plane ingest behind their current owners. External ingress must have no general command runner, SQL writer, credential passthrough, generic URL fetcher or access to owner routes. A provider-supplied status, a transport ACK or prose in a prompt can never create a canonical grant, work item or review.

## Context

Use this assessment and the seed documents as Kindle inputs. Carry the open forks forward by identifier. Retain the ratified decision document through clauDNA Publish. Forge should update the four existing trackers where applicable and add an epic only when it supplies the missing parent. Ironclad follows on the published plan with independent reviewers and explicit owner fork locks. Ratification remains with the owner.

[coreroot]: https://github.com/Claudfather/Claudlobby/tree/8e404782e7abb08146a7973baaa2bc112c7dd567
[notionclients]: https://developers.notion.com/guides/mcp/get-started-with-mcp
[notionskills]: https://developers.notion.com/guides/mcp/tools-skills-agents
[notionworkers]: https://developers.notion.com/workers/get-started/overview
[notionauth]: https://developers.notion.com/guides/connections-and-tokens/overview
[notionevents]: https://developers.notion.com/reference/webhooks-events-delivery
[notionlimits]: https://developers.notion.com/reference/request-limits
[codexqueue]: https://learn.chatgpt.com/docs/developer-commands#codex-queue
[codexserver]: https://learn.chatgpt.com/docs/app-server
[claudeinbox]: https://code.claude.com/docs/en/cross-session-messaging
[claudechannels]: https://code.claude.com/docs/en/channels
[claudedesktop]: https://code.claude.com/docs/en/desktop
[gknativepr]: https://github.com/chrisrogers37/groundskeeper/pull/23
[coreagents]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/AGENTS.md
[coremission]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/PROJECT_MISSION.md
[validator]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/validator.py#L1345
[f18]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/documentation/decisions/2026-10-05-f18-agent-cli-runtimes.md
[config]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/config.py#L2739
[route]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/message_context.py#L104
[receipts]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/request_receipts.py
[appmsg]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/application_messages.py#L62
[starter]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/examples/teams/local-project/fleet.yaml#L6
[queries]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/message_queries.py
[configval]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/commands/config_validation.py
[activation]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/activation_identity.py#L34
[identity]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/identity.py
[contracts]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/contracts.py
[regemit]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/registry_emit.py#L535
[ingest]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/ingest.py
[regddl]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/migrations/0006_registry_lane.sql
[ingress]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/owner_ingress.py
[owneraccess]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/owner_access.py
[connector]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/owner_connector.py
[workspace]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/documentation/architecture/owner-workspace.md
[context]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/operation_context.py
[ownermsg]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/owner_messages.py#L107
[payload]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/message_payload.py#L119
[msgops]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/message_operations.py#L408
[reqread]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/request_queries.py#L213
[msgwrite]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/commands/message_write.py#L74
[conread]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/documentation/architecture/owner-connected-read.md
[taskcmd]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/commands/task_write.py
[tasks]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/task_operations.py#L498
[reviews]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/review_queries.py
[org]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/orgchart.py
[permissions]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/documentation/architecture/task-permissions.md
[cap]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/capture_policy.py
[taskquery]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/task_queries.py
[ssh]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/documentation/architecture/owner-ssh-carrier.md
[migrations]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/migrations.py
[receipttests]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/tests/test_request_receipts.py
[ownertests]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/tests/test_plane_owner_messages.py
[querytests]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/tests/test_message_queries.py
[regtests]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/tests/test_plane_registry.py
[optests]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/tests/test_message_operations.py
[siteroot]: https://github.com/Claudfather/claudfather.ai/tree/4a328a3260f64c8aa8cbc866c33fed70b4fd778f
[siteagents]: https://github.com/Claudfather/claudfather.ai/blob/4a328a3260f64c8aa8cbc866c33fed70b4fd778f/AGENTS.md
[hostcontract]: https://github.com/Claudfather/claudfather.ai/blob/4a328a3260f64c8aa8cbc866c33fed70b4fd778f/documentation/architecture/host-contract.md
[entry]: https://github.com/Claudfather/claudfather.ai/blob/4a328a3260f64c8aa8cbc866c33fed70b4fd778f/lib/workspace-entry-ticket.ts
[publisher]: https://github.com/Claudfather/claudfather.ai/blob/4a328a3260f64c8aa8cbc866c33fed70b4fd778f/plane/lib/connected-document.mjs
[uilock]: https://github.com/Claudfather/claudfather.ai/blob/4a328a3260f64c8aa8cbc866c33fed70b4fd778f/plane/connected-ui.lock.json
[setuplock]: https://github.com/Claudfather/claudfather.ai/blob/4a328a3260f64c8aa8cbc866c33fed70b4fd778f/setup-release.lock.json
[sitetests]: https://github.com/Claudfather/claudfather.ai/blob/4a328a3260f64c8aa8cbc866c33fed70b4fd778f/plane/tests/connected-document.test.mjs
[pintests]: https://github.com/Claudfather/claudfather.ai/blob/4a328a3260f64c8aa8cbc866c33fed70b4fd778f/plane/tests/pinned-fetch.test.mjs
[dnaroot]: https://github.com/Claudfather/clauDNA/tree/5f2e1847d66688268f8dfd074fa6e684b1240748
[dnamission]: https://github.com/Claudfather/clauDNA/blob/5f2e1847d66688268f8dfd074fa6e684b1240748/PROJECT_MISSION.md
[dnamanifest]: https://github.com/Claudfather/clauDNA/blob/5f2e1847d66688268f8dfd074fa6e684b1240748/.codex-plugin/plugin.json
[vaultroot]: https://github.com/Claudfather/Claudron/tree/a82238abf3ac61b51560ff915442c3a11d49dafa
[boundary]: https://github.com/Claudfather/Claudron/blob/a82238abf3ac61b51560ff915442c3a11d49dafa/documentation/decisions/005-claudfather-boundary-separation.md
[capture]: https://github.com/Claudfather/Claudron/blob/a82238abf3ac61b51560ff915442c3a11d49dafa/claudron/engine.py
[arenaroot]: https://github.com/Claudfather/Claudosseum/tree/f62a8a01697341818f434ad262a816120fefe0f3
[arenamission]: https://github.com/Claudfather/Claudosseum/blob/f62a8a01697341818f434ad262a816120fefe0f3/PROJECT_MISSION.md
[promotion]: https://github.com/Claudfather/Claudosseum/blob/f62a8a01697341818f434ad262a816120fefe0f3/documentation/planning/promotion-contract.md
[gkroot]: https://github.com/chrisrogers37/groundskeeper/tree/db1b15cf6103929e243f73d6e344eba81000a0d9
[gkmission]: https://github.com/chrisrogers37/groundskeeper/blob/db1b15cf6103929e243f73d6e344eba81000a0d9/PROJECT_MISSION.md
[gkconnections]: https://github.com/chrisrogers37/groundskeeper/blob/db1b15cf6103929e243f73d6e344eba81000a0d9/skills/groundskeeper-connections/SKILL.md
[outroot]: https://github.com/Claudfather/outpost/tree/13e6331df1815a3911ce0859cca490876a4e1b8f
[outmission]: https://github.com/Claudfather/outpost/blob/13e6331df1815a3911ce0859cca490876a4e1b8f/PROJECT_MISSION.md
[roadmap]: https://github.com/Claudfather/outpost/blob/13e6331df1815a3911ce0859cca490876a4e1b8f/ROADMAP.md
[qualification]: https://github.com/Claudfather/outpost/blob/13e6331df1815a3911ce0859cca490876a4e1b8f/docs/design/provider-validation.md
[mailbox]: https://github.com/Claudfather/Claudlobby/issues/2340
[filed]: https://github.com/Claudfather/Claudlobby/issues/1739#issuecomment-5784685711
[obsissue]: https://github.com/Claudfather/Claudlobby/issues/2145
[execissue]: https://github.com/Claudfather/Claudlobby/issues/2149
[coldissue]: https://github.com/Claudfather/Claudlobby/issues/2002
[restartissue]: https://github.com/Claudfather/Claudlobby/issues/986
[errorissue]: https://github.com/Claudfather/Claudlobby/issues/2436
[attemptissue]: https://github.com/Claudfather/Claudlobby/issues/2397
[tgissue]: https://github.com/Claudfather/Claudlobby/issues/3297
[timerissue]: https://github.com/Claudfather/Claudlobby/issues/2064
[settingsissue]: https://github.com/Claudfather/Claudlobby/issues/3188
[one]: https://github.com/Claudfather/outpost/issues/1
[two]: https://github.com/Claudfather/outpost/issues/2
[three]: https://github.com/Claudfather/outpost/issues/3
[four]: https://github.com/Claudfather/outpost/issues/4
[sitevision]: https://github.com/Claudfather/claudfather.ai/issues/342
[humanreply]: https://github.com/Claudfather/Claudlobby/pull/2095
[listpr]: https://github.com/Claudfather/Claudlobby/pull/3061
[reviewreturn]: https://github.com/Claudfather/Claudlobby/pull/3192
[filefollow]: https://github.com/Claudfather/Claudlobby/pull/3249
[pinpr]: https://github.com/Claudfather/claudfather.ai/pull/345
[codexguide]: https://github.com/Claudfather/clauDNA/blob/7ceddc3b8294927d4a254073d35f05ab440a98c0/skills/_shared/codex-tools.md
[oas]: https://spec.openapis.org/oas/v3.1.1.html
[problem]: https://www.rfc-editor.org/rfc/rfc9457
[a2a]: https://a2a-protocol.org/latest/specification/#331-idempotency
[mcp]: https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization
[skillspec]: https://agentskills.io/specification
[ce]: https://github.com/cloudevents/spec/blob/v1.0.2/cloudevents/spec.md
[serve]: https://tailscale.com/docs/features/tailscale-serve
[tsnet]: https://tailscale.com/docs/features/tsnet
[funnel]: https://tailscale.com/docs/features/tailscale-funnel
[dots]: https://help.openai.com/en/articles/20001530-getting-started-with-your-dot
[muse]: https://www.meta.com/help/muse-charm/1655936652731527/
[grok]: https://docs.grok.com/grok-bot/team-bots
[renderer]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/plane/ui/app.js#L2943
[coredelta]: https://github.com/Claudfather/Claudlobby/compare/001d6d65f8f12665bb62e7a352db00f4e04fb480...8e404782e7abb08146a7973baaa2bc112c7dd567
[sitedelta]: https://github.com/Claudfather/claudfather.ai/compare/655e845ff4feb5d2f343f4947e00d31402dcd2e8...4a328a3260f64c8aa8cbc866c33fed70b4fd778f
[dnadelta]: https://github.com/Claudfather/clauDNA/compare/c8b0e4cbb081b9b9a419fd85d902756b90f952f6...5f2e1847d66688268f8dfd074fa6e684b1240748
[gkaccept]: https://github.com/chrisrogers37/groundskeeper/blob/db1b15cf6103929e243f73d6e344eba81000a0d9/docs/support.md#current-personal-muse-zip-use
[gkexport]: https://github.com/chrisrogers37/groundskeeper/blob/db1b15cf6103929e243f73d6e344eba81000a0d9/scripts/export_muse.py
[backup]: https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/documentation/backup-and-restore.md
