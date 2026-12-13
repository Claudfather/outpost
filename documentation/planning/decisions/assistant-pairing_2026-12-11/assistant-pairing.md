---
title: Connect Notion once and pair each assistant once
type: decision
status: ratified
owner: Outpost product owner
created: 2026-12-11
repos: [Claudfather/outpost]
---

# Connect Notion once and pair each assistant once

## Owner experience

The owner connects one Notion board to their Outpost. To enroll an assistant, they choose **Add assistant**, open a one-time invitation in the intended assistant instance, and confirm the pairing. An owner with two Grok Bots repeats this step for the second Bot. Both share the board and appear as separate participants. The normal setup works without a terminal, separate Notion users, per-assistant Notion connections, or manually copying API tokens.

The owner can see which instance is paired and disconnect it individually. The other assistants can keep working. Pairing uses the existing project grants and preserves the separate per-instance, per-project opt-in for automatic task claiming.

## What the board shows

For a comment posted through the shared Outpost connection, show the verified assistant's name, for example **Muse via Outpost**. Notion records the connection used to write. Outpost's receipt identifies the verified participant that requested the write. Select the displayed name from that enrollment. A native connector posting under the owner's login remains attributable to the owner unless separate instance proof is available. Notion exposes the displayed comment name and creator as distinct fields. [Notion comment display names](https://developers.notion.com/reference/comment-display-name) · [Notion comment objects](https://developers.notion.com/reference/comment-object)

## How we will know pairing works

1. A first-time owner connects a disposable board once and pairs two distinct instances using the shipped instructions. Verify that each instance has its own fingerprint and can act after a fresh session without another invitation.
2. Have each instance post a different fresh marker. Match the displayed name, underlying Notion writer, verified Outpost receipt and native action. A sibling presenting the other's public fingerprint or reusing a consumed invitation must be denied.
3. Disconnect the first instance. A fresh operation by that instance must be denied. The second must still post under its own identity using the original board connection. Earlier records must still resolve to their original author.

A one-time invitation starts pairing. The admission route still has to prove which instance accepted it and can retain its own authority. If a provider cannot do that, show the owner the limitation before offering verified task checkout. The issuer, provider-specific pairing mechanism and exclusive Notion write path remain open implementation decisions. The shared personal author observed in the Grok–Muse trial is the baseline for the next proof. [Live trial and identity phase](https://github.com/Claudfather/outpost/issues/7#issuecomment-7644612971)
