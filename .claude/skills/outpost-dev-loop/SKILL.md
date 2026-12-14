---
name: outpost-dev-loop
description: Run or resume an Outpost maintainer iteration. Use for provider trials, contract changes, or turning trial evidence into a tested improvement to Outpost and its skills.
---

# Outpost development loop

Start with one question whose answer would change the next development decision. Finish with the evidence, the smallest change it supports, and a handoff another maintainer can resume. This is a repository development skill. The inbox procedure distributed to enrolled assistants has its own [distribution phase](https://github.com/Claudfather/outpost/issues/4).

## Pick up the thread

Read [AGENTS.md](../../../AGENTS.md). Use the [epic](https://github.com/Claudfather/outpost/issues/6) to find the owning phase and its current dependencies. Read the issue, linked PR at its actual head, and relevant entries in the [provider trial record](../../../docs/design/provider-validation.md). When resuming, use clauDNA's session continuity workflow and the specific artifact named by the handoff. Reconcile stale status against the repository and issue.

Choose the smallest experiment or patch that distinguishes the remaining possibilities. Write down the expected observation and what would leave the claim open. A fixture change can use the [portable conformance suite](../../../contracts/v1/README.md). A change to agreed product direction goes through Kindle ratification. Route a material implementation fork through Forge and its plan review. Use the published phase gates before starting executable adapters or changing sibling repositories.

## Run the iteration

- **For code or fixtures**, reproduce the specific gap at the selected revision, change the owning contract or implementation, and rerun the check through its normal entry point. Identify the stores, clients and versions actually exercised.
- **For a live trial**, establish which workspace, instance addresses, actions, time window and usage limit the owner authorized. Reuse approval for fresh attempts within that scope. Record any extension with its time zone and end time. Give each attempt its own run ID and close out its temporary material. A prior trial's expiry or a new recipient requires scoped permission before contact. In the meantime, continue any independent fixture or documentation work.
- **For persistence**, record exactly what changed between observations. Distinguish a new turn after reloading the web client, another chat with the same assistant, a new native task run and a confirmed runtime restart. First test an ordinary setting with a random marker. Have the assistant return only its digest, then read the marker from the exact file in the new context without supplying the value. Verify independently and check cleanup. Record a missing storage guarantee as unknown. A settings file gives no evidence of private signing support. Never reset a personal assistant to simulate a disposable test.
- **For unattended pickup**, use the provider's native routine or supported trigger. Read back the saved job in the provider, including its target instance, next eligible run and how it will stop. Post a fresh, distinct challenge for each intended recipient *after* setup. For a round trip, release the trial with a fresh marker after all jobs are saved. Have the sender generate the original message and challenge at run time. Have the receiver reply to that exact ID and revision with a fresh return value of its own. Verify the sender later reports the reply ID and that value. Read the board before reopening the clients. Match the receipt to native run evidence and report which clients were closed and which hardware remained online.
- **For identity or recovery**, test the particular claim on the authorized disposable setup. A matching reply on a shared board establishes that the reply was recorded. Attribute pickup to an instance only when its native run or another independently attributable receiver witness matches the message and revision. Independent authority also needs sibling denial and revocation with a working sibling. If a response is lost, inspect the original request and receipt before retrying. Plan cleanup within the authorized window. At expiry, stop new work and record the last observed state of each trial job and grant, any pending cleanup, and any unknown effect.

Record any operator prompts and actions separately for setup, pickup, reply and cleanup. An assistant may report seeing no prompt even when the operator approved one. A required click during pickup or reply rules out unattended success for that step. A cleanup click alone says nothing about pickup. If the operator view or equivalent evidence was unavailable, leave the need for approval unknown.

Before racing a checkout, have each authorized assistant leave a distinct synthetic marker in a record that exposes authorship. Read both records from the workspace independently and match their IDs to the native receipts. Compare the workspace-issued author identifiers or verified enrollment evidence. If both resolve to the same account and there is no separate instance-bound proof, record the shared authority and stop the race. Distinct author identifiers justify the sibling-denial and revocation checks; they do not establish either check on their own. [Grok and Muse trial](https://github.com/Claudfather/outpost/issues/7#issuecomment-7644612971)

For a [shared storage trial](../../../docs/setup/storage-trial.md), preserve the initial digests before asking for the values. Compare the actual program start and end times. Two jobs due together can run sequentially. Two overlapping processes under one Bot test a different claim from two native runs. Check the stored winner against both results. Start order and one assistant’s explanation can mislead. Record which runs overlapped and whether the client or owner hardware was online.

For a [packaged reply check](../../../docs/setup/reply-helper.md), compare package bytes separately from mutable databases. Run the same request against the current journal and a pre-write copy while retaining the current approval. Reverse the restore in a separate local test. Neither case may reserve a second reply. Report whether the command came from a staged folder or an installed copy, and whether a provider or the test operator launched it. An SDK test alone cannot qualify a provider integration.

### Check a two-assistant signing transcript

Use the [offline check](scripts/check-continuity.mjs) for the two-party synthetic Ed25519 trial only. From the repository root with Node 22 or later, run `node .claude/skills/outpost-dev-loop/scripts/check-continuity.mjs < private-trial.json`. Keep the input outside Git in the scoped trial directory. The [generated test cases](scripts/check-continuity.test.mjs) run with `node --test .claude/skills/outpost-dev-loop/scripts/check-continuity.test.mjs`.

Provide a JSON array of two objects. Start with the operator’s original ASCII string `pair`, the `publicKey` pinned from the intended native client and `pairSignature`. Run the command with `--pairs` before the input redirect. After it passes, issue the fresh actions. Add the original `action`, `actionSignature` and `signatureDigest` (SHA-256 of the raw action signature) to each object and run without the flag. Use lowercase hex for raw keys, signatures and hashes. Keep private keys on the assistants. Never accept a replacement key or reconstruct the challenge from a reply.

```text
outpost-trial-only|run|pair|label|actor|nonce
outpost-trial-only|run|board|project|actor|message|recipient|message_id|1|body|body_hash|request_id|g1|nonce
```

Use a random 12-hex run label, lowercase UUIDs for all IDs, unique 24-hex nonces, printable ASCII label and body without pipes, and SHA-256 of the exact body. Sign each line without a newline. Verify both pairing signatures before issuing new challenges addressed to each other in the next context. Compare the returned bytes with the operator’s retained inputs. Success means two distinct keys each verified twice on the supplied data. Rechecking a saved transcript will still pass. Freshness across runs, exclusive access, revocation and unattended execution require separate evidence.

## Record what changed and evolve the skill

Record the result against the original question. For provider work, use the redacted template in the trial record. Keep raw account evidence and workspace identifiers in the approved private location. Link the redacted result or patch to its existing issue. In the clauDNA handoff, record the exact revision, observed result, open decision and next authorized step.

When a trial establishes or changes a setup step, update the repository procedure linked from the [workspace phase](https://github.com/Claudfather/outpost/issues/9) or the relevant provider trial. Record who performed each step, the exact UI choices or commands, permission scope, binding or trigger, expected readback and cleanup. Mark trial-only workarounds and untested product steps. Check that another maintainer can follow the procedure using placeholders and disposable records. A repeated run with identical setup only needs its new observations and cleanup in the dated evidence.

At the end of each iteration, ask **what should the next maintainer or enrolled assistant do differently?** If the evidence reveals a reusable development step, extend or correct this SKILL.md in the same reviewable change. If it improves how assistants check an inbox, update the user-facing recipe in its owning phase. Keep provider-specific findings in the trial record and link to them when needed. A timing measurement or a one-off exception can stay in the evidence without a skill edit.

When a repeated manual check has deterministic inputs and outputs, it can become a small helper alongside this skill. Verify it against a retained synthetic fixture. Exercise each skill change against the case that motivated it and a nearby case where it should behave differently. Carry a broader rule forward only if both checks support it. Continue with the next in-scope iteration when authorized. Hand off a decision to the owner when the next experiment requires new authority or a product choice.
