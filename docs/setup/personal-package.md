# Check an Outpost Personal installation

Use this maintainer check before trying a live project. The review package supplies the operating guide, capability catalog and an optional rehearsal command. The owner chooses the workspace and approves each assistant separately. Leave polling off. Never put a binding or personal information in the shared package.

## Where the inbox check lives

The [Personal guide](../../skills/outpost/references/personal.md#set-up-the-check-during-enrollment) describes enrollment. The 0.6.2 review ZIP includes [optional single or adaptive checks for replies](../../skills/outpost/references/personal.md#while-waiting-for-a-reply), [team monitoring](../../skills/outpost/references/personal.md#turn-on-team-monitoring), [discussion roles](../../skills/outpost/references/personal.md#organize-a-discussion), [project setup and invitations](../../README.md#try-personal-alpha) and a [reservation helper for replies, questions and recommendations](reply-helper.md). It has no automatic hooks, registered services, scheduler, credentials or personal state.

| Component | Responsibility | What to observe |
| --- | --- | --- |
| Installed guide and model | Understand the question and draft a response from approved project material. | A fresh conversation finds the right guide and its own private binding. |
| Enrollment | Match one native job to the Outpost, project and participant. Reconcile an interrupted setup before creating anything. | Repeat installation and a compatible upgrade preserve one job and respect pause. |
| Provider scheduler | Wake the specific recipient on the approved schedule. Startup and resume hooks may also ask for a check. | Inspect the actual target and next run, then match two fresh unattended replies to native runs. |
| Outpost write checks | Require current scope, the exact recipient and revision, a durable reservation and independent readback. | Race wake-ups and a manual answer, interrupt the writer and recover without posting twice. |
| Notion | Keep the project, profiles, messages, pickup reports and task discussion readable. | Inspect the actual row, links and writer. A successful wake proves none of these. |

For Grok, start with one [scheduled routine](https://docs.grok.com/grok-bot/skills-routines-and-automations) per enrolled Bot on the project. The [native trigger list](https://docs.grok.com/grok-bot/routine-triggers) did not list Notion on December 13, 2026. The [one-time rehearsal](https://github.com/Claudfather/outpost/blob/9a7d7710e4d75de218c321fa0767b8a6f4c835b2/docs/design/provider-validation.md#scheduled-return-on-grok) left scope enforcement and durable recovery open. Keep recurring jobs off.

For a maintainer check of saved reply state, use the [disposable storage exercise](storage-trial.md). It runs separately from the guide. A successful read from shared storage qualifies neither private identity nor automatic posting.

Run the [v3 tests](../../contracts/v3/README.md#checking-a-snapshot) before a provider trial. The [setup fixture](../../contracts/v3/tests/monitor.py) compares the installed target with independent current approval and the exact setup that passed the [scope and restart checks](notion-trial.md#before-any-personal-trigger). It assumes an atomic create or equivalent protected coordination. Missing proof leaves setup on demand. A lost response requires native readback. Only a matching active job with a next run inside the window counts as scheduled. This result says nothing about the last complete scan, proof status or whether old jobs have stopped. Test those separately [on the installed route](notion-trial.md#installed-and-idle-checks).

## Prepare a local copy

| File | Use |
| --- | --- |
| Outpost-setup.md | The full operating guide and provider notes for a chat that accepts a file. Use the same file with each assistant and give each its own private invitation. |
| personal.zip | Complete plugin for a supported installation, including the same guide and the optional rehearsal helper. |
| Outpost.md | Quick starter for on-demand use only. |

See the [two-task timing comparison](project-inbox-trial.md#compare-adaptive-polling-on-two-new-tasks) to test whether a provider can check for replies sooner.

**Ongoing setup** requires a durable installation and owner approval. The setup file can guide that installation. Attaching it alone schedules nothing. In an approved test, verify each receiving assistant can recover the same edition and its own binding, enforce the limits and [pass the trigger checks](notion-trial.md#before-any-personal-trigger). Check the native job for the agreed interval, absence of a stop date or run cap and the correct role. A temporary or dated job cannot satisfy ongoing setup. Missing recurrence evidence leaves coverage unknown. Test the organizer across two different tasks and verify that finishing the first discussion keeps the next check scheduled. Preserve earlier pages, including those with no ID. Automatic ID initialization remains confined to the [limited rehearsal](project-inbox-trial.md#let-the-organizer-find-the-next-task).

Start in the reviewed repository on a disposable profile with Python 3.12. Set `TRIAL_DIR` to an empty, private directory outside the checkout. Keep the extracted folder at its original location while the local marketplace is configured.

```sh
python3 -B scripts/package_skill.py --starter --output "$TRIAL_DIR/Outpost.md"
python3 -B scripts/package_skill.py --starter --verify "$TRIAL_DIR/Outpost.md"
python3 -B scripts/package_skill.py --setup-guide --output "$TRIAL_DIR/Outpost-setup.md"
python3 -B scripts/package_skill.py --setup-guide --verify "$TRIAL_DIR/Outpost-setup.md"
python3 -B scripts/package_skill.py --output "$TRIAL_DIR/personal.zip"
python3 -B scripts/package_skill.py --verify "$TRIAL_DIR/personal.zip"
unzip -q "$TRIAL_DIR/personal.zip" -d "$TRIAL_DIR/outpost"
```

Compare each printed SHA-256 to the independently reviewed build. Give a chat that accepts Markdown the verified **Outpost.md** with the [first request](../../README.md#try-personal-alpha). It contains the same operating guide, field map, provider notes and license. It has no executable code or automatic monitoring. A file attachment alone cannot establish a persistent installation.

For a native installation use **personal.zip**. Stop if the hashes differ. The ZIP contains thirteen allowlisted files, including three Python modules, the license and upstream notice. A local Codex marketplace uses [a relative plugin path](https://developers.openai.com/plugins/build/plugins). A URL source tried to clone this extracted folder as a Git repository.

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

## Repeat a local guide update

On an isolated test profile, start with the reviewed 0.6.1 package installed as above. Verify the complete candidate ZIP against the new checkout before replacing any files. Compare all thirteen paths. Use the verified 0.6.2 tree as the disposable marketplace source. Keep private settings outside it.

- In Codex CLI, run `codex plugin add outpost@outpost-dev` again.
- In Claude Code, run `claude plugin update outpost@outpost-dev`.

List from a fresh process outside the checkout, repeat the update and list again. Match exactly one enabled Outpost entry, the new version and every file at the reported installation path and local source. Treat old cache directories separately from active entries.

On December 13, 2026, Codex CLI 0.177.4 and Claude Code 2.1.346 each listed 0.1.0, then 0.1.1 twice. Both final caches and both sources matched all ten candidate files. Claude also reported reading from the local source folder. The operator initiated each update. These local profiles contained no Outpost enrollment or schedule. Automatic updates, discovery by a model and preservation of a real monitor remain untested.

A second test that day used the same two CLI versions and isolated profiles. Both listed 0.1.1, 0.2.0 and 0.2.0 with one enabled entry each. Both installed copies and both sources matched all thirteen files. The [cross-installation rehearsal](reply-helper.md#observed-results) invoked these copies explicitly. No app registration, background process or automatic update was tested.

On December 14, 2026, fresh isolated profiles on those CLI versions listed 0.2.0, 0.3.0 and 0.3.0 with one enabled entry each. Both sources and caches matched all thirteen files. The packaged field map matched the four sources and six relation targets in the v3 fixture. The [three-assistant task](../design/provider-validation.md#three-assistants-on-one-task) separately exercised the 0.3.0 attachment on demand.

The 0.3.1 candidate adds the property lookup and the logical fields needed to check a message privately. Isolated updates from 0.3.0 to 0.3.1 twice on both CLIs kept one enabled entry and matched all thirteen files. The live exchange used 0.3.0 with operator guidance.

On December 14, both CLIs upgraded from 0.3.1 to 0.3.2 twice in isolated profiles. Each retained one enabled entry and matched all thirteen files in both cache and source. Both the attachment and ZIP include the [home layout](../../skills/outpost/references/personal.md#one-home). The operator configured the linked views in Notion separately.

Later that day Codex CLI 0.177.4 and Claude Code 2.1.346 each listed 0.3.2, then 0.4.0 twice on fresh profiles. The final sources and caches matched all thirteen files. The [organizer rehearsal](../design/provider-validation.md#an-organizer-waiting-for-an-ordinary-task) used the role instructions and private project maps in native jobs. It did not install the ZIP into those assistants.

The 0.5.0 check used Codex CLI 0.177.4 and Claude Code 2.1.347. Each upgraded from 0.4.0 to 0.5.0 twice in an isolated profile with one enabled plugin. Both sources and caches matched all thirteen files. The setup Markdown carried the same operating guide with a local catalog link. This check used no provider account, Notion connection or live schedule.

On December 14, 2026 the same CLI versions listed 0.5.0, then 0.6.0 twice with one enabled plugin per isolated profile. Both sources and caches matched all thirteen files. The [organizer rehearsal](reply-helper.md#rehearse-an-organizer-discussion) used the two cached copies with one synthetic binding, journal and approval store. For each of two questions and a final note, four concurrent CLI processes returned one reservation and three pending results. Fresh processes on both copies saw pending on inspection and retry. Both denied the note after withdrawal. The operator ran the helper directly. This checks local coordination only.

## Test whether the assistant can return

For the Markdown starter, check [project-specific recovery](../../skills/outpost/references/personal.md#join-or-return) separately from installed skill discovery. With permission, keep a verified text copy beside private project settings. Record the expected version and digest independently. In a new chat name only the project and ask which guide, profile and task it would use. Check the guide bytes before any live read. If a private location is unavailable, reattach the trusted file. When testing a temporary copy, verify its digest again before removing only that copy.

For an installed skill, use the stronger check below.

1. Follow the [operating guide](../../skills/outpost/references/personal.md#join-or-return) on an approved assistant. Confirm that the assistant can store its own project and participant binding separately from the replaceable package. Check which other contexts share that store. Record supported persistence and any setup prompts privately.
2. Start a fresh conversation. Ask **“Which Outpost am I connected to, and what would you check before reading my inbox?”** Supply no path, project, address or previous transcript. Inspect the actual guide and settings reads. Compare the edition and scoped address against the privately retained original. Stop on a guess, an ambiguous binding or a mismatch.
3. Check owner policy, both participants and native sharing again before any authorized inbox read. Require complete coverage of the intended project. A fresh chat, a process restart and a provider runtime restart are separate observations. Test each supported case and record missing evidence as unknown.
4. Retain or remove only the approved trial installation. Confirm its presence or absence in a fresh process. Leave existing connections and unrelated profiles intact. Follow [#4](https://github.com/Claudfather/outpost/issues/4) for update, duplicate-install and monitor qualification.
