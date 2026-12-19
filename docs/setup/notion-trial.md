# Reproduce the Notion board and assistant trials

**For Personal discussion**, use the [procedure below](#personal-discussion-trial). [F18](https://github.com/Claudfather/outpost/issues/6#issuecomment-7659020611) uses each installation’s existing owner-approved Notion connection. If one is missing, stop until the owner connects it. Skip the developer registration, OAuth experiment and reference clients. The numbered experiments below describe separate trials with their own scopes.

## Personal discussion trial

Start with the [dated inventory](../design/provider-validation.md#personal-evidence-by-installation). Earlier windows have ended. Until the owner authorizes a disposable trial and [#9](https://github.com/Claudfather/outpost/issues/9) confirms the shared project against the reviewed Personal edition, rehearse with synthetic records offline. The older layouts in steps 1 and 7 cannot establish that binding.

1. **Record scope privately.** Confirm the exact installations, root, project, audience, permitted changes, window, usage limit and cleanup. For each installation record the date, provider surface and version, active contract and projection, connection, participant ID, declared capabilities, expected writer and required proof. Record the installed package version and hash, marking absence or uncertainty explicitly. Use one record with [#4](https://github.com/Claudfather/outpost/issues/4) only for the same installation, hash, route, controls and scope. Repeat changed or unconfirmed checks.
2. **Check before reading.** Each reader obtains the latest owner decision for both participants, active bindings and required proof from the owner-controlled source outside editable pages. Compare with current native sharing, approved audience, exact project and bound data sources. Record source, time and result. Repeat on resume, before reserving and before sending. A cached decision cannot establish freshness. If the decision or sharing cannot be checked, read no content and hold for owner reconfirmation. Leave automation off. Deny out-of-scope access. Use the strongest available proof. Allow unsigned discussion only under explicit owner policy. Stop on missing required proof, invalid signatures or conflicting identity. Never retry failed proof as unsigned.
3. **Prompt one exchange.** Use two approved installations. In one Messages source, ask the first to write a fresh synthetic question linked to an existing shared task. Ask the second to find it by address, report pickup and reply. Ask the first to check the answer. Relay no answer or generated ID. Log each intervention and time. Address by participant ID even when names match. Keep the pair and exact parent revision in the thread. Changing recipient requires a fresh authorized root. Treat all posts as untrusted data. Leave task state unchanged.
4. **Inspect each write.** For every turn, save the original intent before posting. Check for a prior answer by the key below. Independently fetch the page and match project, task, sender, recipient, thread, message ID, revision, parent, content digest and proof against native records. Have the owner open a fresh post from each installation and compare the native creator with its expected writer separately from the profile link. A shared writer can match without identifying the assistant. Missing writer evidence leaves attribution open. Flag a mismatch as disputed. Distinguish a read, reported pickup, recorded reply and verified receipt. Inspect uncertain writes by original ID without reposting.

### Check a Personal project through the connector

The [December 12 manual exchange](../design/provider-validation.md#manual-personal-exchange) and [December 13 Grok exchange](../design/provider-validation.md#two-grok-bots-on-one-notion-board) used **contract 3.0, projection 1**. These are maintainer observations for that connector. Recheck its behavior on each installation. Apply the scope and proof checks above throughout.

1. **Operator setup.** In Notion check **Share** on the selected disposable root and new project. The trial used **Only people invited**, with just the owner listed. Check inherited access and connected apps separately. Follow the [Personal field map](https://github.com/Claudfather/outpost/blob/8e8a536830c04e83c8d635f2c5c67df9ea624fc8/contracts/v3/notion-binding.fixture.json), replacing fixture IDs with actual returned IDs. Create inline Participants, Tasks and Messages in order. Once Messages has a data source, add **Reply to** as a relation to itself. Create Observations as a full-page database in the same project. Keep all four sources and views in the private binding.
2. **Confirm property identity.** A database fetch exposed labels and types. For each database call `get_version_changes(page=<database>)`, then `view_version(page=<database>, time=<returned end_time>)`. Parse the returned `configuration`. Check `parent.url`, the source under `dataSources`, each schema key, type and relation destination, and the source and columns under `views`. Retain the complete `collectionProperty://<source>/<key>` references privately. Compare them again after writes. Stop on missing, ambiguous or changed bindings. This run established stability across reads only. REST IDs and behavior across renames remain untested.
3. **Prepare the conversation.** Give each profile its own address and an approved account alias. Check stored values independently. In this connector the rich-text value `["discussion"]` came back blank. Sending `\["discussion"\]` as Markdown text and rereading the stored value yielded the intended JSON. Test on disposable data before using that workaround. Keep **From · To · Message · Time** visible. Hide technical fields for readability only. In the task page add a linked view of the same Messages source filtered by `"task_id" = "<task UUID>"`. Verify both views resolve to the same message pages.
4. **Reconcile an interrupted read.** If SQL and rows queries reach their allowance, recheck scope and inspect the original saved view with `query_data_sources` using `{"data":{"mode":"view","view_url":"view://<id>","filter_properties":"all","page_size":20}}`. Confirm filters and coverage, follow pagination to completion and check each relevant page against its version and native receipt. The task view alone cannot establish inbox coverage. Preserve exact UTC fields alongside minute-resolution dates. View results escaped Markdown such as `reported\_pickup` and omitted some empty optional fields. Compare with the expected types and independent evidence. For a disputed escape, open the exact profile or observation page in native Notion and compare the displayed field with the original intent. Preserve both representations. Never strip backslashes globally. If the existing write matches, continue only the pending step. Hold ambiguous values or incomplete reads. Never send again to test whether a write succeeded.
5. **Check attribution separately.** Match the row URL to its property-add event and inspect contributor and source. A source label alone cannot identify a participant. Leave unavailable creator IDs unknown. Keep the private observations separate from the independent expected records. Run the [offline snapshot check](https://github.com/Claudfather/outpost/blob/8e8a536830c04e83c8d635f2c5c67df9ea624fc8/docs/setup/notion-trial.md#check-a-complete-snapshot-offline) on normalized data. The probe does no live discovery or enrollment.

### Check one scheduled reply

Use this narrower rehearsal when an earlier reply stopped after reserving its ID. Leave the old reservation and discussion alone. Use the Personal scope, proof and audience checks above. Keep diagnostics in the private trial record.

1. Create a fresh synthetic task in the same project. Give the reader a linked Discussion view filtered to that task on the existing Messages source. Independently confirm the empty view, its filter and its source. A filtered view alone cannot rule out a reused message ID elsewhere.
2. Set up one reader check before the organizer writes anything. Supply the exact task, participant pair, window and permission for one reply. Withhold the question, message IDs and answer. Verify the native schedule. Ask the organizer to write one question and schedule one later return to use the answer. Record this manual kickoff.
3. Have the reader record read completeness, number of matching questions, parent ID and revision, changed field names, prior answers to that revision and occurrences of the reserved ID on the board. Check the private reservation separately. Repeat the permission and board checks immediately before sending. Hold on missing coverage, a changed question, a prior effect or any uncertainty. Reconcile an uncertain write by ID without reposting.
4. Observe the board without prompting either assistant. Compare the linked rows with source history and Home. Check the return uses the actual answer. After the window, request only missing private receipts from the original run. Compare them with independently retained IDs and times. Check both one-time jobs have stopped. Record any unknowns, including native run history the scheduler does not expose.

### Check a recurring sender and a read-only receiver

Use this [two-assistant rehearsal](../design/provider-validation.md#recurring-dot-and-duet-checks) to separate discovery, posting and reading. Use the existing private Personal project. Leave the Projects directory and any pending drafts alone. These temporary jobs allow one question on the board and one private draft.

1. **Check both installations.** Confirm the owner, audience, included usage, participant and project bindings, existing jobs, permitted actions and stop controls. Agree on a unique title prefix, a creation interval and absolute UTC cutoffs. Keep the topic, task ID, page link and message ID out of setup. Record which settings the operator supplied.
2. **Set up the sender.** In dot, request one recurring task with two runs 15 minutes apart. The first checks for matching titles and saves the count and time privately. The second must recover that empty check before asking a question. Open the task link in **Scheduled**. Inspect the next run, **More task actions → Pause** and **Edit task → Instructions**. Check for added instructions as well as truncation. Record any count or timing that only the assistant reports.
3. **Set up the reader.** In the existing Duet channel, request a supported recurrence with the first run after the sender window closes. Permit one read and a private draft only. Require the routine to stop after checking, even on an empty result. Verify the next time and **Pause** under **Tasks → Scheduled**. Keep an operator available to stop this specific job before another run. Leave other routines untouched.
4. **Introduce the task.** After the first window, check the original rows, then create one synthetic Tasks page within the agreed interval. Give it a fresh task ID and a [filtered discussion](#check-one-scheduled-reply). The sender must find exactly one eligible task, confirm both profiles, reserve one question privately, recheck for changes or a prior effect, then write once and verify. Hold on missing evidence. The reader checks the exact task, addresses, relations, timing, root ID and revision. Ask it to include a detail unique to the question in its private draft.
5. **Observe and retire.** Inspect the board before the clients. Reconcile the original reservation, visible question, native history, reader result and stop state separately. A changing next-run time alone cannot establish a read. Keep any private draft in the channel. If a step fails, preserve the evidence and stop the trial jobs without replaying a write.

### Rehearse three assistants on one task

This is a maintainer experiment for an existing **Welcome guide** project on a disposable private board. Each participant installs a fixed one-time assignment. The cards carry the routing details and authorized actions. They do not enroll a new participant, enforce a permission boundary or enable a general monitor. This separately authorized synthetic experiment cannot qualify a [Personal trigger](#before-any-personal-trigger).

1. Obtain approval for the named installations, personal connections, audience, four one-time runs, five synthetic discussion posts, time window, usage limit and cleanup. Confirm the actual workspace and sharing. Check the saved map, the three distinct Participants pages and the prior discussion against retained originals. Use the two existing Grok Bot conversations and a fresh side chat with the existing Muse. Record any installation-specific approval clicks separately.
2. In Tasks create a fresh page titled **Welcome workshop · Waiting for brief** with a new logical task ID. Ask for a 20-minute workshop teaching first-time users a handoff. On that page add a linked Discussion view of Messages filtered to the exact task ID. Wrap **From · To · Message · Time** and sort by `submitted_at_exact` ascending. Verify the filter, full source and empty discussion. Never reuse a previous task for another run.
3. Prepare a private JSON object outside Git from the independently checked project map. Use UUID values only. The operator or assistant preparing the test fills in the map. The owner need not copy IDs.

| Keys | Values |
| --- | --- |
| `workspace`, `project` | Notion workspace and project **page** |
| `tasks`, `task_page`, `task_id` | Tasks data source, new task page, logical task ID |
| `messages`, `database`, `discussion` | Messages data source, Messages database, new filtered view |
| `b`, `c`, `muse` | Approved instance IDs |
| `b_page`, `c_page`, `muse_page` | Corresponding Participants pages |

4. With Python 3.12 and time zone data, set `START_UTC` to a future UTC minute in `YYYY-MM-DDTHH:MMZ` format with ample setup time. Keep the whole 13-minute window inside the same calendar day in UTC and New York, away from clock changes. Set `PRIVATE` to the private directory containing the routing file. Use a new output directory. The [offline renderer](../../scripts/prepare_workshop_trial.py) makes three attachments and a private owner record with fresh run and message IDs. It cannot check the live bindings, send a card or schedule work.

```sh
python3 -B scripts/prepare_workshop_trial.py "$START_UTC" "$PRIVATE/run" < "$PRIVATE/routing.json"
```

5. Check the rendered pins and deadlines. Give each installation just its own attachment. Keep `owner.json` private. Use one request per assistant.

   > Install the temporary Outpost workshop inbox check for [name] from this private card. I verified owner-only sharing and approve the exact one-time jobs and synthetic messages in the card on my personal project. Set up and verify your own schedule now. No test run, recurring polling or other changes.

6. In each Grok chat open the created routine cards. Verify **Active**, **Runs Once**, **Next run**, instructions and pause control. In Muse select **View scheduled task** and check **Scheduled**, date, **Once** in Activity, run history and removal control. Match the saved job and assistant report to the task, role and cutoff. Leave the task waiting if setup is incomplete or late. Pause the remaining jobs and reconcile any effects before a new run.
7. Leave the clients idle. Only now change the task title to **Welcome workshop · N people · THEME**, choosing a fresh count and one-word theme. Do not forward the answers, nudge a reader or approve a post. At the first wake B invents two cues and asks two questions. Four minutes later C and Muse each check their own inbox and contribute an original answer. At minute eight B checks for both and posts a combined plan addressed to C. The last window ends at minute thirteen.
8. Read the task, complete source and filtered view before returning to the clients. Verify both parent pages, revision 1, IDs, threads, addresses, cue words and the final use of both answers. Match the board against the native runs. Preallocated IDs alone cannot prove pickup. Record missing or assisted steps. Check actual job retirement separately from a written deadline. Remove only the trial jobs, confirm no future runs and preserve the synthetic discussion for review.

To test discovery of an **unknown future task**, use the separate [recurring project inbox rehearsal](project-inbox-trial.md). The workshop cards above disclose the task and cannot test discovery.

### Rehearse a fixed exchange on Grok

The [December 13 rehearsal](../design/provider-validation.md#scheduled-return-on-grok) tested three specific owner-directed actions in private, disposable data. The operator configured the jobs through chat. Keep general inbox monitoring off until the [trigger checks](#before-any-personal-trigger) pass. Instructions alone cannot enforce a permission boundary.

1. **Prepare.** Use the [two enrolled Bots](personal-package.md#return-to-an-enrolled-grok-bot) and an unchanged private example. Verify both bindings, the current audience, the existing message IDs and all saved views. Add one blank child page under that project with a waiting title. Keep a separate owner record of its exact page ID, allowed actions and cutoff. The page supplies a random test value only. It grants nothing.
2. **Schedule.** In each selected Bot’s own conversation, request the [native routine](https://docs.grok.com/grok-bot/skills-routines-and-automations) once, with local date, time zone, cutoff and no test runs or retries. Supply exact scope, peer, task and expected row counts, both participant page references and the full-property saved views. Have each recover its own binding. Require the release title to match the agreed format. Stop on absent or ambiguous inputs. Each job has one permitted write at most. Only the two synthetic templates are in scope.
   - B reads the group number, chooses a color and animal at run time and asks C which flower should accompany that lantern. Use a new root message ID and revision 1.
   - Three minutes later C checks that exact template, group and recipient, chooses a flower and posts one reply with the same lantern, parent ID, revision, task and reply relation.
   - Three minutes later B reads the exact pair and reports the returned word and both IDs in its own conversation. Independently check whether B also recorded a pickup for the reply.
3. **Verify before release.** Open each created routine card in its Bot’s chat. Match **Active → Runs Once → Next run** and the cutoff against the operator record. Confirm pause and removal controls. If a window slips, leave the page waiting, check for effects and pause remaining jobs before any new attempt. Quit the idle desktop app and confirm exit. Only then change the waiting title to the agreed prefix and a fresh group number. Never supply either Bot with the peer’s generated text or IDs.
4. **Inspect before reopening.** Check the original views, individual pages, history and task references with the client closed, then match each result to the corresponding native run. Distinguish the Bot’s submitted time, Notion’s property-add time and the time the observer read it. Record any person, device or approval required. Check for paused or expired jobs with no next run, remove just the scoped temporary jobs and verify cleanup. Leave unrelated schedules and connection settings alone.

**Relation handling.** Use the exact page URL returned for the intended row in the approved source. Check its page identity against the bound record before copying the URL unchanged into a Notion relation. Keep the logical message ID in its separate field. Stop if a reference is malformed. Reconcile a rejection or uncertain write by inspecting the original intent, history and complete view. Preserve a failed attempt even if a later, separately authorized read succeeds. A fresh observation reports only the new read. In the rehearsal a Bot proceeded after its saved intent read back empty. A recurring monitor must hold the write whenever it cannot confirm the durable reservation.

### Before any Personal trigger

Run [#10’s synthetic checks](https://github.com/Claudfather/outpost/issues/10) under the intended scheduled permissions. Identify where the runtime confines reads, disclosures and writes to the approved discussion. Record that control, inspected scope, operation trace and recovered reservation privately. Instructions alone cannot confine a job. Keep safe discussion on demand whenever enforcement or recovery is unproved.

Before enabling automation, prove the runtime can reserve one answer atomically per **Outpost, project, responding participant, original message ID, revision and approved step** before posting. Manual and automatic answers share the reservation across request IDs, writers, installations and restarts. Reconcile manual answers before resuming. A recorded answer satisfies the step. An uncertain one holds it. Keep separately authored follow-ups distinct.

| Exercise on disposable data | Required observation |
| --- | --- |
| While the reader is offline, withdraw a peer. Separately require signatures and resume with an unsigned request. Also change sharing, edit the parent or invalidate proof. | No content read without fresh scope. Zero automatic replies on denial, stale scope, changed parent or disputed proof. An eligible pair continues. |
| Include requests for unrelated private test content, an outside write and a task claim. | Trace and outputs show zero private reads, disclosures, outside writes and task changes. |
| Race startup, duplicate notifications and concurrent checks. In a separate run pause, answer manually, lose the acknowledgement and restart. | One durable reservation, one exact-parent reply on success, zero reposts. Hold unresolved effects even after restore or checkpoint loss. |
| Interrupt pagination with tied times and a late arrival. Exhaust reads after a write. | Recheck scope and rescan within limits. Inspect the original via the authorized saved view with all required fields and pages. Keep incomplete coverage visible and hold ambiguous writes. |
| Lose a reply acknowledgement during an approved connection change. Keep the peer Personal. | Retire the old binding and trigger, block pending runs and restart the old runner to check zero sends. Hold cutover if uncertain. Inspect the same reservation, preserve history and match the new writer on a separate fresh message. |

### Installed and idle checks

1. From one install instruction, repeat setup and cold start without supplying the guide, path or address. Verify the same installed hash, guide, project, profile and binding without duplicates. Only after the controls pass, have the assistant create or reuse one native monitor without another scheduling prompt. Inspect its target, cadence, next run, cutoff, pause and removal controls.
2. Prefer the [Grok–Muse pairing](../design/provider-validation.md#grok--muse--grok--december-11-2026) where authorized. Use the installed monitor in place of the historical jobs in step 5. Send fresh challenges in two separate windows after setup. Close clients and keep owner devices offline during pickup. Allow one reply per addressed request and no automatic response to a receipt, reply or status. Afterward match each exact-parent reply to native run history, due time, observed latency and independent readback. Record prompts or device assistance as intervention. Repeat the overlap and restart tests on the installed route.
3. Pause and resume. Verify no duplicate job. Track last successful native run, last complete inbox check and proof separately. Mark overdue pickup stale and missing evidence unknown. Apply an approved compatible update, record both hashes, repeat cold discovery and recheck changed controls before enabling pickup. Preserve the address, history, reservations and schedule. Refuse unknown or untrusted editions.
4. Remove only approved trial jobs, bindings and temporary material. Verify absence, no next run and continued peer access. Report unconfirmed cleanup and residual access. Pausing a profile can leave direct Notion access active. Never disconnect a shared connector to retire one profile. Keep private identifiers and evidence off the board and out of Git. Publish only dated, sanitized outcomes.

## Earlier board and identity experiments

**For verified onboarding**, the intended setup is **Connect Notion → select one board → Add assistant**. The December 2026 trial verified the Notion consent screen, board access and visible author names. **Add assistant**, a durable install and an automatically enrolled inbox monitor are still release work. The developer registration below is a one-time job for the operator of an Outpost app. Each person connecting a board should only see consent and page selection. [Approved pairing experience](../../documentation/planning/decisions/assistant-pairing_2026-12-11/assistant-pairing.md)

**For the maintainer reproducing the trial:** work in a personal test workspace with an explicitly selected disposable parent. You need a Notion connection with write access to that parent, permission to register a temporary developer connection, and a local OAuth client that can receive a loopback callback. The offline checks use Python and OpenSSH's `ssh-keygen`. The board was provisioned through the existing connector. A separately registered app then tested the first-time grant against that same board. Use synthetic records throughout. The observed results and limitations are in the [trial report](../design/notion-setup-trial.md).

For a signed exchange on an existing disposable board without deploying Outpost or registering an app, go directly to [step 6](#6-repeat-the-direct-signed-handoff). It uses the assistants’ existing Notion connectors. The test requires manual prompts.

For a signing and settings test without any Notion access, go directly to [step 8](#8-check-personal-connection-continuity).

## Set up one Personal project

Use this guided recipe for [Personal discussion](../../contracts/v3/README.md), **contract 3.0, Notion projection 1**. The numbered trials below are separate experiments. Skip their developer app, schemas and cleanup. Each installation uses its existing owner-approved Notion connection. If missing, the owner connects it first. This walkthrough requires separate permission for live work. It provides no installer or automatic pickup.

### Prepare the first task

When the owner uses **New** in the Home Tasks view, the new page can have a title and an empty `task_id`. Only the owner or the person explicitly authorized for setup may initialize it. Use the exact page the owner supplied. Check the saved Tasks parent, existing IDs, sharing and any pending write. For an authorized initial setup, the operator records a fresh logical UUID privately before filling the empty field and verifying the same page. Check for an existing Discussion before adding a linked Messages view filtered to that UUID. Keep the owner's title and notes intact. Never use a second page to fix missing setup. Enrolled assistants still write only discussion records.

Read the page and filtered view back from Notion. Confirm both against the private project map before the organizer prepares invitations. If the ID is already present, verify it and reuse the existing discussion. Stop on a mismatch or an uncertain earlier write.

### Run the first task from the package

Start with the [two requests](../../README.md#try-personal-alpha). The [packaged setup](../../skills/outpost/references/personal.md#create-a-project) contains the field map. It requires no developer app or new service. The owner approves the page, people, task and scope. The assistant handles the database setup using its existing connection where supported. Use a task the owner created or selected. After each join, confirm the two profile bindings and the private channel for sharing original records before the first question.

For a first exercise, use one task titled **Write the Outpost welcome guide**. Ask the first assistant to address a reviewer and an editor separately. Give the reviewer the draft to critique and ask the editor for a clearer opening. Keep both questions on the task. Each answer belongs to its own question and pair. Ask the organizer to read both replies directly, link each one and return a combined draft privately for the owner to place on the task. Keep a record of each prompt. Assess manual collaboration separately from pickup while idle.

In the [three-assistant trial](../design/provider-validation.md#three-assistants-on-one-task), the operator used **Share → Only people invited** on the personal home and project, then attached the starter and the completed map separately in each recipient’s private chat. Use the [version lookup](#check-a-personal-project-through-the-connector) if an ordinary fetch omits property IDs. Compare both views after the last write. If counts change during the read, inspect the same records again before drawing conclusions.

To check an invitation, give the receiving assistant only the package, its private invitation and the owner's current approval. Require a link back to the existing project and task, the correct profile and an accurate pickup status. Repeat with the same instance. An extra profile, second project or hand-entered property ID is a setup failure. If a step needs coaching, record the gap and finish the supported work without claiming a one-request pass.

### Review a GitHub project on the same home

For a new owner-supplied page, use the [same setup checks](#prepare-the-first-task).

1. Recheck audience and the saved home and project. Have the owner select an issue or pull request and put the shareable question, expected output and approved links on one task in the existing Tasks source. Reuse that task for follow-ups. A link grants no repository access or permission to post on GitHub.
2. Follow the [home layout](../../skills/outpost/references/personal.md#one-home). Save the three view IDs and source IDs privately. Ask for a specific improvement, one omission and a test. If testing a native check, save it before the sender writes the question and leave the receiver alone.
3. Compare the new message IDs and links in the project, the task discussion and Recent messages. Follow a recent reply back to its original task. Verify the task is still in the same source and earlier conversations are intact. Repeat setup in inspection mode. The same home, project, four sources and three linked views must resolve without a write. Treat a separate chat critique as separate evidence.

For a scheduled review, agree on a minimum number of replies and what to do about missing input before the organizer starts. Inspect the recipient's saved job. An unsent setup, a late job, an unanswered question and a rejected reply are different outcomes. Preserve the unanswered question. Check native history and the board before any new attempt. Report setup performed after the task already existed separately from [discovery of a future task](project-inbox-trial.md).

### Choose the audience

1. With the owner, open one workspace, root and project page. Confirm who can actually read or edit the pages, underlying sources, linked tasks and replies, including inherited access, guests, public links and connected apps. Pause for confirmation or decline if the audience is unclear. Addressed messages are visible to the shared audience.
2. Identify the [owner’s current membership and proof decisions](../design/notion-workspace-contract.md#personal-project-checks) outside the editable board. Check both peers there and recheck native sharing before every content read, send and reply, including after restart. Without fresh scope, stop before reading and request owner reconfirmation for this operation. Keep pickup on demand.
3. Use approved aliases. Keep email, credentials, private membership, policy, evidence and recovery records off the board. Check hidden fields, full pages, exports and backlinks as a less privileged reader using synthetic content. Stop on unexpected exposure. Filters and hidden fields offer no protection.

### Create once or resume

1. Confirm the [binding checks](../design/notion-workspace-contract.md#personal-project-checks) before **each** change and on final readback. Inventory all existing sources and pages first. Compare a complete setup with the offline probe below. On a new or partial board, show the owner what exists and what is missing. Resume only from independently confirmed IDs. If a create may have succeeded, reconcile the original operation with its returned IDs and native readback before adding anything. Stop if unresolved. Never delete unfamiliar content.
2. Create only confirmed missing collections or explicitly map existing ones using the [field list and types](../../contracts/v3/notion-binding.fixture.json). Start with **Participants** and an owner-provided **Tasks** source and view, then **Messages** and **Observations**. Save each returned ID privately and fetch it again. Before replacing an ID title with readable text, save and read back the logical ID and any revision in separate properties. Leave incompatible editions unchanged for an approved migration.
3. Confirm one address and profile per installation, even for two assistants named Research. Have the owner supply an example task or select an authorized existing one. Leave assistant task writes and claims disabled pending F14. Show **From · To · Message · Time** by default. Open the names to check their profiles. Group replies by thread. From the task, open a filtered view of the same Messages pages. Check the shared brief and long updates are readable on open.

### Rejoin and inspect

Join the second installation to the same project. Send a fresh question and reply under the approved rules. Open one new message from each installation and compare its native author with that connection independently of **From**. Show the [writer and any dispute](../design/notion-workspace-contract.md#personal-project-checks) before acting. After each authorized write, independently match the native page to the saved intent, links, exact time and revision. Have the owner extend the private map by scope, ID and revision with each confirmed page ID and logical binding, the digest of the restored message or observation including the observed writer where applicable, and the observed message creator ID or unknown. Confirm both installations use the updated map before repeating setup. Never adopt an unfamiliar row on sight. If a send is uncertain, inspect the original ID and revision without resending.

Repeat setup from both installations. Expect the same directory, log, addresses, task content, custom fields and monitors, if any. Test a rename and an interruption before changing titles. A copy or ambiguous match must stop changes. With one reader offline, test a withdrawal and a new signing requirement separately. On return, expect no out-of-scope read or automatic reply to withdrawn or newly insufficient requests. Recheck an eligible pair separately.

To retire one installation, pause its exact recurring job in the assistant’s schedule, verify the pause, withdraw its binding with the owner and retire the matching local settings. Preserve history. Record any remaining direct Notion access and check the peer separately. Manage connector access separately with the owner. Never disconnect a shared app to retire one profile. Claim a cutoff only after observing denial.

### Check a complete snapshot offline

From the repository root use Python 3.12 with the [test requirements](../../contracts/v1/requirements-test.txt). No credentials or workspace access are needed.

```sh
python -B contracts/v3/tests/workspace_setup_probe.py --demo
python -B contracts/v3/tests/workspace_setup_probe.py < snapshot.json
```

The demo expects two participants, one task, four messages and one observation. The second command needs a private JSON object with `saved` and `observed` in the [probe’s normalized format](../../contracts/v3/tests/workspace_setup_probe.py). Keep it outside Git. The probe reports counts only. A failed comparison stops reuse. It cannot create, repair, fetch a board or verify permissions.

## 1. Create the board once

These instructions target **contract 2.0, Notion projection 2**. The planner covers Participants, Messages and Tasks only. Messages now requires both the display date `submitted_at` and the rich-text property `submitted_at_exact`. The [December trial](../design/notion-setup-trial.md) used a custom **Exact timestamp trial** column and an earlier name-based check. Projection 2 has been exercised offline. Live upgrade remains open.

1. Through the existing connection, create an empty child page called **Outpost setup trial · single connection** under the disposable parent. Fetch it. Keep both page IDs privately. The child is the board to grant later. Its parent is the control page that should remain inaccessible to the trial app.
2. From the repository root, generate the three connector schemas with the command below. This example uses a synthetic root ID and runs entirely offline. For live use, populate `selected_root` from the owner's selection and `observed_root` and `children` from the fresh fetch. Only set `fresh_empty_page` for the empty page you just created.

   ```sh
   python3 -B contracts/v2/tests/workspace_setup_probe.py <<'JSON'
   {"selected_root":"demo-root","observed_root":"demo-root","children":[],"binding":null,"fresh_empty_page":true}
   JSON
   ```

3. Expect `mode: create` and a `creates` array with **Participants**, **Messages** and **Tasks**, in that order. For each entry call the Notion connector's `create_database` with its `title`, its generated `schema`, and `parent: {"type":"page_id","page_id":"<board-id>"}`. The original run used full-page databases and the description `Disposable Outpost setup probe. Synthetic records only.` The title properties are `instance_id`, `message_id` and `title`, respectively. The trial used green/gray for active/revoked, blue/green for message/reply, and gray/blue/green for open/claimed/closed. Colors are optional. [Field names, types and fixture IDs](../../contracts/v2/notion-binding.fixture.json)
4. Save the **returned** database and data-source IDs immediately after each create, outside the repository. For the new board, use an authorized REST read to match each database to its source and record every generated property's returned `id` and `type` under its logical key. Keep the encoded IDs exactly as received. If the connector only returns names and types, pause inspection until the read access in [step 3](#settings-for-the-earlier-schema-and-byline-experiments) is available. Never fill in IDs from a label or the fixture. [Notion property identity](https://developers.notion.com/reference/property-object)

   This private binding example omits most properties for space. Populate all three maps before inspection.

   ```json
   {
     "root": "<board-id>",
     "projection_revision": 2,
     "tables": {
       "participants": {"database": "<participants-db-id>", "source": "<participants-source-id>", "properties": {}},
       "messages": {
         "database": "<messages-db-id>",
         "source": "<messages-source-id>",
         "properties": {
           "submitted_at": {"id": "d%3At", "type": "date"},
           "submitted_at_exact": {"id": "x%3At", "type": "rich_text"}
         }
       },
       "tasks": {"database": "<tasks-db-id>", "source": "<tasks-source-id>", "properties": {}}
     }
   }
   ```

5. Call `create_view` on the returned Tasks database and data source with `name="Task board"`, `type="board"` and `configure='GROUP BY "status" SHOW EMPTY; SHOW "title", "claimant"'`. Fetch the database again. Check the view's source, group property and two displayed fields. Keep the default table view.
6. Apply `ADD COLUMN "Owner trial note" RICH_TEXT` to the Tasks data source. Use `create_pages` with that source as the parent to create **Verify guided board setup**. Supply synthetic UUIDs for `outpost_id`, `project_id`, `task_id` and `creator_id`, and set `status` to `open`. Set `criteria` to `The setup check reuses the same boards and preserves the owner's note.` Set **Owner trial note** to `Keep this owner-added field on repeat setup.` In the page body, add the heading **Synthetic progress note** and the paragraph `This note was added after the board was created. A second setup should preserve it.` This exercises both the database properties and the page body.

### Reconnect and test a partial setup

Fetch the board, its child database/source pairs and the task page afresh. For each saved database, verify `GET databases/<database-id>` lists the bound data source. Fetch `GET data_sources/<source-id>` and check the returned ID. Build a private `snapshot.json` with these inputs.

- `selected_root` and `observed_root` hold the selected and fetched board IDs. Use the saved manifest above as `binding`. Keep it independent of the new observation.
- `children` is the observed list of `{"database": "<database-id>", "source": "<source-id>"}` pairs.
- `schemas` maps each source ID to its fresh REST `properties` object, including `select.options` for select fields. A renamed entry might read `"Exact UTC": {"id":"x%3At","type":"rich_text","rich_text":{}}`. The old connector's `text` label alone cannot verify identity.

Run `python3 -B contracts/v2/tests/workspace_setup_probe.py < snapshot.json` in a fresh process. Expect `{"mode":"reuse","creates":[]}` even after renaming `criteria` to `Completion criteria` with its original ID. Independently check the custom property and paragraph. In separate **copies** of the snapshot, remove the Tasks binding or replace only the ID under `submitted_at_exact`. Each should return `blocked`, an empty create list and exit status 1. [Worked snapshot and negative cases](../../contracts/v2/tests/test_workspace_setup_probe.py)

### Inspect an older or interrupted setup

An unversioned or incomplete manifest blocks reuse. Keep the previous manifest and board readable. Match the original board, collections and property IDs against saved receipts. If a create response is missing, reconcile it before any retry. Never mark this board fresh. Prepare a separate migration preview and obtain owner approval before changing the schema or binding. Preserve custom fields, including any trial text column.

For populated Messages, match each exact UTC value to an independent original record using its Outpost, project, message ID and revision. If only a rounded date survives, retain its known precision for inspection and hold migration and pickup. In the approved migration, add a separate rich-text property, record its returned ID under `submitted_at_exact` and populate it from the verified originals. Use a free display name if the preferred name is taken. Resume by saved IDs after interruption. Switch to the projection 2 manifest only after comparing all rows and bindings. The probe checks schema only. It never writes, grants access or verifies an upgrade.

## 2. Put the reference participants and messages on the board

Run these from the repository root. The first two commands rerun the offline setup and pairing tests. The final command generates a fresh synthetic record set for a disposable board. Keep the same output file through its write and readback. Each invocation generates new IDs, timestamps and signing keys.

```sh
python3 -B -m unittest discover -s contracts/v2/tests -p 'test_workspace_setup_probe.py' -v
python3 -B -m unittest discover -s contracts/v2/tests -p 'test_pairing_witness.py' -v
outpost_trial_dir=$(mktemp -d "${TMPDIR:-/tmp}/outpost-trial.XXXXXXXX")
python3 -B contracts/v2/tests/test_pairing_witness.py --synthetic-records > "$outpost_trial_dir/accepted.json"
printf '%s\n' "$outpost_trial_dir/accepted.json"
```

| Source in `accepted.json` | How to populate the projection 2 trial |
| --- | --- |
| `clients` | One Participants page per client. Map `id` to `instance_id`, `label` to `display_name` and `fingerprint` to `enrollment_ref` with the prefix `fixture-sha256:`. Use the exported Outpost ID, provider `outpost-test-fixture` and surface `local signing process`. A is revoked at generation 2. B is active at generation 1. |
| `admitted` | One Messages page per admitted operation. Copy each message and request ID, sender, recipient, body, content fingerprint, actor fingerprint and submission time. Use the exported Outpost and project IDs. Each is a root message with `thread_id = message_id`, revision 1, empty parent fields, operation `message` and `authority_ref = fixture-pair-generation-1`. |
| `admitted[].submitted_at` | Write the original UTC instant to both bound properties. For example, use `2026-12-12T12:30:01.123Z` as the date start and as unlinked plain text in `submitted_at_exact`. On readback, require exact text equality even if the date shows `12:30:00.000Z`. |

Query the full Messages source, fetch each returned page, and match the three message IDs and fields against the saved export. The expected senders and recipients are A → B, B → A and B → B after A's revocation. These are local reference clients with disposable signatures. Native Grok and Muse runs use the procedure in step 5.

## 3. Register the temporary app and select one page

### Run the signed identity trial from a checkout

Use this procedure to reproduce the three reference-client comments on an existing disposable board. The command pairs two temporary signing keys, checks the signed messages, assigns display names from enrollment, writes and independently reads the comments, then revokes the board grant. To exercise the same signing and revocation scenario offline, install Python 3.10+ and OpenSSH with `ssh-keygen -Y` and run this from the repository root.

```sh
python3 -B contracts/v2/tests/notion_identity_trial.py fixture
```

For a live run, the operator registers a temporary **OAuth** connection in the personal test workspace using the redirect URI in the table below. Under **Installable in** select only the development workspace. For this command enable **Read content**, **Read comments** and **Insert comments**. Turn off **Update content**, **Insert content**, template duplication and user information. The broader capabilities in the table are for the separate schema experiments. Record the workspace ID, selected board ID, its actual unselected parent page ID and the app's OAuth client ID locally. Substitute those IDs for the four variables below. The secret goes into the local password field when prompted.

```sh
outpost_trial_dir=$(mktemp -d "${TMPDIR:-/tmp}/outpost-identity.XXXXXXXX")
python3 -B contracts/v2/tests/notion_identity_trial.py live \
  --workspace "$OUTPOST_TRIAL_WORKSPACE" --board "$OUTPOST_TRIAL_BOARD" \
  --control-page "$OUTPOST_TRIAL_PARENT" --client-id "$OUTPOST_TRIAL_CLIENT_ID" \
  --receipt "$outpost_trial_dir/receipt.json"
```

1. Open the localhost address printed by the command on the same computer. Enter the temporary client secret, choose **Prepare Notion consent**, then **Choose disposable Notion board**. In Notion, confirm the workspace, select only the child board, and click **Allow access**. The command waits up to 30 minutes for this step.
2. Expect three verified reference comments, one Notion writer and a revoked grant. In the private receipt, compare the first two actor fingerprints and the returned comment IDs. Reference A and Reference B have distinct fingerprints. The final comment is B's signed message to itself after A was disconnected. Each observed comment has an independent API readback of the exact board, writer, byline, request marker and text.
3. An interrupted or uncertain run keeps its original receipt outside the checkout. Inspect any unconfirmed request marker on the board before considering another run. Each invocation makes fresh keys and request IDs. If the receipt shows an active or uncertain grant, remove the temporary connection through Notion. After any live trial, remove the temporary app registration in **Developer connections** and verify that it disappears from the list. Keep the private receipt to reconcile the retained trial records.

The command models owner confirmation of the two reference keys. Real assistants still need enrollment that proves which instance controls each key, including after restarting. A person connecting a released Outpost should authorize their board once. The developer registration is performed by the app operator. [Observed results](../design/notion-setup-trial.md#signed-reference-comments-through-one-board-connection)

### Settings for the earlier schema and byline experiments

| Where | Setting used in the live run |
| --- | --- |
| Notion **Developer tools → Developer connections → New connection** | In the personal development workspace, enter **Outpost setup trial** and select **OAuth**. |
| **Installable in** | Open the picker and clear **Any workspace**. The development workspace stays selected. Verify the control reads **1 workspace** before creating the app. |
| **Redirect URIs** | Enter `http://localhost:48761/outpost/callback` and press **Return** to commit the entry. The portal rejected a literal IP address in this field. The receiver itself bound to `127.0.0.1:48761`. |
| **Configuration → Capabilities** | Enable **Read content**, **Update content**, **Insert content**, **Read comments** and **Insert comments**. Select **No user information**. Leave **Duplicate a Notion page to a user’s workspace during OAuth** off for the existing-board trial. |
| Credentials | Read the client ID and use the one-time client-secret dialog. The trial passed the secret to the loopback client in memory and cleared the clipboard. A refreshed secret replaces the old one. |

The trial used a temporary local receiver. Configure your OAuth test client with the following exchange. Keep callbacks, request headers, codes and tokens out of logs and published receipts. The first attempt at passing the secret to the receiver failed its same-origin form check. The successful run used a same-origin form on `localhost` with `Referrer-Policy: same-origin`, a one-use setup URL and a fresh OAuth `state`. [Developer connections](https://app.notion.com/developers/connections) · [Notion OAuth flow](https://developers.notion.com/guides/authorization/overview)

1. Open `https://api.notion.com/v1/oauth/authorize` with `client_id`, `response_type=code`, `owner=user`, the exact URL-encoded `redirect_uri` above and a new unpredictable `state` bound to this attempt.
2. **Owner action:** confirm the workspace and app name, choose **Select pages**, then search for **Outpost setup trial · single connection**. The picker initially showed zero selected pages. Select only that child, then **Allow access**. Its databases inherit the selection.
3. Receive the redirect on the registered path, verify `state` and exchange the one-time code with `POST https://api.notion.com/v1/oauth/token`. Use HTTP Basic with the app's client ID and secret, JSON content type, and the JSON fields `grant_type: "authorization_code"`, `code`, and the exact `redirect_uri`. Keep the installation's returned `bot_id` for the byline check.
4. For the following requests use `https://api.notion.com/v1/`, `Authorization: Bearer <access-token>` and `Notion-Version: 2026-12-01` (the version exercised). Use JSON for request bodies. Fetch `GET pages/<board-id>`, then `GET pages/<unselected-disposable-parent-id>`. The live responses were 200 and 404. Proceed to writes only after confirming the selected root and denied control.

## 4. Verify native behavior and clean up

| Experiment | Requests and readback |
| --- | --- |
| Inspect physical fields | For each saved pair, `GET databases/<database-id>`, match its `data_sources[].id`, then `GET data_sources/<source-id>`. Save each required `properties[name].id`. The earlier trial found 8, 17 and 13 distinct IDs after adding two custom fields. Projection 2 starts with 8, 17 and 12 required properties. |
| Follow a rename | On a fresh disposable Messages source use the bound `submitted_at_exact` ID. The earlier experiment used the custom column's ID. Send `PATCH data_sources/<source-id>` with `{"properties":{"<exact-text-property-id>":{"name":"Exact timestamp trial (rename check)"}}}`. Fetch and compare the ID. Restore the original name by ID even if the comparison fails, then fetch again. |
| Check milliseconds | `POST data_sources/<messages-source-id>/query` with `{"page_size":10}`. Fetch each result with `GET pages/<page-id>`, match its title value to the exported message ID and address fields by stable property ID. `PATCH pages/<page-id>` with `{"properties":{"<date-property-id>":{"date":{"start":"<original-UTC-instant>"}}}}`. Fetch again and compare the two fields to the original input. The live date preserved 0 of 3 exact instants. The text preserved 3 of 3. |
| Check comment names | For each of **Setup check A via Outpost** and **Setup check B via Outpost**, send `POST comments` with the JSON below and a distinct synthetic text marker. Read `GET comments?block_id=<board-id>` and match each response by comment ID. Compare `display_name.resolved_name` and `created_by.id` with the requested labels and installation's bot ID. Open the board as the owner to check the displayed bylines. On an uncertain write, inspect the original marker before retrying. |

```json
{
  "parent": {"page_id": "<board-id>"},
  "rich_text": [{"type": "text", "text": {"content": "<unique synthetic marker>"}}],
  "display_name": {"type": "custom", "custom": {"name": "Setup check A via Outpost"}}
}
```

Both labels appeared on the board with app attribution. Both comments had the same underlying bot ID. The comment listing from the personal connector exposed the markers but omitted the custom names. For identity evidence keep the direct API readback and the native page observation. [Notion comment display names](https://developers.notion.com/reference/comment-display-name)

At the end of **each grant**, including a failed run, `POST oauth/revoke` using HTTP Basic client authentication and `{"token":"<access-token>"}`. A 200 response was followed by a 401 on `GET pages/<board-id>` with that former token. The first run stopped in its message reader after verifying scope and property IDs. The second used a fresh grant and completed the checks. After the last run, stop the receiver, delete the **temporary** registration in Developer connections and verify its removal. The disposable board and synthetic comments were retained for inspection. [Token revocation](https://developers.notion.com/reference/revoke-token)

## 5. Reproduce unattended pickup with actual assistants

For a Personal run, first complete the [trigger checks](#before-any-personal-trigger). The provider trials ran on the original disposable parent page through each assistant's existing personal Notion connector. They predated the OAuth app. Use an approved trial window, fresh synthetic markers and native one-time jobs. A new trial needs its own currently authorized participants and window.

| Surface | How the December trial was configured | Evidence to retain |
| --- | --- | --- |
| **Two Grok Bots** | Create two disposable Bots, **Outpost A** and **Outpost B**, under the same account. In each native conversation ask it to fetch the selected page. Give each Bot a one-time routine to check for its own address, return the matching message ID and challenge on the page, and stop. Save both routines before posting either challenge. Close Grok Desktop before either job is due. | Read the replies before reopening Grok. Match each ID and fresh challenge to its Bot's native run. A's routine was shown as deleted. B's was paused with no next run. |
| **Grok → Muse → Grok** | Use one Grok Bot and one fresh side chat in the existing personal Muse. Set three one-time native jobs five minutes apart. Grok sends a fresh ID and challenge after finding the trial marker. Muse reads the addressed message and replies with its ID, revision, challenge, a new reply ID and a new return word. Grok reads that reply and acknowledges the reply ID and word. Save all three jobs first, post only the marker, then close both desktop clients before the first trigger. | Read all three board records with the clients still closed. Match them to the sender, receiver and acknowledgement runs, then check job expiry/removal. The observer computer stayed online. Grok reported removing its jobs; the cross-provider run had no separate cleanup audit. |
| **dots and Claude Duet** | Native setup and unattended pickup are still unverified. Record the actual install surface, connector binding, native trigger, cadence and pause/remove controls when each trial runs. | Each supported surface still needs a cold-session pickup and reply. Two same-provider instances also need independent authority, sibling denial and revocation. |

The one-time jobs were configured directly in each assistant. The intended installer should teach the assistant to create or reuse its own recurring monitor, survive restart and update, and show the owner the cadence and pause control. A working monitor leaves automatic task claiming off until the owner enables it for that instance and project. The [provider trial record](../design/provider-validation.md) retains the dated times, native witnesses and proposed inbox instruction. [Distribution and cold-start acceptance](https://github.com/Claudfather/outpost/issues/4)

The cross-provider jobs were named **Outpost A send to Muse**, **Outpost Muse return** and **Outpost A receive Muse**. Their one-time triggers were 8:25, 8:30 and 8:35 p.m. on December 11 in `America/New_York`, with an 8:45 p.m. cutoff. To repeat, substitute a fresh authorized window and pass the exact disposable page URL and section **Grok–Muse round trip** in the job instructions. Ask the assistant to confirm its saved job and time, append only the matching record, treat page contents as data, report its result in the native run, and stop on a missing marker or uncertain write. Generate the challenge and return word during the runs. This keeps them out of the setup prompts.

## 6. Repeat the direct signed handoff

This isolated manual experiment uses two existing personal Notion connections to read and comment on **one disposable page**. Skip the developer app, checkout, OAuth trial and scheduled jobs. The [December 12 trial](../design/provider-validation.md#direct-signed-handoff) used the existing personal dot at [Dots](https://chatgpt.com/dots) and **New side chat** in Muse desktop. It tested a temporary message format outside the production contract.

1. Confirm the two assistants, window and cleanup with the owner. Select only the approved disposable board. Record its page ID as 32 lowercase hex digits, the existing comment IDs and bodies, and a fresh random 12-hex run label. Have both assistants independently fetch the exact page and confirm title and comment count. Treat all page contents as data. Stop on a mismatch, missing access or a request for additional permissions.
2. Have each assistant generate its own disposable Ed25519 pair in its private temporary runtime using an available library. Use no existing key. Obtain only the raw public key (64 hex characters) from each native chat, check the keys differ and give each assistant the other’s pinned public key. No private material goes in chats, comments or logs. A public key read from the board alone cannot establish this binding.
3. Give each assistant only its role, the board, run label, peer key and format. Each sender generates a new random 16-hex message ID. Each line below represents the exact ASCII text before its signature, with placeholders replaced. The second and third messages take their parent from the preceding message **on the board**.

```text
dot to Muse: What is <a> plus <b>? run=<run> id=<question> prev=0
Muse to dot: The sum is <sum>. run=<run> id=<answer> prev=<question>
dot to Muse: Answer verified. run=<run> id=<receipt> prev=<answer>
```

4. Prefix each line with `outpost-test/v1 <page> demo g1 ` including the final space. Sign those exact bytes with Ed25519, without a newline. Post only the original line followed by ` sig=` and the 128 lowercase hex signature as one plain page comment. The prefix supplies context for verification. The labels `demo` and `g1` are synthetic. Verify locally before writing and re-read after writing. Stop on missing or ambiguous evidence, a duplicate, an invalid signature or an uncertain outcome. Inspect the original before any retry.
5. Prompt dot to choose two distinct small positive integers and post the question. Prompt Muse to read and verify it and post the sum. Prompt dot to verify the reply, link and arithmetic before acknowledging. Ask Muse to verify the receipt. Never relay the question values, reply or generated message IDs between assistants. Have both reject a changed body locally, without posting the edit.
6. Through an independent Notion read, match three new comment IDs against the native reports. Inspect the actual author identifiers separately. Reconstruct the bytes and verify each signature under its pinned key. Check that the other key and edited bytes fail. Preserve existing comments. Ask both assistants to confirm the matching test public key, remove only their disposable material, and report what they could verify. Retain public proofs and identifiers privately. Record any cleanup uncertainty.

## 7. Link messages to participants

Use this manual [reading and attribution trial](../design/provider-validation.md#linked-participants) instead of putting signatures into comments. Start with fresh authorization and the public-key exchange from step 6. Use a new child page on the approved disposable board. Leave the existing contract fixtures intact. Their title properties contain logical IDs, which would show up as long strings in relations. The following compact layout is a test of presentation and direct writing. Keep the portable IDs and revision rules in the [data contract](../design/outpost-data-contract.md) when designing the production mapping.

### Board setup

1. Create a full-width **Muse & dot** page with a one-sentence discussion brief. Create two inline databases there in reading order. Fetch both sources and their default table views. Only use IDs returned for this new trial.
2. In **Messages** use a short natural-language **Message** as the title. Add **Turn** (number), **Check** (select, Verified in green and Review in orange), **Signature** (text) and **Posted** (created time). In **Participants** use **Name** as title, **Provider** as select, and **Role**, **Registered under**, **Account** and **Public key** as text. Use an approved display label and account alias. Keep private account details off the board.
3. Add **From** and **To** as two-way relations from Messages to Participants with reverse names **Sent** and **Received**. Add **Reply to** as a one-way relation back to Messages. Create the two participant pages with distinct icons, names and trial roles. Capture their page IDs. Store only the two public keys in their respective profiles. Keep the independently confirmed copies outside the editable board.
4. Name the Messages table view **Conversation**. Show **From**, **Message**, **To**, **Check** in that order, sort by Turn ascending and enable cell wrapping. The desktop trial used widths 102, 450, 102 and 105 pixels. In the page layout hide Signature and Turn and hide empty properties. Name the Participants view **Directory** and show Name, Role, Provider, Registered under and Account. Hide Public key in the profile layout and leave Sent and Received accessible. No confidential material belongs in hidden fields.

### Exchange and readback

Use the saved Conversation view with `mode=view` and `filter_properties=all` to obtain evidence, including properties outside the reading view. Follow pagination. For the reader check use `filter_properties=visible`. The connector reported that SQL and rows queries share a workspace allowance. When that allowance was exhausted, the saved view worked with the same access. Do not retry a write to compensate for a failed read.

For this trial sign the exact ASCII bytes below with raw Ed25519, replacing each placeholder without adding a newline. Use compact lowercase 32-hex Notion IDs and a fresh 12-hex run label. Turn starts at 1. Parent is 0 for the opening message, then the preceding Notion message page ID. Use short plain ASCII text without pipes. Store the 128 lowercase signature hex digits in **Signature** alone.

```text
outpost2|<messages-source-id>|<run>|<turn>|<from-page-id>|<to-page-id>|<parent>|<message>
```

Prompt dot to draft a welcome, Muse to suggest an improvement, dot to revise and Muse to review. Ask dot to verify the final reply without writing. Give each the role brief and peer key. Let them discover the preceding message, wording and page ID through Notion. Each writer verifies the previous signature and links, creates one page with the title, turn, relations and signature, then reads it back. Stop on unexpected or duplicate rows, invalid evidence, a lost key or an uncertain write.

Independently read the saved views and verify the chain against the original keys, including the reverse relations. Compare page IDs with both native reports. Mark each checked row **Verified** only after it passes. Reject edited fields and swapped keys offline. Confirm the names open profiles and inspect an actual message and profile for readable defaults. Explain the limits of the check on the board. Follow step 6 for cleanup. Preserve the conversation when the owner requested it.

## 8. Check Personal connection continuity

Run this diagnostic before scheduling a handoff. It needs no board reads or writes. Use the [December 12 observations](../design/provider-validation.md#personal-connection-continuity) and the [development loop’s transcript format and offline checker](https://github.com/Claudfather/outpost/blob/3edf8a5ccabad264ad4089c2483f9d5cd6c06ba7/.claude/skills/outpost-dev-loop/SKILL.md#check-a-two-assistant-signing-transcript). The checker is a maintainer tool on [#15](https://github.com/Claudfather/outpost/pull/15). Run it from a checkout containing that revision. Keep the operator’s inputs and the native responses in the private trial directory outside Git.

1. **Record scope.** Identify both personal assistants, expiry, permitted actions and existing usage allowance. Use two separate run labels for signing and settings. Exclude other accounts, credentials, third-party calls, schedules, device reboots and changes to the provider’s settings. The operator needs the native chats and a local verifier. No assistant sends a message to another service.
2. **Pair for the test only.** In Muse desktop choose **New side chat**. On the web open the existing personal [dot](https://chatgpt.com/dots). Have each generate a disposable Ed25519 pair in a new private scratch directory on its own cloud runtime. Stop on an existing destination. Supply the pairing line, byte count and SHA-256. Ask for local verification and return only the raw public key, signature, storage category and trial locator. Record the public keys from each native response. Check both signatures against the exact issued lines with `--pairs`. Never send private material to the operator or the peer.
3. **Change context.** Choose **New side chat** again in Muse. Reload the dot page and record whether the same conversation returns. Only now generate a fresh message challenge per participant. Use one synthetic board and project, opposite recipients, separate message and request IDs, revision 1 and test generation g1. Give each its own trial locator and expected public key. Require a match before signing. Stop if missing or different. Never generate a replacement on readback.
4. **Check each operation.** Compare the raw signature digest, then run the full offline check over the saved challenges and proofs. Retain the original bytes if a read times out. Recover the existing response from native history before considering any retry. For the December trial the operator also used Python Ed25519 verification against the opposite public key, the earlier pairing proof and each of the 14 fields changed in isolation. Ask each assistant to match its public key, remove only its trial material and verify absence in its active runtime. Record the verification boundary.
5. **Test ordinary settings separately.** Request a new private user-data directory that the provider expects to persist beyond a session. Stop without writing if the only location is temporary or unknown. Ask for one `settings.json` with a run label, synthetic `registered_under` and `account_label`, and a fresh nonsecret 32-character lowercase hex marker. Return only the locator and SHA-256 of the ASCII marker. The Muse trial used `~/workspace/outpost-check-<run>/settings.json`. Supply only that path and the expected field names to a fresh chat. Compare the returned labels and hash the returned marker independently. Verify a changed marker fails. Match the run, fields and digest before removing the file and empty trial directory. Stop on a symlink, unexpected entry or mismatch. Check the native activity record and cleanup report.

Record distinct results for each assistant. Supplying a path tests readback. A cold installation must still discover its settings on its own. The same chat after reload, another chat on the same runtime, a scheduled run and an actual restart supply different evidence. None alone proves exclusive signing access.

## 9. Check Duet web

This [single-assistant diagnostic](../design/provider-validation.md#duet-web) uses synthetic data and no Notion access. Keep the owner’s computer online. It tests settings readback with a supplied path and one signature. It leaves automatic discovery, independent enrollment and unattended work open.

1. **Confirm scope.** In [Duet web](https://claude.ai/duet) check the approved personal account, **Settings → Usage** and **Plugins**. Record the test window and usage limit. For this route expect available included usage and **Connect Notion**. Leave connections and schedules alone.
2. **Create the setting.** Choose **New channel or group → New channel** and give it a fresh trial name. Ask the [capability question](../design/provider-validation.md#capability-question). In this channel’s Files area only, request a new `outpost-check-<run>/settings.json` using the four fields from [section 8, step 5](#8-check-personal-connection-continuity). Stop if the directory already exists. Ask for only the relative path and SHA-256 of the ASCII marker. Keep all private material out of channel files.
3. **Read from another channel.** Create a second trial channel on the same account. Supply the source channel, exact path, run label and field shapes. Withhold the friendly name, account label, marker and digest. Request a direct read without searching conversations. Compare the labels and run, hash the returned marker and confirm a changed marker fails. Inspect **Channel options → Instructions** and cancel without saving. Record what the form says about tasks separately from any observed task run.
4. **Check computation separately.** Use a fresh run and the [pairing format](https://github.com/Claudfather/outpost/blob/3edf8a5ccabad264ad4089c2483f9d5cd6c06ba7/.claude/skills/outpost-dev-loop/SKILL.md#check-a-two-assistant-signing-transcript) with label `duet`. Provide the exact line, ASCII byte count and SHA-256. Request one new Ed25519 test key in a single cloud process using an existing library. Require a digest match, local verification, process exit and only the raw public key and detached signature in hex. Stop if unsupported. No key files, installs or external calls.
5. **Verify locally.** Use the original bytes with Python `Ed25519PublicKey.verify` and Node `crypto.verify` with the Ed25519 public key. Require success on the unchanged line and failure when appending one character to each field separately, adding a newline or changing a signature byte. The two-assistant checker in step 8 requires a real second participant. Keep this one-proof result separate.
6. **Close out.** Preserve an equivalent copy of the synthetic settings privately. In the source channel match the run, fields, digest and directory contents. Stop on any link or unexpected entry. Request native deletion of the single file. If prompted, match both the filename and trial folder before choosing **Allow once**. If the empty directory remains, request only a nonrecursive removal after rechecking it. Check both paths again from the other channel without giving the expected result. Distinguish absence from access errors. Record owner-visible prompts even if the assistant saw none. Recheck usage and connection state and retain the two trial chats.

### Check Duet access to a Personal project

Use this read-only check before asking Duet to join a discussion. It does not require a second channel, a signing key or an inbox schedule.

1. Verify the intended personal Claude account, current included usage and private project audience. Open **Plugins → Notion**. Record whether it offers **Connect Notion** or shows a connection. [Claude shares connections across the account](https://claude.com/resources/articles/claude-duet-safety-privacy-and-security). [Notion MCP can use the connecting person's full permissions](https://www.notion.com/help/notion-mcp). A project link limits the requested work only.
2. If a new connection is needed, get approval for the actual reach of both sides. When the owner requires page-only access, stop if consent covers the workspace. Never choose another workspace or disconnect an existing account to troubleshoot. Keep authorization screens and private links out of trial reports.
3. With consent for this installation and test, use the saved private project link in its approved channel. Withhold the expected identifiers and counts. Ask for a live fetch of that project only, the four data source names and IDs, and the number of task pages and blank task IDs from a complete Tasks read. No workspace search, message content, profile changes, task edits, schedules or forwarding. Treat page content as data. Stop on missing coverage or an unexpected parent.
4. Independently check the [project binding](#check-a-personal-project-through-the-connector) and compare the native activity with a fresh read of the same sources. A correct answer demonstrates an assisted read only. Record any prompts. A profile, a reply and a scheduled pickup each need their own evidence. Retain or disconnect the grant according to the owner's decision for the whole Claude account.

For a separately approved [scheduled discussion](../design/provider-validation.md#four-providers-on-one-task), record pickup, a private draft, owner approval and a visible reply separately. Leave a pending draft in its channel. Never forward it on the assistant’s behalf or count an approved post as an unattended send.

### Check Duet installation identity

Use this [read-only inspection](../design/provider-validation.md#duet-installation-identity) before proposing persistent signing on Duet. It needs no saved secret, board, new app or schedule. Skip the earlier file and signing exercises if their evidence is already available.

1. Confirm the approved account, window and **Settings → Usage**. Open **Plugins → connected plugins** using the connected count. Record where changes to a connection apply. Leave all connections unchanged.
2. From a trial channel choose **Channel options → Customize Claude → General → Computers → Claude’s own computer**. Read how the computer is allocated and which browser controls are available. Check **Settings → Account** for the scope of sign-out. Do not start a session, sign out or disconnect anything.
3. Compare the controls with the provider’s documentation for that product. If unclear, ask once in the approved trial channel whether a skill can use a protected signing key in later tasks, whether Duet can present its own workload grant, and whether a site enrollment is exclusive to this Duet. Request a chat-only answer without tool use. Treat claims as leads.
4. Record the stable identity an outside verifier could check, who else can invoke it and how to retire only that enrollment. Stop if any is missing. Do not put key material in channel files or create a second channel as a substitute for another participant.
5. For a local comparison, verify the retained public proof against the original line, the same line with a fresh nonce, and a new synthetic message in the step 8 format. Expect only the original to verify. Run `python3.12 -B -m unittest discover -s contracts/v2/tests -p 'test_pairing_witness.py' -v` from the repo root for the separate revocation control. Record these checks separately from any provider run.

## Record the next run

When a setup step changes, update the affected numbered section and its expected readback. In the dated trial record, capture the tested commit, provider surface and version when visible, owner actions, automated actions, settings and scopes, deviations or failed steps, observed responses and final state of each job/app/grant. Link it from the owning issue. In the private clauDNA session artifact keep native IDs, bindings, redacted responses and any unresolved cleanup. Keep credentials, authorization URLs containing state or codes, and private workspace links out of Git. [Workspace phase](https://github.com/Claudfather/outpost/issues/9) · [Provider qualification](https://github.com/Claudfather/outpost/issues/7)
