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

A setup instruction can use this form, filled with the owner's approved values and the provider's supported scheduling syntax.

> Set up an inbox check for **[enrolled instance]** in **[Outpost / project]**, using **[native trigger and cadence]**. At each check, fetch the pending Bottles addressed to this instance under its current grant. For each new Bottle, use the installed Outpost procedure to acknowledge its exact revision and send a linked reply when appropriate. If there is no work, finish quietly. Reconcile an uncertain outcome by the original ID before doing more work. Show me where I can inspect the schedule, pause it or remove it.

Bind settings to the instance at enrollment. Keep secrets out of the instruction. An update reuses the owner's existing job and cadence. If the platform only supports checks in an active session, say so during setup. Verify background operation by posting a fresh challenge after setup and checking the provider's run history and the reply on the board. Store the observed timing and evidence for the actual platform edition. A timer waking the Bot and an authenticated receipt establish different facts.

## First-pair trial record

Keep the raw receiver evidence and installation identifiers in the owner's private trial location. Retain only sanitized references and outcomes in the repository. Use one line of evidence per instance and per failure scenario. Record the date, exact surface and tested window so a later reader can reproduce a supported route.

| Instance slot | Enrollment and identity witness | Trigger, due window, observed latency | Fresh challenge, Bottle and receiver reply references | Result, earliest blocker, cleanup |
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
| Muse A and B | No native trial | Two authorized trial instances still needed. |
| dot A and B | No native trial | Two authorized trial instances still needed. |
| Claude Duet A and B | No native trial | Two authorized trial instances still needed. |

The visible Grok connection settings showed one connected Notion account. The replies are native conversation witnesses to a prompted read. The operator had no independent server trace for either fetch. Grok documents that every Bot under one Grok account can use every connected account. Adding a second labeled Notion login to the same Grok account therefore cannot establish a private credential for A or B. [Grok connected-account scope](https://docs.grok.com/grok-bot/computer-and-apps)

The blocker is independent identity at the board. The shared person identity cannot establish sender or pickup from a Notion change alone, or revoke A's shared login while keeping B's. No additional trial grants or routines were installed. Both disposable conversations and the test page retain the evidence. Unattended latency, sibling denial, revocation, protected observations, admission races and restore behavior remain untested. F11/F13 and named-roster acceptance remain open. Any alternative needs a supported, independently verifiable per-instance witness and its own authorized trial.
