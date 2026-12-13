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
