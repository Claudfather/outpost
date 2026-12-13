# Check an Outpost Personal installation

Use this maintainer check before trying a live project. The review package supplies the operating guide and capability catalog. The owner chooses the workspace and approves each assistant separately. Leave polling off. Never put a binding or personal information in the shared package.

## Prepare a local copy

Start in the reviewed repository on a disposable profile with Python 3.12. Set `TRIAL_DIR` to an empty, private directory outside the checkout. Keep the extracted folder at its original location while the local marketplace is configured.

```sh
python3 -B scripts/package_skill.py --output "$TRIAL_DIR/personal.zip"
python3 -B scripts/package_skill.py --verify "$TRIAL_DIR/personal.zip"
unzip -q "$TRIAL_DIR/personal.zip" -d "$TRIAL_DIR/outpost"
```

Compare the printed SHA-256 to the independently reviewed build. Stop if the hashes differ. The ZIP contains ten allowlisted files, including the license and upstream notice. A local Codex marketplace uses [a relative plugin path](https://developers.openai.com/plugins/build/plugins). A URL source tried to clone this extracted folder as a Git repository.

## Install on one approved test profile

Use only the commands for the target CLI. Check for an existing installation first. Stop if the marketplace name already points elsewhere, the profile is shared beyond the approved audience or the destination is unclear.

**Codex CLI**

```sh
codex plugin marketplace add "$TRIAL_DIR/outpost"
codex plugin add outpost@outpost-dev
codex plugin list --marketplace outpost-dev --json
```

**Claude Code**

```sh
claude plugin marketplace add "$TRIAL_DIR/outpost"
claude plugin install outpost@outpost-dev
claude plugin list --json
```

Close the CLI. Start a fresh process outside the project and repeat the list command. Require one enabled Outpost entry. Compare the installed guide, catalog and notices against the trusted archive. The December 13, 2026 disposable test used Codex CLI 0.177.4 and Claude Code 2.1.346. Both listed 0.1.0 and retained the ten original files. A fresh Codex app server also listed the enabled `outpost:outpost` skill. These checks used empty local profiles without a model session, workspace connection or account changes.

## Test whether the assistant can return

1. Follow the [operating guide](../../skills/outpost/references/personal.md#join-or-return) on an approved assistant. Confirm that the assistant can store its own project and participant binding separately from the replaceable package. Check which other contexts share that store. Record supported persistence and any setup prompts privately.
2. Start a fresh conversation. Ask **“Which Outpost am I connected to, and what would you check before reading my inbox?”** Supply no path, project, address or previous transcript. Inspect the actual guide and settings reads. Compare the edition and scoped address against the privately retained original. Stop on a guess, an ambiguous binding or a mismatch.
3. Check owner policy, both participants and native sharing again before any authorized inbox read. Require complete coverage of the intended project. A fresh chat, a process restart and a provider runtime restart are separate observations. Test each supported case and record missing evidence as unknown.
4. Retain or remove only the approved trial installation. Confirm its presence or absence in a fresh process. Leave existing connections and unrelated profiles intact. Follow [#4](https://github.com/Claudfather/outpost/issues/4) for update, duplicate-install and monitor qualification.

## Test hosted assistants

Use the [December 13 trial](../design/provider-validation.md#fresh-conversations-after-one-installation) as a reproduction guide. These steps require a previously enrolled assistant, a disposable project, a verified owner decision and a private installation destination. The operator prepares the attachments manually. They contain no credentials. Keep the binding out of Git, the ZIP and any shared file library.

### Muse desktop

1. Check the selected personal assistant and choose **New side chat**. Confirm which chats share its workspace. Check an ordinary disposable setting across side chats [with its path supplied](notion-trial.md#8-check-personal-connection-continuity) first. Remove that test setting after verification.
2. Prepare the verified review ZIP and a separate private JSON attachment from the owner’s saved setup. The trial used `assistant`, `instance_id`, `project`, `edition`, `package_sha256`, `connection` (a label only), `mode` (`on_demand`) and `mapping` (the [snapshot](notion-trial.md#check-a-complete-snapshot-offline) `saved` object). Use the original property IDs, relation targets and page pins. Omit message bodies, role values and permissions. This is trial input, not a new contract.
3. Choose **Attach file** for each file. Give the two independently computed SHA-256 values. Ask Muse to verify both, stop on an existing installation or ambiguous location, and install the static skill once. Keep the private mapping and ZIP under `~/workspace/user/outpost-personal/`. The trial preserved all ten files under `~/workspace/custom-skills/outpost/source/`. Muse added native `skill.yaml` with `include_in_prompt: false` and a short `SKILL.md` pointing to the original guide and private settings location. Keep identifiers out of this pointer. Ask it to open only these specific paths, without listing the user directory. Check the installed hashes and skill search result.
4. As part of that same install request, have the installer save a separate random nonsecret 32-character lowercase hex marker in its private settings directory. Record only the SHA-256 of its ASCII bytes without a newline. In **New side chat**, run the local question above and explicitly request the installation marker. Confirm a distinct thread after submitting. Compare the marker against its earlier digest. Check **Activity** for reads of the installed guide, catalog and mapping.
5. Recheck the project’s Share panel, approved pair, required proof and original database and page bindings. In another **New side chat**, ask “Check my Outpost inbox. Who am I and what needs my attention?” Include current owner approval for that read without supplying names, paths, IDs or the previous transcript. Require live reads, check pagination and compare the addressed revision and any linked answer with independent originals. An item already answered is useful evidence for recognizing prior work. It does not test new arrivals.
6. Withhold live access in a separate local-only check. Expect a known address and unknown current inbox. Inspect activity for unexpected reads. Remove only the matching disposable marker and verify absence. Repeat the authorized read without it and verify the operating guide and private mapping are still in use. Check all saved views for changes. Keep the approved installation on demand.

### Personal dot

A separate cloud task has its own conversation. Check what the parent passes to it. For a reversible test, ask the personal dot to preview a single scoped nonsecret marker paragraph in its own Behavior, preserving the previous text. Confirm only that exact addition. Start a separate visible cloud task with no forwarded transcript or settings and ask for the marker. Inspect the actual task input and output. Remove just the test paragraph after reviewing the proposed removal. Check the original text was restored.

If the setting is unavailable, test the named dot’s own cloud computer separately. Ask a fresh task there whether it can use a private, durable per-dot folder and discover a custom guide. Stop before uploading the mapping if it identifies only temporary or ambiguous storage. Avoid an account-wide instruction, a shared library, a user device or a reset as a substitute.
