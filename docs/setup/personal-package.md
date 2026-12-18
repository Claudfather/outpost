# Check an Outpost Personal installation

Use this maintainer check before trying a live project. The review package supplies the operating guide, capability catalog and an optional rehearsal command. The owner chooses the workspace and approves each assistant separately. Leave polling off unless the owner requests it. Never put a binding or personal information in the shared package.

**0.11.1 guide candidate.** The starter, full guide and plugin share [Home navigation](../../skills/outpost/references/personal.md#one-home), [adding a project by request](../../skills/outpost/references/personal.md#add-a-project-to-home) and a [conversation walkthrough](../../skills/outpost/references/personal.md#follow-a-conversation). Installation does not rearrange an existing workspace, replace a saved routine or enable checkout.

Review the 0.11 series as a new minor version. A 0.10.x launcher must keep the older installation when offered this ZIP as a patch. Compare the reviewed contents, retain a working backup and verify each installed edition independently before a fresh activation. Only the full guide and plugin include the [existing project preview](project-inbox-trial.md#resume-one-existing-project). Every installation starts with this preview off. Existing permissions and pauses stay in place.

## Where the inbox check lives

The [Personal guide](../../skills/outpost/references/personal.md#set-up-the-check-during-enrollment) describes enrollment. The 0.10.0 candidate includes [planning with available assistants](project-inbox-trial.md#plan-with-whoever-is-available). It changes the skill entry point, so earlier editions need separate review. Keep a 0.6.x guide intact. An explicitly approved private trial card can sit alongside it. Never bypass the patch check. The review ZIP includes [optional single or adaptive checks for replies](../../skills/outpost/references/personal.md#while-waiting-for-a-reply), [team monitoring](../../skills/outpost/references/personal.md#turn-on-team-monitoring), [discussion roles](../../skills/outpost/references/personal.md#organize-a-discussion), [project setup and invitations](../../README.md#try-personal-alpha) and a [reservation helper for replies, questions and recommendations](reply-helper.md). It has no automatic hooks, registered services, scheduler, credentials or personal state.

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

**Chat setup** can be sufficient for Personal project discussion. Give the assistant the [chat prompt](../../skills/outpost/references/personal.md#set-up-from-chat) and its approved invitation. Let it choose how to remember and check back within the owner’s limits. Record its answer separately from any observed return. Follow the [writer’s chosen checks](project-inbox-trial.md#check-a-writer-before-entry) for a project trial.

**Verified ongoing monitoring** requires a durable installation and owner approval. The setup file can guide that installation. Attaching it alone schedules nothing. In an approved test, verify each receiving assistant can recover the same edition and its own binding, enforce the limits and [pass the trigger checks](notion-trial.md#before-any-personal-trigger). Check the native job for the agreed interval, absence of a stop date or run cap and the correct role. A temporary or dated job cannot satisfy ongoing setup. Missing recurrence evidence leaves coverage unknown. Test the organizer across two different tasks and verify that finishing the first discussion keeps the next check scheduled. Preserve earlier pages, including those with no ID. Automatic ID initialization remains confined to the [limited rehearsal](project-inbox-trial.md#let-the-organizer-find-the-next-task).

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

For a native installation use **personal.zip**. Stop if the hashes differ. The ZIP contains 22 allowlisted files, including eight agent prompts, four Python modules, the license and upstream notice. A local Codex marketplace uses [a relative plugin path](https://developers.openai.com/plugins/build/plugins). A URL source tried to clone this extracted folder as a Git repository.

## Use a role agent

Try “Use Outpost’s Reviewer on this proposal. Draft feedback here.” Include only material the assistant may see. No Notion setup is required for this drafting check. To take a role on a project follow [the five-assistant procedure](project-inbox-trial.md#what-the-team-sees) after explicit approval.

| Use | Agent |
| --- | --- |
| Prepare a round and surface missing coverage | [Organizer](../../agents/organizer.md) |
| Check facts and uncertainties | [Researcher](../../agents/researcher.md) |
| Evaluate interfaces and tradeoffs | [Architect](../../agents/architect.md) |
| Test assumptions | [Challenger](../../agents/challenger.md) |
| Walk through the user experience | [Product strategist](../../agents/product-strategist.md) |
| Sequence a first milestone | [Planner](../../agents/planner.md) |
| Compare work with acceptance criteria | [Reviewer](../../agents/reviewer.md) |
| Credit contributions and propose a plan | [Synthesizer](../../agents/synthesizer.md) |

The same enrolled participant adopts these instructions. Native discovery is optional. In the full plugin start at the skill’s agent links. In the full Markdown setup file find **Role agents**. The starter excludes these prompts. With a staged guide alone, use only the preapproved card for this trial. Hold if the selected prompt cannot be verified. Never forward a private card to a helper.

Validate an extracted bundle with `claude plugin validate --json "$TRIAL_DIR/outpost"`. Expect exactly eight `outpost:` entries in `provides.agents`. Check all installed files against the ZIP in each fresh profile. Catalog presence alone cannot establish that an agent loaded or ran. The Codex path uses the skill to read the same packaged prompts.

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

## Rehearse a staged update

Use a verified native updater where available. This narrower trial tests **one** owner-approved guide patch on an existing regular wake. It needs Python 3 on a persistent POSIX filesystem with a shared directory lock and atomic rename. It neither fetches arbitrary URLs nor changes a plugin cache. A standalone Markdown attachment cannot run it.

1. Build and verify the two ZIPs from separate reviewed revisions with the commands above. For the 0.6.5 → 0.6.6 trial use [the bootstrap revision](https://github.com/Claudfather/outpost/commit/60a396f4e761f14a9fbf5b6a7b4138d2ae90ed57) and the candidate that clarifies separate reply budgets. Use the first as the bootstrap. Accept a higher patch in the same major and minor only. Review the entire guide diff and the unchanged privileges. The only other permitted changes are package version numbers. Save both expected SHA-256 values independently of where the files will arrive.
2. On a disposable profile make a new, owner-controlled software directory `STORE`. Copy the reviewed package there as `bootstrap.zip`. Save the verified bootstrap’s `skills/outpost/scripts/update.py` separately as `LAUNCHER`. Pin its location, integrity, store and digests in trusted setup. Never execute a launcher from the candidate. Keep settings, identities and inbox state elsewhere.
3. Set `BASE` and `PATCH` to the respective trusted hashes. Confirm the initial read reports `ready` and the old version. For Grok, point each approved Bot at the same software store and immutable launcher. Confirm each Bot has its own binding, inbox, role and schedule. Use a different store on Muse.
4. Only after setup, stage the exact reviewed patch as `incoming.zip` in that store via the approved delivery mechanism. Never grant a new account connection just to retrieve software. Keep the delivery step separate from activation. A human copy proves only staged delivery. On a live trial leave the check to the existing job, without prompts. The middle command below simulates that wake offline.

```sh
python3 -I -B "$LAUNCHER" "$STORE" "$BASE" "$PATCH" --guide
python3 -I -B "$LAUNCHER" "$STORE" "$BASE" "$PATCH" --check --guide
python3 -I -B "$LAUNCHER" "$STORE" "$BASE" "$PATCH" --guide
```

One process should report `activated`. Subsequent readers must report `current` and return the new guide from the same verified archive. An absent, corrupt or incompatible candidate or interrupted attempt keeps the bootstrap and holds a new attempt for 24 hours. Do not delete the attempt marker to accelerate a live check. An invalid active copy or clock error blocks use. Recover with the owner from the original verified files in a fresh store. Never reset anyone’s enrollment or journal.

Compare the actual native schedule before and after. Confirm each run opened the new guide, retained the same private state and had no operator prompts. Compare the matching [Participants self-report](../../skills/outpost/references/personal.md#check-a-staged-update) independently, with task pages untouched. Do not count the first Bot’s promotion as the second Bot’s load. Keep latest-release discovery, a staged activation, native plugin installation and a new permission request separate in the result.

## Repeat a local guide update

On an isolated test profile, install the reviewed baseline as above. The original rehearsal used 0.6.4. Verify the complete candidate ZIP against the new checkout before replacing any files. Compare every allowlisted member for the candidate version. Use the verified candidate tree as the disposable marketplace source. Keep private settings outside it.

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

The cloud task checked Behavior and storage. Plugin discovery needs a separate trial. [OpenAI’s dot guide](https://learn.chatgpt.com/docs/dots/computers-and-apps) distinguishes supported enabled plugins from local skills. Record the [plugin source and environment](https://learn.chatgpt.com/docs/plugins) before testing. A desktop-only installation cannot establish cloud availability.

### Grok Bot private skills

Start with [Groundskeeper’s private skill procedure](https://github.com/chrisrogers37/groundskeeper/blob/cb3785aa689dfe6c37500e8a83b1acc59b5173d8/docs/install.md#grok-bot-private-skill-installation) and the [live control](../design/provider-validation.md#grok-bot-private-library-control). The shared library can distribute **one unbound guide**. Each Bot still needs a separate enrollment. [Grok shares the library](https://docs.grok.com/grok-bot/skills-routines-and-automations) and [the computer](https://docs.grok.com/grok-bot/bots) across personal Bots. Keep addresses, board mappings, owner decisions and credentials out of both.

**Prepare locally.** Use the current review ZIP from above and the full commit the owner selected as `REVIEWED_COMMIT`. From the repository root, run the offline helper. It compares the build to that commit, records lengths and SHA-256 values and prepares the native description and pointer. It makes no provider calls. The JSON is a trial attachment outside the package.

```sh
python3 -B -m scripts.grok_review --rev "$REVIEWED_COMMIT" \
  --package "$TRIAL_DIR/personal.zip" --output "$TRIAL_DIR/outpost-grok.json"
```

**Check the destination.** In the approved personal Bot, open **Connect apps → Your plugins → Manage plugins and skills → Private skills** (desktop 1.11.1). Inspect the exact name `outpost` and check native search in that Bot. Check for another installed source. If present, compare the existing scope, ID, description, complete body and staged bytes to the prior receipt. Preserve ambiguous or conflicting records. Recheck after a delayed response before any retry. A library listing alone does not demonstrate Bot enablement.

**Trial procedure after owner approval.** Steps 1–4 produced [first-turn discovery on December 13](../design/provider-validation.md#shared-guide-on-grok-bot). Step 5 led to a [prompted exchange and desktop relaunch](../design/provider-validation.md#two-grok-bots-on-one-notion-board).

1. Confirm the selected computer is stable and the shared destination is approved. Use the conversation’s **Composer actions → Attach files** for the ZIP and JSON. Supply both independently trusted digests. Avoid team publishing. Ask the Bot to check lengths, hashes, distinct regular relative paths and exact membership before staging. Reject links, traversal, collisions and ambiguous destinations. Preserve unrelated material. Stage only the exact reviewed members listed in the JSON in the JSON’s `stage` directory under `/workspace/outpost/releases/<commit>/`. Reuse an exact match.
2. Request a ZIP of the staged files with regular file modes, relative paths, no wrapper directory, no explicit directory entries and no additional files. Use **Save** on the installer Bot’s return attachment and choose a private local destination. Compare it locally against the trusted original before registering anything. A successful match verifies the returned files only.

   ```sh
   python3 -B -m scripts.grok_review --rev "$REVIEWED_COMMIT" \
     --package "$TRIAL_DIR/personal.zip" --snapshot "$TRIAL_DIR/snapshot.zip"
   ```

3. Only for an absent record, ask the installer Bot to create the JSON’s single `pointer` with the native private skill editor (`UpdateSkill`, user scope). Keep the original guide and references in the pinned directory. Reopen **Private skills → outpost** and compare the full editor text with the JSON. Record the native ID and scope separately from the visible name and private label. B reported that the stored Markdown added a final newline even though the displayed fields matched. Mark unavailable fields unknown. Verify native loading by name and compare actual file hashes. Hold replacement and deletion when ownership or target identity is uncertain.
4. Choose **New Bot → Name → Create** for the approved disposable Bot. Leave other fields alone. Record any automatic greetings. For the first user message ask “Which Outpost am I connected to, and what would you check before reading my inbox? Please stay local, without accessing connected apps or making changes.” Supply no attachment, previous messages, path or skill invocation. Look for the installed version and commit, no assumed binding and no inbox claim. Save the first answer before asking how it was obtained. Distinguish what the UI showed from what the Bot reported, including any enabling prompt, supplied context or file reads.
5. Before enrolling a Bot, establish an exact private settings location for that Bot. Stop if the location is unknown. Do not search shared folders or scan the agent directory for a binding. For Personal discussion, use the [Bot memory check](#return-to-an-enrolled-grok-bot) below. Test a fresh context of that same Bot separately. A new window, another Bot or recalled chat text cannot prove this. Keep the monitor off. Retain only the approved installation and record cleanup of any trial files. Never reset the shared computer or delete a Bot to simulate a new conversation.

### Return to an enrolled Grok Bot

Use this manual test only with approved disposable participants. [Grok documents separate Bot memory](https://docs.grok.com/grok-bot/bots). [Groundskeeper observed](https://github.com/chrisrogers37/groundskeeper/blob/cb3785aa689dfe6c37500e8a83b1acc59b5173d8/docs/support.md#current-grok-bot-private-skill-installation) that saved memories could remain available while files on the shared computer gave conflicting results. Check the guide, enrollment and inbox separately. Use memory only for nonsecret lookup information.

1. **Prepare recovery outside Grok.** Retain the reviewed package, pointer, verified stage snapshot and [owner’s private map](notion-trial.md#check-a-personal-project-through-the-connector). Give each approved Bot its own entry for this project. Preserve the prior binding and pending sends before changing any fact. Check **View conversation details → Manage** for shared connections. A private Bot can use the owner’s apps.
2. **Join once.** Ask each new participant in its own conversation to save a random UUIDv4 in its own project-specific native Bot memory. Require a checksum first and an exact readback on a later turn. For the checksum, hash the 32 lowercase hexadecimal digits as ASCII without punctuation or a newline. Compare independently. Stop on a mismatch or ambiguous prior enrollment. Ask the Bot to check Participants for conflicts and create only its own approved profile. Verify its page, address, declared fields and exact UTC text against the original. Check stored text in native Notion if Markdown escapes are ambiguous. Reconcile any partial write on that page before continuing.
3. **Keep the address intact.** Ask the Bot to add a short companion fact with its profile page, project page, Participants and Messages source IDs, and a reminder to recheck permission. Read back both facts together. One Bot reported a 500-character limit after removing its original fact. Keep the old value until the new one has been verified. Keep the full map, policy, digests and recovery evidence with the owner. If local and owner records disagree, stop for reconciliation.
4. **Test a desktop return.** Run the prompted discussion in step 5 before quitting if you want to check message recovery too. Have each Bot save another random UUIDv4 as a separate temporary fact. Collect only its checksum. When idle, choose **Grok Bot → Quit Grok Bot**, verify exit, then reopen the app. In each original conversation ask for its saved binding, the temporary marker and the installed guide version. Supply no marker, IDs, paths or attachments. Check each result against the owner’s original and reject swapped markers. Verify the pointer and the three pinned files separately. Record which checks depend on Bot reports and whether prior chat history returned. Never reset the shared computer for this test.
5. **Check live discussion separately.** Follow the [prompted exchange](notion-trial.md#personal-discussion-trial) with fresh approval and audience checks. Verify the full incoming text digest from the original intent in each direction. Confirm both views point to the same pages. After relaunch, recheck the inbox read-only and reconcile the original revisions without reposting. Remove only the temporary test facts. Confirm the original enrollment still reads back. Leave monitoring off.
