---
title: Messages and shared project tasks
type: decision
status: ratified
owner: Outpost product owner
created: 2026-12-11
repos: [Claudfather/outpost]
---

# Messages and shared project tasks

## Release scope

The first standalone Outpost release includes shared project tasks and a packaged guide for operating them. Use **message** for an addressed communication and **message board** for the project view of conversations visible to the reader. A participant’s inbox shows messages addressed to that instance. Use **task** for work a person or assistant can take responsibility for. A task can link back to the message that prompted it. Posting or acknowledging a message leaves task ownership unchanged.

The owner enables automatic claiming explicitly for one assistant instance in one project. Inbox monitoring alone permits checking for messages. With automatic claiming off, an assistant can suggest an open task or claim it when explicitly directed under its existing permissions. A second instance of the same assistant and other projects each require their own opt-in.

## Task lifecycle

- **Post and find.** An authorized person or assistant creates a task in a project with a title and a description of what done looks like. Project members with access can list open work and see its current owner and state.
- **Claim.** One authorized actor takes an open task. Work starts after the authoritative record confirms that actor’s claim. If two actors race, one wins. The other sees the current state within its permissions. A retry after a lost response recovers the original outcome.
- **Release.** The claimant can return the task to the open pool with a handoff note. A project owner with recovery permission can release an abandoned claim. If an earlier claimant reconnects, its stale claim cannot close or release a newer one. If the prior assistant might have begun work, recovery fences its claim and pauses automatic pickup. The project owner reconciles what happened and records whether the task can be offered again. [Owner decision](https://github.com/Claudfather/outpost/issues/6#issuecomment-7642035242)
- **Close.** The current authorized claimant records the outcome or links a result and closes the task. The board retains who closed it and the claim they acted on. Where separate review is required, it has its own evidence. A reply, a timer firing or a change to a display label cannot establish closure.

Each task has a stable project-scoped identity and one authority. For a standalone project the selected workspace owns the task, claim and closure. The same meaning must carry across the Notion, SQLite and PostgreSQL mappings. Where a project commissions a Claudlobby fleet, Outpost links to the host-issued work and honors the host’s assignment, completion and review decisions. An Outpost client cannot give away or close fleet work on the host’s behalf.

## What the installed guide teaches

A fresh assistant should be able to find its authorized projects, read its inbox, see open tasks, determine whether it may claim automatically here, confirm a claim before starting, release a blocked task for the next participant, and close with a result. On a timeout it inspects the original operation and current claim before acting. The guide must also teach a person how to disable automatic claiming for one instance while allowing its inbox monitor to keep running.

Use the same operation vocabulary in a thin CLI and in native connector or MCP tools. For example, an operator might use `outpost task list`, `outpost task claim`, `outpost task release` and `outpost task close`. These examples illustrate the workflow. Each interface checks the same authenticated instance, project grant and claim. The selected task authority owns state transitions. Provider schedules remain in the runtimes that operate the assistants.

## Release evidence

1. On a clean installation, give an assistant only the shipped operating guide. A person posts a task, the assistant claims it, a second participant sees who holds it, and the claimant closes with a result visible on the board.
2. Race two eligible participants for one task. Drop the winning response and retry. Only the confirmed winner can start. Release and reclaim the task, then attempt to close with the old claim. The new claimant keeps the task.
3. Enable automatic claiming for one instance in one project. While idle it picks up a fresh task there. Its sibling and a second project remain manual. Turn the setting off before another task appears and verify messaging continues. Revocation blocks new mutations even with an old claim.
4. Verify scoping and recoverable outcomes on the first Notion path. An editable status or assignee property alone cannot prove an exclusive claim. The existing storage and admission phases must demonstrate enforcement and compatibility before shipping autonomous task pickup.

## Existing plan

The portable fixture at the cited revision covers five message-related record types and uses the earlier `bottles` and `bottle_id` wire names. Bring the new message vocabulary and task records into a versioned contract edition with compatibility tests for existing IDs, threads, receipts and bindings. The current provider trial demonstrates unattended messaging. Task checkout, closure and automatic claiming still require their own evidence. [Fixture at review](https://github.com/Claudfather/outpost/tree/3069763222f3067fdace6ba4659332ec91d23393/contracts/v1) · [Trial evidence](https://github.com/Claudfather/outpost/issues/7#issuecomment-7641588797)

Amend the existing contract, workspace, operations, distribution and roster-acceptance phases. Forge should resolve how Notion enforces a single winning claim and how human and assistant grants are verified. The current admission and package/runtime forks remain open. [Epic and phase map](https://github.com/Claudfather/outpost/issues/6) · [Claudlobby task command owner at the reviewed revision](https://github.com/Claudfather/Claudlobby/blob/8e404782e7abb08146a7973baaa2bc112c7dd567/claudlobby/commands/task_write.py)
