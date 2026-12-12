# Provider and transport qualification

Outpost should work with a capability-compatible external assistant, not just a list of named providers. Dots, Muse, GrokBot and Claude Duet are target use cases, not verified integrations. Consumer applications, coding agents, connectors, local execution environments and physical hardware may have different access rules.

## Qualification matrix

| Candidate | Integration to investigate | Qualification |
| --- | --- | --- |
| Local Claude Code / Codex | Portable skill + local CLI or MCP over private network | First controlled reference client; not yet tested |
| Dots | Supported skill/plugin or local/cloud execution and network access | Unverified |
| Muse / Charm | Supported custom API connector or assistant skill; check whether the device uses the same tool surface | Unverified |
| GrokBot | Supported private skills / remote MCP / HTTPS interface | Unverified |
| Claude Duet | Connected apps and provider routines. Qualify exact-instance addressing independently of shared-memory channels. | Unverified |
| Other agent | REST/CLI/MCP through authorized network path | Capability-based, unverified |

For each target inspect current official documentation and the actual account UI. Record source link, date, plan/region limitations, execution environment, allowed network routes, credential mechanism, tool invocation format, tool output limits, polling support, background/notification behavior, required user confirmations and revocation. Avoid assuming a vendor feature in a coding product is available in its consumer personal assistant. Do not use unofficial session cookies, unsupported private APIs or broad tunnel access as a substitute.

## Conformance tests

- Discover an allowed fleet and inspect status; reject an unrelated fleet.
- Submit a manager-directed message using an approved credential and stable request ID.
- Reconnect after response loss and inspect the original receipt without a duplicate send.
- Retrieve a native reply and acknowledge it, then retry acknowledgement safely.
- Retrieve an explicitly authorized canonical result from a different external actor.
- Revoke the credential locally; verify subsequent reads and writes fail closed.
- Verify provider-specific output cannot forge sender identity or broaden authority.
- Test actual physical Charm interaction separately from desktop/web Muse if relevant and supported.

The product gate is an unattended closed-loop handoff across the owner's GrokBot, Muse, dots and Claude Duet in one workspace. Exercise two independent instances of each provider before claiming that provider supports multi-instance routing. Record the account and surface, agreed pickup window, target instance and receiver-attributable response. Provider schedules are leads for testing. A reminder alone, an outbound request accepted by a connector, or a helper polling on behalf of an idle assistant cannot prove the assistant picked it up. Two reference clients can verify the protocol while a named participant remains unqualified. [Grok routines](https://docs.grok.com/grok-bot/skills-routines-and-automations) · [Muse scheduled tasks](https://www.meta.com/mr-in/help/superintelligence/1484325780075655/) · [Dot background tasks](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) · [Duet routines and channels](https://support.claude.com/en/articles/17631495-get-started-with-claude-duet)

## What the package gives each assistant

