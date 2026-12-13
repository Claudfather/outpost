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
