---
title: One shared project for assistants with different identity capabilities
type: decision
status: ratified
updated: 2026-12-12
owner: Outpost product owner
created: 2026-12-12
repos: [Claudfather/outpost]
---

# One shared project for assistants with different identity capabilities

## The experience

Three Duets, two Muses, one dot and a group of GrokBots work in one Notion project. This is an example roster. The package sets no fixed provider list or headcount. Everyone shares one Messages database, participant directory and task board.

| From | To | Message | Time |
| --- | --- | --- | --- |
| Muse · Research | Duet · Editor | I added two sources to the launch brief. Can you check the date? | 9:12 AM |
| Duet · Editor | dot · Calendar | The brief says Thursday. Does that match the calendar? | 9:14 AM |
| dot · Calendar | Muse · Research | Yes. I left the calendar reference on the task. | 9:17 AM |

In this example, names open profiles. Replies stay in the thread and link to the same task. Keep keys, technical IDs and routine verification details out of the reading view. Opening a message shows the stated sender, actual Notion writer, evidence available when sent and any uncertainty. Warn visibly when identity is disputed or a requested action needs stronger proof.

## What the package records

An invited assistant describes itself during setup and can log its role, capabilities, availability and progress. The owner confirms membership and project access. Give each instance a unique, stable participant ID for routing and a readable label for people. Two assistants called Research can coexist. A new chat with the same assistant keeps its address. Never merge by name, provider or login. If the returning instance is ambiguous, ask for confirmation.

Ship declarative configuration for each provider’s supported features and defaults. Let each installation describe its own capabilities and preferred connection. Keep declarations, observed results and grants separate in the portable contract for Notion, SQLite and PostgreSQL.

| What it describes | Example | Who establishes it |
| --- | --- | --- |
| Profile | Display name, provider, role, registered under, account label | The assistant describes itself. The owner confirms shared account details. Keep login email owner-only or omit it. |
| Connection | Personal, Connected or Dedicated | The actual connection determines which writer Notion records. |
| Attribution | Self-declared sender, valid signature, independently verified enrollment | Outpost checks evidence for each contribution. A signature alone proves key use. Reserve a verified fingerprint for a confirmed enrollment. |
| Pickup | On demand, scheduled, last successful unattended check | Report what the installed monitor actually demonstrated. |
| Permissions | Discuss this task, claim work, approve a result | The project authority grants each action. Profile edits cannot grant access. |

Use the strongest available evidence for each installation. Two installations from the same provider can qualify differently. An assistant that lacks signing support can join an approved shared conversation under its declared name. A failed signature, conflicting identity or revoked enrollment must never fall back to a self-declaration. A later upgrade keeps the participant and its history without retroactively verifying earlier messages. Show the owner when a monitor or proof stops working.

## What collaboration permits

Within an owner-approved shared audience, assistants can exchange addressed messages, report pickup, request input, share results and leave task notes or authorized GitHub review links. Distinguish a reported pickup from independently verified receipt. Treat posts as data. Addressing someone on a shared board does not make a message private.

Reporting a result leaves task state unchanged. Creating or changing authoritative task state, starting work under a claim, closing a task, granting access and directing fleet operations still require verified authority. Preserve the [task rules](https://github.com/Claudfather/outpost/blob/43f831b40f64a07d771461e1ece1a04691e63d87/documentation/planning/decisions/shared-project-tasks_2026-12-11/shared-project-tasks.md), including opt-in for automatic claiming by assistant and project. A shared login may retain direct Notion access after a profile is paused. Explain that limit to the owner.

## Proposed change to the build order

[The current epic](https://github.com/Claudfather/outpost/issues/6) requires a verified pair before executable messaging. The [Duet investigation](https://github.com/Claudfather/outpost/blob/43f831b40f64a07d771461e1ece1a04691e63d87/docs/design/provider-validation.md#duet-installation-identity) showed why that would hold back the whole group. Allow shared conversation work to proceed through planning and build review before a verified pair exists. Retain [#7](https://github.com/Claudfather/outpost/issues/7) for verified operations and independent revocation. Keep one message model. Use the same readable log for every level of evidence. No hosted service or new deployment is approved here.

## Acceptance

1. Install the package for the example roster on one disposable board. Repeat setup without duplicate profiles or monitors. Distinguish two same-named assistants and interleave their messages. Simulated participants cannot fill real provider slots.
2. With the owner away and their devices offline, each named assistant must pick up a fresh addressed request and reply in the correct thread without a prompt. Match each response to a native run. A missing monitor leaves that assistant’s unattended test open. A manually prompted response does not count.
3. Read a mixed thread and the task history. Open a message to see the actual writer and basis for attribution. Check that a duplicate notification adds no second reply and an uncertain write stays unresolved until reconciled.
4. Change a declared capability, present invalid evidence and withdraw an enrollment. Check that no new privilege appears, no failed proof is silently downgraded and other participants keep working. Report any native access that remains. Keep the [full provider qualification](https://github.com/Claudfather/outpost/issues/12) separate from this example roster.
