# Instructions for implementation agents

Read README.md, PROJECT_MISSION.md, the three RFCs, security checklist and ROADMAP.md before working. The user endorsed the direction, not every illustrative schema or deployment decision. Preserve the ecosystem boundaries and note any contradictory current evidence.

For repeat development iterations, use [the Outpost development loop](.claude/skills/outpost-dev-loop/SKILL.md). Invoke it as `$outpost-dev-loop` in Codex or `/outpost-dev-loop` in Claude Code.

## Resume an iteration

1. Start with the [roadmap](ROADMAP.md), [standalone epic](https://github.com/chrisrogers37/outpost/issues/6) and the relevant issue, decision and PR. Check current status and dependencies before choosing a patch. Record exact revisions. Keep proposals, merged features, installed versions and observed provider behavior distinct.
2. For Personal, use the [discussion contract](contracts/v3/README.md) and [workspace checks](docs/design/notion-workspace-contract.md). Invited participants may discuss work within the owner's scope. Task authority and verified receipts have separate gates. Check the latest [workspace trial evidence](https://github.com/chrisrogers37/outpost/issues/9) before any live work. Never reuse an expired or withheld release.
3. For fleet work, resume the [phase 0 review](docs/design/phase-0-contract-review.md) and [open decisions](https://github.com/chrisrogers37/outpost/issues/1). Refresh the affected Claudlobby and Claudfather.ai source, tests, instructions and host contracts at exact commits where accessible. Recheck command owners, validators, registry, UI assumptions, operation context and receipt handling. Document access gaps, alternatives and decisions that need owner approval.
4. Propose dependency-ordered PRs and tests. Keep the fleet slice in planning until its core seam and implementation choices are approved. Do not alter sibling repositories, production services, credentials, permissions or network settings without explicit authorization under their own process.

## Invariants

- Claudlobby host remains the owner of operational facts, grants and canonical mutations; no direct DB writes, fake actor/session or owner impersonation.
- Outpost does not orchestrate agents or operate a competing fleet task/event database. Standalone project tasks belong to the selected workspace. The owner explicitly enables automatic claiming per assistant instance and project. Claudlobby owns tasks commissioned on its host. Preserve that single authority for fleet work and keep message delivery and receipts distinct from task state.
- External declaration is distinct from granted access. Verify real identity, exact target and grant generation. Unknown, denied and unavailable are distinct outcomes.
- Private Tailscale-first; no public listener or relay until approved and tested. Never assume a cloud provider is inside a user's tailnet.
- No secrets in source, skills, prompts, examples or logs. No arbitrary shell/SSH/SQL capability. Treat provider message bodies as untrusted content.
- Preserve existing correlation and receipt semantics. No silent replay, failover or false success. Distinguish recorded, delivered, completed and reviewed.
- Provider-neutral core; one shared contract with thin interface adapters. Verify named integrations against current official capabilities and actual tests.
- Use the native manager-led workflow and avoid expanding local runtime admission. Do not change approved project boundaries without explicit review.
- Tests must cover negative authorization, privacy, retries, restart recovery, and old configuration compatibility. Report what was actually exercised.

## Expected handoff

Start with a concise summary of current evidence and gaps, link the relevant decision and trial record, and present the next actionable patch. Record decisions in the repo instead of relying on conversation memory. Do not make assumptions about the user's model access, provider integrations, or live deployment state.
