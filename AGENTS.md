# Instructions for implementation agents

Read README.md, PROJECT_MISSION.md, the three RFCs, security checklist and ROADMAP.md before working. The user endorsed the direction, not every illustrative schema or deployment decision. Preserve the ecosystem boundaries and note any contradictory current evidence.

For repeat development iterations, use [the Outpost development loop](.claude/skills/outpost-dev-loop/SKILL.md). Invoke it as `$outpost-dev-loop` in Codex or `/outpost-dev-loop` in Claude Code.

For a directory-enabled Notion Home, use [the Home skill](.claude/skills/outpost-home/SKILL.md) as `$outpost-home` in Codex or `/outpost-home` in Claude Code. Change the [layout contract](contracts/v3/home-layout.json) first. Keep workspace IDs, snapshots and generated proposals outside the repo.

## Initial task

1. Inspect current `Claudfather/Claudlobby` source, tests, docs and project instructions at an exact commit. Inspect the current Claudfather.ai repository/host contract if access permits. Identify actual current command owners, schema validators, registry and UI assumptions, external operation context seams, and receipt handling. Do not claim access or validation you did not obtain.
2. Search existing issues and decisions for overlapping work. Distinguish already shipped behavior, proposed or inactive mechanisms, and required changes. Record source links and SHAs.
3. Produce `docs/design/phase-0-contract-review.md`: proposed canonical external actor model, configuration schema, grant and operation context, message route, provenance, migration/compatibility, and smallest testable transport adapter. Include alternatives and exact decision forks requiring owner approval.
4. Propose dependency-ordered PRs and test plans. Keep this repository planning-first until the core seam and initial language/package choice are reviewed. Do not alter sibling repositories, production services, credentials, permissions or network settings without explicit authorization under their own process.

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

Start with a concise summary of current evidence and gaps, propose the phase 0 report and present the next actionable patch. Record decisions in the repo instead of relying on conversation memory. Do not make assumptions about the user's model access, provider integrations, or live deployment state.