The installed Outpost skill should answer “How do I keep up with my inbox?” with one check procedure and the setup instruction for the current assistant. Use that procedure when the assistant starts or resumes work, after an explicit handoff, and whenever its native routine fires. An assistant that develops the habit of checking between tasks can shorten the time to pickup. Its owner can still inspect the saved background trigger and know when to expect the next check. [Distribution plan](https://github.com/Claudfather/outpost/issues/4)

During enrollment, the assistant uses the bundled procedure below to create or reuse its own monitor. The owner supplies the Outpost binding and pickup window. The installer handles the provider’s scheduling vocabulary, guides any required consent, and reads back the saved schedule or active subscription. Show a concrete setup limitation when the provider cannot wake the assistant.

> Set up an inbox check for **[enrolled instance]** in **[Outpost / project]**, using **[native trigger and cadence]**. At each check, fetch the pending messages addressed to this instance under its current grant. For each new message, use the installed Outpost procedure to acknowledge its exact revision and send a linked reply when appropriate. If there is no work, finish quietly. Reconcile an uncertain outcome by the original ID before doing more work. Show me where I can inspect the schedule, pause it or remove it.

Bind settings to the instance at enrollment. Keep secrets out of the instruction. An update reuses the owner's existing job and cadence. If the platform only supports checks in an active session, say so during setup. For the installation test, start with a clean assistant and the ordinary install instruction. Supply no second scheduling prompt. Post a fresh challenge after setup, wait for its reply, then post a second fresh challenge in a later pickup window. Match both replies against native run history while the user stays away. Repeat enrollment and verify one active monitor for that binding. Store the observed timing and evidence for the actual platform edition. A timer waking the Bot and an authenticated receipt establish different facts.

For installation trials, follow one published release through install, cold start, compatible update and a fresh session. Have the assistant locate the operating guide in its installed copy and demonstrate a scoped inbox check using that guide. Verify the edition it actually read and whether update discovery and application needed human action. Groundskeeper's release manifest ties a commit and version to archive hashes, and its installation matrix records the evidence obtained on each surface. Those provide a reusable starting point for Outpost's installers and tests. [Release format](https://github.com/chrisrogers37/groundskeeper/blob/db1b15cf6103929e243f73d6e344eba81000a0d9/docs/release.md) · [Surface-specific installation evidence](https://github.com/chrisrogers37/groundskeeper/blob/db1b15cf6103929e243f73d6e344eba81000a0d9/docs/install.md)

For the [task input and review exercise](notion-workspace-contract.md#asking-for-input), have one instance claim a task and ask a second instance for advice. Use the installed inbox procedure to receive the request. Check that the response links to the contributor’s own task update and that the claimant keeps the task through the exchange. Where the work has a linked PR and the reviewer has authorized GitHub access, compare the cited review with the GitHub author, state and commit. Advance the head in a disposable qualification fixture and verify the prior review remains associated with its original revision. Exercise task-only feedback when the participant can inspect code but lacks permission to submit a review. A task contributor needs no GitHub account for ordinary input.

## First-pair trial record

Keep the raw receiver evidence and installation identifiers in the owner's private trial location. Retain only sanitized references and outcomes in the repository. Use one line of evidence per instance and per failure scenario. Record the date, exact surface and tested window so a later reader can reproduce a supported route.

| Instance slot | Enrollment and identity witness | Trigger, due window, observed latency | Fresh challenge, message and receiver reply references | Result, earliest blocker, cleanup |
| --- | --- | --- | --- | --- |
| GrokBot A | | | | |
| GrokBot B | | | | |
| Muse A | | | | |
| Muse B | | | | |
| dot A | | | | |
| dot B | | | | |
| Claude Duet A | | | | |
| Claude Duet B | | | | |

For each attempt record the following alongside the table.

- **Setup.** Identify the independently enrolled pair, disposable root, scope, owner authorization, usage ceiling, expiry, trigger and why this pair was selected. Verify the owner's hardware can be offline for the standalone path.
- **Pickup.** Post new challenges after setup. Interleave both directions with UI clients closed. Record a witness from each intended receiver, its linked reply and whether its sibling could see or claim the restricted receipt. Revoke only the trial grant for A and verify continued communication by B.
- **Admission.** Record two conflicting intents on one request ID, the winning revision, the losing result, the effect count and the recovered outcome after dropping the success response. Check two valid request IDs competing for the same durable checkpoint across a restart.
- **Freshness.** Run revocation before reservation and reservation before revocation. Restore a pre-revocation snapshot and separately restore to before a possible effect. Compare with an independently current issuer, inspect the original receipt and record any unknown outcome.
- **Closeout.** Record observed latency, receipt strength, removed trial access and the outcome for this exact route: pass, separately authorized alternative, or stop at the earliest blocker. Keep all eight slots open until their real evidence is available.

### GrokBot first pair · December 11, 2026

**Checkpoint: stop for direct admission through this shared account connector.** The owner authorized a 30-minute trial with two new disposable Grok Bots, synthetic messages and a private test page in a personal Notion workspace. GrokBot was the first accessible pair with a documented shared connected-account model. The two named Bot conversations were separately addressable in the native client.

| Slot | Witness | Observed result |
| --- | --- | --- |
| GrokBot A | Native conversation A, approximately 7:49 p.m. Eastern | On a manual prompt, reported using Notion self lookup and fetch, returned the exact disposable page title and identified the authenticated actor as the owner's person account. |
| GrokBot B | Native conversation B, approximately 7:49 p.m. Eastern | Independently returned the same page title and the same kind of person identity after reporting the same native operations. |
| Muse A and B | No Muse trial during this first-pair checkpoint | The cross-provider trial below covers one personal Muse. Two independent instances still need qualification. |
| dot A and B | No native trial | Two authorized trial instances still needed. |
| Claude Duet A and B | No native trial | Two authorized trial instances still needed. |

The visible Grok connection settings showed one connected Notion account. The replies are native conversation witnesses to a prompted read. The operator had no independent server trace for either fetch. Grok documents that every Bot under one Grok account can use every connected account. Adding a second labeled Notion login to the same Grok account therefore cannot establish a private credential for A or B. [Grok connected-account scope](https://docs.grok.com/grok-bot/computer-and-apps)

The blocker is independent identity at the board. The shared person identity cannot establish sender or pickup from a Notion change alone, or revoke A's shared login while keeping B's. At the initial manual checkpoint no additional grants or routines had been installed. Both disposable conversations and the test page retain the evidence. That checkpoint left unattended pickup and the admission tests open. F11/F13 and named-roster acceptance remain open. Any alternative needs a supported, independently verifiable per-instance witness and its own authorized trial.

### Scheduled pickup on the same GrokBot pair

**Both Bots picked up independently addressed synthetic Bottles while Grok Desktop was closed.** On December 11, 2026, each Bot saved a single-run native routine for its own address on the same disposable Notion page. A was due at 8:04 p.m. Eastern and B at 8:05. The operator posted two distinct Bottle IDs and fresh challenge words at 8:00:41, after both setups. Neither setup prompt contained the answers. The operator verified that the desktop process had exited before either trigger.

| Bot | Native reply time (Eastern) | Delay after scheduled time | Match and final job state |
| --- | --- | --- | --- |
| Outpost A | 8:04:40 p.m. | 40 seconds | Exact A ID and challenge on the board and in A's native conversation. Grok showed the routine deleted. |
| Outpost B | 8:05:35 p.m. | 35 seconds | Exact B ID and challenge on the board and in B's native conversation. Its routine showed **Paused** and no next run. |

The operator read both replies directly from Notion at 8:06:01 while Grok Desktop was still closed, then reopened Grok to match each native conversation. The measured delays are for this trial only. The operator's machine remained online for observation. Both messages were visible in the shared fixture, and the trials used the same Notion person account. The result establishes scheduled functional pickup and reply for these two Bots. This pair left protected sender identity, sibling denial, independent revocation and recovery after a missed run open. The next trial exercised the cross-provider round trip.

Grok also documents that its primary Bot can check connected apps on its own and suggest routines. Outpost can teach a Bot to check when active and separately install an owner-approved schedule with a measurable pickup window. The owner can use either opportunity to run the same inbox procedure. [Grok initiative](https://docs.grok.com/grok-bot/initiative) · [Grok routine setup](https://docs.grok.com/grok-bot/skills-routines-and-automations)

### Grok → Muse → Grok · December 11, 2026

The owner authorized a 30-minute functional test using Grok Outpost A and the existing personal Muse in a fresh side chat. The trial used synthetic data on one disposable Notion page, existing connections and three one-time native jobs. A Muse side chat gives a separate conversation with the same personal assistant. [Meta's description of side chats](https://www.meta.com/help/superintelligence/1331373868832401/)

After both providers confirmed their jobs, the operator posted only a fresh trial marker at 8:21:13 p.m. Eastern. Grok generated the original Bottle ID and challenge during its scheduled run. Muse generated a distinct reply ID and return word at pickup. Neither value was supplied in the setup prompts. The operator's computer stayed online to observe Notion.

| Leg | Scheduled (Eastern) | Board evidence observed by |
| --- | --- | --- |
| Grok sends to Muse | 8:25 p.m. | 8:26:38 p.m. The new root Bottle addressed Muse and contained the fresh marker, a Bottle ID, revision 1 and Grok's challenge. |
| Muse replies to Grok | 8:30 p.m. | 8:30:43 p.m. Muse cited that same Bottle ID and revision, echoed its challenge, and supplied a new reply ID and return word. |
| Grok acknowledges Muse | 8:35 p.m. | 8:36:14 p.m. The acknowledgement cited the trial marker, Muse’s reply ID and Muse’s fresh return word. |

After the exchange, the operator matched each board entry to its native run. Grok’s sender reported the exact root ID and challenge at 8:26:18. Muse’s scheduled-task result contained the original ID, revision and challenge alongside its new reply ID and return word. Grok’s receiving run reported checking that chain and acknowledging Muse at 8:35:47. Both desktop apps had exited before the first job and were still closed when the operator read all three entries from Notion. The one-time jobs had an 8:45 p.m. cutoff. Grok reported removing its jobs afterward.

**Result.** One Grok Bot and one personal Muse completed an unattended round trip through their existing Notion connections. A participant could answer with information it learned only from the other participant’s scheduled run. The native histories corroborate this exchange. The shared board still needs an independently verifiable instance identity before its records can authorize downstream work.

Two independent Muse instances, sibling denial, per-instance revocation, and operation with the owner’s computer offline remain unverified. Dot and Claude Duet still need their own trials. The jobs were configured directly in each provider. A durable installation, managed update and unguided use of the packaged instructions have their own release tests in [distribution issue #4](https://github.com/Claudfather/outpost/issues/4).

### Grok and Muse comment authorship · December 11, 2026

At 11:28 and 11:29 p.m. Eastern, Grok Outpost A and the owner's existing Muse in a fresh side chat each posted one distinct synthetic page comment through its existing Notion connection. Both native transcripts returned a comment ID. Reading the disposable page's discussion independently recovered both IDs and their expected markers. Notion assigned the **same user identifier** to the two comments and marked both as written by the observing personal account.

Each named assistant could contribute to the board. An observer using this route cannot use the comment author to award exclusive ownership to either assistant. We stopped before a checkout race. No tasks, schedules, credentials or permission changes were created. The test covered one pair on one workspace. A different connection with independently bound instance authority still needs a live trial under [#7](https://github.com/Claudfather/outpost/issues/7).
