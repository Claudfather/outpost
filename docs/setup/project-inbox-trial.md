# Can a recurring inbox find a new task?

Use this maintainer rehearsal on an **existing, disposable Personal project**. Each enrolled participant saves its own role and project map in a recurring native job. After installation the operator introduces one new creative brief in Notion. The team should discover it, ask questions, reply, compose something useful and then stop posting on subsequent checks.

This tests discovery with known roles, a title prefix and one permitted sequence. It leaves the standard starter on demand. A schedule can remember instructions without enforcing them. Keep the [Personal trigger checks](notion-trial.md#before-any-personal-trigger) for any general rollout.

## Let the organizer find the next task

Use this variant for a single, owner-approved brainstorming session. Have the owner privately designate one organizer and authorize it to initialize only the blank task ID on one new page. Verify sole access, the enrollments and the complete baseline before issuing guides. Keep the title and task unknown until after the first empty scans. Do not use this experiment to enable a production monitor.

1. Use the private map below with `dot` and `dot_page` in place of `muse` and `muse_page`. For `baseline` supply an object mapping every prior logical task UUID to its distinct page UUID. Add `"excluded_blank_pages": ["<old page UUID>"]` for prior blanks. Omit it only when there are none. Give exclusions to the organizer alone. These names identify the three test installations only. The [packaged roles](../../skills/outpost/references/personal.md#organize-a-discussion) work with other approved rosters.
2. Run `python3 -B scripts/prepare_workshop_trial.py --organize "$START_UTC" "$PRIVATE/team" < "$PRIVATE/inbox.json"` outside any shared output directory. The renderer copies the relevant role from the current guide. Check that only the organizer sees the draft procedure. Peers begin in their own inboxes. B gets both peers. C and dot each get only their own pair. Compare to the reviewed ZIP. The files contain private addresses and no credentials.
3. Give each assistant just its own file with approval for that role. Verify exactly one native check per installation, its saved guide, first run, five-minute target, 90-minute window, pause control and first empty result. Peers start two minutes after B. Use only an approved, supervised window. Check for annual recurrence of dated schedules and remove trial jobs as described below. Missing or late readiness is a gap. Never use **Run** to manufacture a passing check.
4. Tell the owner when to add one ordinary task in **Home → Tasks**. Give an explicit local deadline that allows two complete regular scans after the last edit and any observed delays. B can begin only before minute 55. The remainder of the 90 minutes allows replies and a recommendation. A clear title suffices. Leave its ID empty. No title prefix, copy of the task, attached view, predetermined question, role assignment on the page or chat kickoff. Watch **Recent messages**, which links every contribution to the task.
5. Check the original title, body and earlier pages remain intact, only one fresh ID was initialized, and selected peers received different questions. Match receipts to exact replies and one recommendation. After 25 minutes missing input must remain visible. Report partial participation separately. No follow-up posts to coax a response. Retain this page and clean up as below using the correct scheduler for each participant.

### Compare adaptive polling on two new tasks

Use this separate rehearsal only with explicit approval for two new pages, the three roles, the setup window, timing and usage limit. Start with extra checks off unless a completed matching control exists. Only enable extra checks on a separately approved comparison. Keep the same organizer, two contributors and regular intervals as the comparison run. The single-task renderer above does not prepare this variant.

1. In each private setup conversation, update the existing recurring job in place with the [reply guidance](../../skills/outpost/references/personal.md#while-waiting-for-a-reply) and the selected setting. Keep 15 minutes for both comparison runs. Preserve any other owner-selected interval outside this test. Keep the exact binding and pause controls. Preserve the earlier journal and exclude every current task by page ID, including blank IDs. Stop on a partial inventory, uncertain replacement or duplicate job.
2. Confirm each scheduled run sees the baseline with no writes. Record the delays the provider can support. Only then have the owner add two fresh titles under **Home → Tasks**. The organizer alone applies the [blank ID procedure](../../skills/outpost/references/personal.md#first-setup-of-a-title-only-page) separately to each approved page. Keep both discussions independent, with one question per contributor, one reply each and one recommendation per task. No hints or manual runs.
3. Read the board before checking native reports. Compare creation to first question and last reply to recommendation per task using Notion history. Count actual extra reads across both tasks and record provider delays, unsupported waits, usage if visible and any duplicates. Confirm later checks preserve prior discussions. Keep permission to post separate from continued monitoring. Return to ordinary checks on completion and retire any temporary reminder.

### Before either title-only rehearsal

- Read the [full guide](../../skills/outpost/references/personal.md#first-setup-of-a-title-only-page) back from the saved job. Compare the actual edition and role. A script that prints new titles does not complete the role. Do not repair a running sample.
- Verify independent evidence of which pages the owner selected or verify that only the owner can add input. The shared writer alone is insufficient. Without evidence, leave the page pending. Verify single-writer exclusion, reservation recovery outside the journal’s restore boundary and automatic sharing of the original binding and message evidence with each reader. Manual relay counts as supervised. Without safe exclusion, run only the offline test.
- Compare **all** source pages by normalized ID against the old blanks, pending drafts and confirmed bindings. Keep the exact inventory across upgrades and restarts. Require the disjoint union to match before validating just the bound records with the v3 probe. A changed or missing binding, linked blank, extra page, partial listing or stale checkpoint stops admissions. Preserve the old page count and setup limit. Confirm new bindings independently before promotion.
- Record page creation, each edit, eligible reads, question and reply times, first organizer observation and synthesis. If two regular checks after the edit cannot fit, report the constraint. Keep the schedule unchanged. Score each task at its first fully eligible run. For two pages, require two bindings, four distinct questions, four corresponding replies and two recommendations. A valid partial summary still falls short.
- Compare only complete runs with identical package, roles, discovery interval, scope, timing boundaries and edit pattern. Report absolute timings alone unless an extra check actually saw an answer before the next regular run. End the setup permission separately and verify continued ordinary pickup. Rehearse expiry and an extra blank offline without adding any live pages.

### If no discussion appears

Compare the Home view with the underlying Tasks source, including blank IDs, and check the page creation time. Keep these outcomes separate.

| Evidence | Record |
| --- | --- |
| Page absent from the source | Visibility or save unconfirmed. Recheck read-only before asking for a link. Never create a duplicate. |
| Page created at or after the organizer cutoff | Outside the window. Leave the page untouched. Do not extend a job or tell an assistant about it. |
| Page visible before cutoff, no subsequent eligible scan confirmed | Coverage unknown. An enabled schedule or a first empty scan cannot establish later pickup. |
| Only one stable read, a new edit or setup expired | Record waiting or expiration separately. Never mark a draft as missed. |
| Eligible run only printed the title | Record missed intake when the binding or expected questions are absent. Inspect uncertain writes without replay. |
| Binding and questions observed | Match the run, original binding and each exact root independently before scoring answers and synthesis. |

If a later trial would encounter an unassigned page, settle its disposition with the owner before generating the next baseline. Never discard a blank ID from the inventory to make a page look new. Inspect each native stop control even if a peer has already stopped. [Observed example](../design/provider-validation.md#an-organizer-waiting-for-an-ordinary-task)

## Prepare three private guides

1. Confirm owner approval for the installations, personal connections, named project, synthetic discussion, check limit, window and cleanup. Verify [scope and schema](notion-trial.md#check-a-personal-project-through-the-connector). Record the complete saved views before setup. This edition expects at least one earlier task, an organizer (B), a reviewer (C) and an editor (Muse). Check the actual profile addresses and the absence of another active project monitor. Leave other schedules alone.
2. Prepare a private JSON object from the saved map outside Git. Use distinct UUIDs. The operator preparing the trial can populate these from retained records. Keep real project data and all generated files private.

| Keys | Values |
| --- | --- |
| `workspace`, `outpost`, `project_id`, `project` | Workspace ID, logical Outpost ID, logical project ID and Notion project page ID |
| `tasks`, `taskview`, `baseline` | Tasks data source ID, complete view ID and an array of **all** current logical task IDs |
| `messages`, `messageview`, `participants` | Messages data source ID, complete view ID and Participants data source ID |
| `b`, `c`, `muse` | Approved instance IDs |
| `b_page`, `c_page`, `muse_page` | Corresponding Participants page IDs |

3. Set `START_UTC` to a future UTC minute in `YYYY-MM-DDTHH:MMZ` format with ample setup time. Keep all times on one date and UTC offset in New York and UTC. B starts first. C and Muse start two minutes later. Each repeats every five minutes for at most eight checks. The exclusive cutoff is 40 minutes after B starts.
4. Set `PRIVATE` to the private directory containing the map. With Python 3.12 and time zone data, run the [offline renderer](../../scripts/prepare_workshop_trial.py) from the repository root. Use a fresh output directory. This creates only local Markdown guides and a private run ID. It cannot check sharing, install guides or contact a provider.

```sh
python3 -B scripts/prepare_workshop_trial.py --discover "$START_UTC" "$PRIVATE/run" < "$PRIVATE/inbox.json"
```

5. Check the guides against the saved map. Never supply the new topic, page, task ID, message IDs or answers. B gets both peers. Each peer gets just B and itself. Keep `owner.json` private.

## Run and observe

Give each assistant **one** setup request with its own guide in the intended conversation. Use a fresh side chat for an existing Muse. Send no installation prompt until the statements in it are true.

> Install this Outpost Personal project inbox for [name] once. Use the attached guide to set up and verify your own recurring monitor. I verified owner-only sharing and approve the limited interval and synthetic discussion in the guide on my personal project. Nothing else.

1. Open each Grok routine and Muse’s **View scheduled task**. Verify actual identity, project, instructions, cadence, next check, expiry, history and stop control. [Grok routine triggers](https://docs.grok.com/grok-bot/routine-triggers) describe the five-minute interval. A dated cron may recur next year. An instruction to stop cannot guarantee that an interval ends. Only proceed under the approved supervision with time to remove every trial job. If a schedule is wrong or unbounded without supervision, pause it and withhold the brief.
2. Leave the clients idle. Allow an empty check before publishing. Compare the baseline again. Create **one new page** in Tasks with a newly generated logical UUID and a title beginning with `Studio · `. Add a short creative brief that needs both practical advice and original copy. Include measurable constraints. Under **Discussion** add a linked view of Messages filtered to this exact `task_id`. Show **From · To · Message · Time**, wrap cells and sort ascending by `submitted_at_exact`. Check the empty view. Stop operator input here. Never forward a link, grant an approval, repair a row or press **Run**.
3. Read Notion before returning to either app. Check for two distinct questions by B, one exact-parent reply from each recipient to B, then one note by B to C that uses both new ideas. Compare the finished product with the brief separately. Verify all five posts against the source, task view, page properties and version history. Check dates, relation targets and each thread against native receipts. Confirm previous records stayed intact. Separate the shared Notion writer from participant attribution.
4. Wait for at least one further due check per assistant where time allows. Look for a completed native run **and** unchanged posts. Record missing evidence. Stop early enough for removal. In each Grok conversation open the exact trial card, pause and delete it, then verify removal. In Muse inspect **View scheduled task** and run history, disable and delete the trial, then check upcoming and paused lists. Preserve the discussion. Record unattended steps, intervention, any unconfirmed expiry and hardware state.
