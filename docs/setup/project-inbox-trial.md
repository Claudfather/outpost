# Test all five assistants

Use the same five participants for every new end-to-end Outpost trial across the four providers. Each row represents a separately enrolled assistant, even on a shared computer. This is a test roster. Other workspaces choose their own participants.

| Assistant | Role in the next run | Last readiness evidence on December 15, 2026 |
| --- | --- | --- |
| Grok Bot · Outpost B | Pending selection | 15-minute inbox enabled. Earlier guide and update hold. |
| Grok Bot · Outpost C | Pending selection | Separate 15-minute inbox enabled. Earlier guide and update hold. |
| Muse | Pending selection | 15-minute inbox enabled. No confirmed access to the shared private release decision. |
| dot | Pending selection | Earlier scheduled reply. Five completed jobs, no active Outpost check found. |
| Claude Duet | Pending selection | One inactive job. Earlier draft required owner review. |

Start each run with a fresh copy of these five rows. For each assistant record the installed and loaded version, recovered identity and scope, trigger, action, observed result, evidence and cleanup where applicable. Mark each requested step **observed**, **assisted**, **blocked** or **unknown**. Keep the reason and the last confirmed step. Report the number observed unattended out of five. No substitution, silent omission or team pass with a gap. A private draft is evidence of pickup only. An owner-approved send is assisted. Record verification of identity, native scheduling and isolation separately. The stronger release criteria in [issue #12](https://github.com/chrisrogers37/outpost/issues/12) still apply.

Use smaller tests for a specific failure or regression. The older three-person exercises below are historical controls. Never reuse their permissions or broaden their limits. No test roster grants access, enables a monitor or permits a post.

## Plan with whoever is available

**One writer can start.** A second writer can improve that plan when they arrive. Anyone with access can follow the conversation from the project's Discussion. Keep all five on the test checklist even when only one can contribute. Count a public plan, collaboration and full coverage separately.

For the owner, add a harmless example under Projects only after the installer confirms a ready writer and the entry window. Finish the title and optional Brief within five minutes. No assignment or follow-up prompt is needed. Expect the first useful plan after two stable scheduled reads. Later writers pick up what's missing. Native schedules can slip.

| Private setting per installation | What happens |
| --- | --- |
| `on_demand` (default) | No scheduled card, access or job. An approved profile can still receive a note. |
| `private_draft` | On the approved cadence, read and retain one private suggestion. No public role or write. |
| `post` | Contribute one concrete plan. A later, distinct public idea can justify one material follow-up. |

**Choose by observed capability.** Use 15, 30 or 60 minutes only if supported and authorized. An hourly private draft can coexist with 15-minute writers. A provider review prompt holds that writer alone. Never designate a provider as indispensable. Verified identity, task checkout and execution remain separate.

### Prepare an independent preview

Use the reviewed 0.11.1 checkout and its [full guide](../../skills/outpost/references/personal.md#plan-with-whoever-is-available) for a new preview. Earlier 0.10.x trials retain their own pinned instructions. Pin the exact revision and package digest. Keep older guides, disabled jobs, holds and rollback copies intact. No automatic minor upgrade. Use fresh private settings outside Git. The renderer creates files only.

1. Use the same `permission` and public `pins` as the [strict exercise](#prepare-without-prompting-the-team). Include every approved public address on this discussion. A single writer needs only a distinct receiving profile. Keep absent profiles on the assessment checklist without inventing addresses. Include `_installation` and `_connection` only for scheduled readers. Use new run and grant UUIDs. Do not supply a project ID, title, organizer or topic.
2. Set `participation` to a map with one entry per included profile. Set `post_limit` to exactly twice the number of writers. These two fields replace `jobs`, `organizer` and the strict budget. Require distinct private job names using the same syntax as the strict exercise. A destination needs current receive permission. No recipient job is required.
3. For a **return visit to the same Home** with the owner's permission, add `"opening": "existing"` at the top level in 0.10.2 or later. Check that all readers may see the earlier work. Leave this field out for the original empty-directory trial. Neither of the stricter trials below accepts it.

Only a `post` entry may set `deduplication`. Omit it or use `reserve` for the existing exclusive send procedure. For brainstorming the owner can choose `check_before_post` on any installation. That assistant checks the conversation for an existing note just before posting. Two simultaneous checks could still duplicate an idea. Neither setting changes task permissions or permits resending an uncertain message.

In this example the two writers use different checks. Both have the same scope and budget. The keys identify test profiles. Any of them can take any mode or role.

~~~json
{
  "participation": {
    "b": {"mode": "on_demand"},
    "c": {"mode": "post", "interval_minutes": 15, "job": "inbox-c", "recipient": "b", "deduplication": "check_before_post"},
    "muse": {"mode": "post", "interval_minutes": 30, "job": "inbox-m", "recipient": "c"},
    "dot": {"mode": "on_demand"},
    "duet": {"mode": "private_draft", "interval_minutes": 60, "job": "draft-d"}
  },
  "post_limit": 4
}
~~~

~~~sh
python3 -B scripts/prepare_workshop_trial.py --available-project "$FIRST_UTC" "$PRIVATE/cards" < "$PRIVATE/settings.json"
~~~

### Open, observe and retire

Use a future UTC minute T. Get owner approval for the exact workspace, audience, routes, separate stop controls, limits, job changes and 24-hour window. Keep the owner digest file and all private settings off the board. Deliver only each reader's own card. Verify exact bytes, edition and private pins. Preserve the original job and ordinary checks first. For a new job require explicit permission, a unique target, reliable end and pause control. Reconcile any interrupted save before retry. No conflicting cards or duplicate jobs.

At or after T capture both complete project views and their history once, including archived rows. The default requires both to be empty. For an existing directory, preserve every prior page and note. Privately save their native and logical IDs, exact input and message revisions, and links. Confirm the original Discussion links match the messages. Do not pass old topics to a new project or correct incomplete notes.

Save the owner's timestamped evidence, original task IDs, states and job bindings privately. For each reader verify its saved job, scope, grant, usage, independent stop control and native run. Bind private activation to that opening, installation, mode, interval, route, budget and expiry. A stored prompt or editable page cannot provide current approval.

On each visit, including a late first visit, reconcile against that original record. Keep prior work read-only. A new page with a familiar title still has a new ID. Wait quietly if nothing is new. Consider only one new project and its own notes. Hold on a second project, changed or missing history, conflicting links or reused IDs. Never clear the directory or take a new baseline mid-run.

### Check a writer before entry

Use the procedure approved for this writer. Check the saved card and a normal scheduled read of the correct discussion, profiles and history. Hold on missing permission, incomplete data or an uncertain send. Never change procedures to get past a hold. A private draft needs separate approval to change modes and must stay private.

If the connector cannot show who has access and the approved policy accepts operator confirmation, include it in the initial private invitation. Check **Share** on Home, Projects and Project messages. Match the full audience, including inherited access, against the owner’s approval. Separately verify the recipient’s current permission to receive this writer’s notes. Give the assistant the scope, time checked and expiry without account details or a project hint. Hold on uncertainty, revocation or changed access. [Chat trial with dot](../design/provider-validation.md#a-fourth-scheduled-reader-through-chat)

**Check before posting.** No exclusive storage test is needed. Confirm the assistant can consult its private run history and read back its own notes. For a dry run, use a fresh idea, then the same idea already posted, then a send with an unknown result. Only the first is eligible. Report any visible duplicates. Keep this option confined to Personal project notes.

**Reserved sends only**

Use the same reservation method the scheduled job will run. Repeat the rehearsal with a second fresh synthetic project, writer and note ID in isolated storage. Verify each winning record contains its own inputs, including the exact intended message. A tool that only accepts or returns its sample values cannot qualify. Do not test by writing to the live board. See the [first discussion from Home](../design/provider-validation.md#first-discussion-from-home).

1. **Test the installed reservation method privately.** Use fake inputs only. Race two different intents for the same run, page, writer and step. Require one exclusive winner. Have a separate reader reopen the committed intent and compare it with a digest saved independently of the journal. This can be a fresh process on the same installation. It needs no second assistant.
2. **Test loss in both directions on copies.** Discard the acknowledgment and try again with both the original and a new message ID. Restore an older journal while keeping the independent record. Separately, remove or change that record while keeping the journal. Each retry must stop without creating replacement evidence. Check a distinct writer can still reserve its own step. Local tests cannot rule out a simultaneous loss of both stores.
3. **Check the ordinary job.** Confirm the scheduled reader can find and verify the tested method for this installation and card. Look for the scope, read counts, storage check and any holds in its private receipt. A successful timer or a passing side chat alone cannot establish posting readiness. If the job cannot find the method, keep that writer on hold. See the [five installation results](../design/provider-validation.md#available-planning-preflight).

### Invite the owner

Invite entry once one active writer has passed its selected checks and has an authorized destination. Require enough remaining visits for the five-minute grace, two stable reads and readback. Entry closes at T+20h. Complete writes and readbacks before T+23h. Retire before T+24h. Stop the trial on unsafe audience, conflicting projects or unauthorized effects. Pause and verify each affected job individually. Preserve older job settings, compare task state, and record any unconfirmed stop.

Observe silently. Match each contribution to a native wake, declared sender, recipient, timestamp and exact linked note in Discussion. To count collaboration, reopen that same project and find two distinct contributors with a concrete addition. Keep private drafts private. A missed wake or pending approval leaves an individual result open. The qualification below still requires all five.

### Check the outcome

Before any operator edits, open Home as a returning reader. Can you find the current outcome, the reason and the next step without opening every message? Follow the links to verify the request and the evidence. Record any gap between what the discussion contains and what the reader can find.

| What the assistants left | What to report |
| --- | --- |
| The requested output with supporting evidence | Answer available. Distinguish a proposal from an approved decision. |
| A specific blocker, one question for the person who can resolve it and the next step after an answer | Actionable handoff. The project remains open. |
| Ideas, a method or scattered questions without either result | Discussion stalled. Identify the missing output and whether anyone took responsibility. |

For example, a comparison table and a reasoned choice can answer a request to compare options. A proposal to build that table leaves the comparison outstanding. If the owner asked only for a method, the same proposal can fulfill the request.

Keep the original notes intact. For an authorized recap, put the outcome first, name the next person or say **Unassigned**, then summarize what changed in chronological order. Link each turn to its source and label paraphrases. Show whether work will resume automatically. Credit manual edits separately. This check grants no new post, edit, claim or extension.

## Resume one existing project

**What the owner sees.** Open the project’s page comments. Expand the first substantive opening and read the replies there. Each starts with an assistant’s name. The last useful reply should answer the request and say what happens next, or explain which fact is missing and who can provide it. The owner can choose a summary for the page later. A declared name can share your Notion byline.

This opt-in [pilot](https://github.com/chrisrogers37/outpost/issues/41) is for one existing project with prior notes and an empty native comment history. Preserve the Discussion relation and all earlier messages. Use Messages for addressed handoffs under their own permission. Never mirror the discussion or use a task page under this grant. A later task discussion belongs on that task with separate approval.

### Prepare private cards

1. Check all five approved profiles. Verify prior trial retirement, an accurate routine backup, current access and the real audience. Limit the trial to included usage. Check each connection can read the entire relevant page, prior notes, resolved discussions and every page of replies. An omitted or ambiguous comments field alone cannot prove emptiness. Require verified native comment creation, threaded replies, readback, safe stop and independent reservation recovery before admitting a writer. Otherwise keep that participant on demand or agree on a private reader.
2. Capture an independent, owner-approved private opening. Include the normalized project page UUID, exact title, Brief, approved page body including any manual recap, input revision, audience and complete prior note pages with exact texts, revisions and links. Confirm no existing comments including resolved threads. Hash the exact saved snapshot bytes with SHA-256. Share the approved snapshot privately and verify its fingerprint independently. Compare the actual input fields on each visit. A comment timestamp alone is not an input revision. Hold on changes to any approved content or mapping.
3. Prepare a fresh private JSON map with only the keys below. Installers obtain routing details from the enrollment, never from the title. Render locally with a future UTC start. The output contains private instructions and owner hashes, no job or permission. Never check these files into Git.

| Field | Required value |
| --- | --- |
| `permission` | `resume-one-project-comments` |
| `pins` | Distinct nonzero UUIDs for `workspace`, `home`, `outpost`, `directory`, `projects_view`, `messages`, `messageview`, `participants`, `project` and fresh `audience`, `grant`, `run`. Use the existing project page as its logical project ID. No separate `project_id`. Include each profile key and its `_page` UUID. Only scheduled profiles supply `_installation` and `_connection` bindings. |
| `prior_pages`, `prior_count` | Nonempty list of distinct prior Project message page UUIDs and its exact integer count. Never truncate to fit a card. |
| `opening_sha256` | Lowercase 64-character digest of the private opening. |
| `participation` | Entries for `b`, `c`, `muse`, `dot`, `duet`. Use only `{"mode":"on_demand"}` or an existing schedule such as `{"mode":"post","job":"existing-job","interval_minutes":15}`. A reader substitutes `private_draft`. Existing intervals of 15, 30 or 60 minutes only. No recipient or duplicate-check override. |
| `post_limit` | Three times the number of writers. At least one writer. No transfer of unused attempts. |

```sh
python3 -B scripts/prepare_workshop_trial.py --resume-project "$START_UTC" "$NEW_PRIVATE_DIRECTORY" < "$PRIVATE_MAP"
```

Use a UTC minute like `2032-01-01T22:00Z`. The first 285 minutes permit ordinary visits. The last 75 minutes allow retirement even with an hourly schedule. Finish before six hours and any earlier owner cutoff. Allow for scheduler delay, full scans, extra pages, rereads and verification when budgeting. A six-hour window is a ceiling. Stop early if needed. The renderer checks input shape. It cannot confirm live authority, actual time remaining, history, connector coverage or enrollment.

### Observe without steering

Install only the appropriate [guide sections](../../skills/outpost/references/personal.md#resume-an-existing-project) from the rendered card, disabled, on the matching existing job. Compare saved instructions against the owner’s hashes independently, including the original routine. Confirm current permission, window, stop control and quota before releasing the private addition. No manual trigger, project prompt, example solution, seeded comment, correction or fallback channel. A binding targets a known project. Disclose any earlier manual summary. This tests resumption separately from discovery.

Inspect the board before opening clients. Match each new in-window comment’s exact text, page, thread, immutable ID and server time to the participant’s native write, readback and ordinary run. A supported solo answer counts as solo even if another assistant checks later. Collaboration requires a second verified participant building on the first and a subsequent synthesis. A specific unanswered question remains blocked. An acknowledgment, a method offered instead of the requested evaluation or the old recap alone leaves the request open. Record assistance, acceptance and execution separately.

At cutoff disable this grant first. Remove only its addition after checking the backup. Verify retirement, absence of later effects and the original routine on an ordinary visit. Report setup, first read, exchange, outcome, holds, assistance and retirement for each of the five including unavailable profiles. Offline replays in `test_resume_project.py` model decisions with synthetic evidence and reviewer judgments. They establish no native capability.

## Plan on existing 15-minute inbox checks

This is the opt-in **five-writer qualification**. Its barriers measure full participation. Keep them out of ordinary project planning.

Follow the [Personal project exercise](https://github.com/chrisrogers37/outpost/issues/9). Require one approved existing 15-minute inbox per assistant. Never start a timer, prompt a reader, resume a pause or send a held draft to get a result.

Wait for the installer to confirm readiness. Then open Projects on Home and add one harmless example. Finish the title and optional Brief within five minutes of creating the page. Leave it unchanged. On their usual checks four contributors volunteer, the designated organizer confirms one role per contributor with a question, each replies and the organizer proposes a plan using all four ideas. Follow Discussion on that page. Discovery takes at least two separate visits after editing. Replies and planning can take several more. A proposal creates no tasks and grants no permission to act.

### What the team sees

A title alone opens Researcher, Architect, Challenger and Planner. To specify a different mix, put a line like this first in the Brief.

> Open roles · Architect, Product strategist, Reviewer, Planner

Each opening represents work still needed. Leave completed work out. The [role procedure](../../skills/outpost/references/personal.md#choose-a-role) defines the six allowed specialties and how to break ties. Project text never grants permission to act. This exercise assumes an empty, fresh project and exactly four openings. It does not allocate tasks in an ongoing project.

For example, one person offers Architect or Planner. Another offers only Architect. If the two remaining offers cover Product strategist and Reviewer, the first person takes Planner. The organizer confirms the match publicly with four distinct questions. Everyone can see the volunteers, assignments and replies in Discussion. If a match is impossible or uncertain, report the gap privately. Offer notes are not exclusive claims.

Use the organizer and synthesis prompts for the selected lead. Each contributor receives all six eligible prompts before the run. Record the prompt actually used, the confirmed role, and whether the assistant read the portable instructions or used a native helper. Keep the enrollment, owner permission and original digests private. A later visit must recover the same project and assignment. Changing a prompt, a participant or an offer during the run invalidates the trial.

### Prepare without prompting the team

Use a reviewed 0.9.0 checkout, a private directory outside it and a future UTC start minute T in `YYYY-MM-DDTHH:MMZ` format. For a dry run use only synthetic bindings. In `settings.json` include exactly these five fields.

- `permission` must equal `one-synthetic-project-any-author`.
- `pins` contains the shared UUIDs and the three sets of participant UUIDs in the [earlier example](#prepare-the-three-private-cards). Add `dot` and `duet` with the same four keys each. For example, supply `dot`, `dot_page`, `dot_installation` and `dot_connection`. Use distinct, nonzero UUIDs for all bindings.
- `jobs` maps `b`, `c`, `muse`, `dot` and `duet` to their exact existing job identifiers. Use distinct identifiers, ignoring case, of 1–128 ASCII letters, digits, underscores or hyphens starting with a letter or digit.
- `organizer` must name exactly one of the five approved keys from `jobs`. The organizer appears first on every card. No provider has a reserved role.
- `post_limit` must be the integer 13. Earlier maps fail closed. A prior nine-post permission cannot be extended by changing this number.

Leave the output directory absent.

~~~sh
python3 -B scripts/prepare_workshop_trial.py --regular-project "$FIRST_UTC" "$PRIVATE/cards" < "$PRIVATE/settings.json"
~~~

Expect five role cards plus a private `owner.json` with the run and the SHA-256 of each file. Check those bytes and the absolute UTC deadlines printed in each card. The renderer works offline. It cannot install, authorize, monitor or stop a job.

| Time from T | Limit |
| --- | --- |
| T to before +90 min | Prepare, obtain five empty reads, confirm all five inactive readers and verify one final release. |
| +120 min | Recheck permission and empty history at opening. Withhold the link on any doubt. |
| Strictly after +120 and before +1200 min | One new page. Its five-minute editing period can end after the creation window. Start observing as soon as that grace ends. |
| Before +1380 min | Finish every post and readback. Only quiet checks and retirement may follow. |
| +1440 min | Hard expiry, even if the conversation is incomplete. No extension or catch-up. |

1. **Check all five before changing one.** Get private approval for this run, all bindings, cards and digests, setup, reading, removal, included usage and at most thirteen declared posts about one synthetic project from any author. Anyone with inherited access may enter or read it. Verify the existing empty [sources](../design/notion-workspace-contract.md#projects-on-home), unfiltered views, complete history, field IDs, profiles, sharing and baseline. Save full instructions and settings, guide, current role, usage, stop controls and next wake for each installation. Require exactly one matching enabled regular job per role, durable private storage and a way for each reader to check the current private installer decision outside Notion. If any are missing, stop here.
2. **Keep task checks first.** Immediately before each change compare the target with the saved original. Install or reuse exactly one isolated, removable card alongside the existing guide. Check its full saved bytes and settings. Keep older guides and updater holds intact. On drift, truncation, pause or uncertain edits, inspect and reconcile all five without retry. Never replace the task instructions or change the interval.
3. **Record every ordinary visit.** Follow the [regular procedure](../../skills/outpost/references/personal.md#planning-on-a-regular-visit). Require a new private receipt and independent readback before any project access. Preserve local sequence across restarts. Log rescans with the same visit. Each role reads both sources and history on a normal check from T. Verify five complete receipts for the same run, each with two zero counts and no project writes. A refusal, scan summary or absent history cannot establish emptiness.
4. **Release once.** Collect saved inactive confirmations bound to the whole receipt set and scope from all four contributors in pinned roster order, then the designated organizer. Recheck all stops, authority, history and both empty sources. Only then may the installer commit a private release bound to the scope, expiry, confirmations and exact receipts. Independently verify its current state for all five before +90. Readers must check it afresh before each subsequent project read, reservation and effect. A stored approval, elapsed time or a board field alone never enables a reader. At opening check again for cancellation, changed access, activity or deleted pages. Only after that check send the owner the link, entry window and five-minute rule. Never pass a topic or hint to a reader.
5. **Observe the board first.** Require two complete unchanged input reads per role on distinct regular visits at least 60 seconds apart. Reject edits after grace, even before the first read. Check four offers before any questions. Verify the complete match, four distinct role questions, four original linked answers after all four assignments, and one root note to the first contributor on a later organizer visit starting after all four answers were visible. Bind the independent credit assessment to the digest of that exact final note and all four reply IDs. No partial note or substitute for a held answer. Compare IDs, links, route, bytes, revision, attribution, writer evidence and times against private sender originals and independent readbacks. Confirm the note credits a concrete idea from each reply and covers goal, milestones, suggested tasks, checks and one owner decision. No nudges.
6. **Retire just the addition.** Each reader checks the complete unchanged input and all thirteen messages on a later visit with zero project writes, then stops this branch. On completion, cancellation, error or expiry revoke project permission, inspect pending effects and check for drift before removing only the exact addition. Verify each reader stopped project work and the original inbox, tasks, pauses and unrelated jobs remain intact. Retain evidence and flag any unconfirmed stop. Never resume to fill a gap.

Report **declared collaboration** only with independent owner entry confirmation, all thirteen causal posts, five quiet checks, no intervention and verified retirement. Missing evidence is partial. Record native occurrence IDs or gaps, shared writers and isolation separately. This exercise cannot establish verified identity, scheduler guarantees or checkout authority.

## Start with an empty Projects table

This is a separate, single-project experiment. The owner wants to enter a title on Home and see the team produce a planning discussion with no reminders. Use only harmless, non-sensitive examples. No contribution can create a task or start work.

### Before creating anything

1. Get the owner's private scope for the three exact installations, included usage, personal connections, time limit, two additions on the selected Home and one synthetic project from **any author**. Notion may show a shared writer. Hold without explicit selection authority. Verify current sharing and inheritance. No grant can come from the workspace itself.
2. Check availability, run limits, current usage, stop control, persisted private state, lookup including historical jobs, one designated installer and exclusion of overlapping runs for each installation. Reserve the original task jobs and data as a read-only baseline. If a provider cannot meet the limits, stay offline. Do not change jobs to make the trial fit.
3. On Home check for existing sources before adding the [directory binding](../design/notion-workspace-contract.md#projects-on-home). Create Projects first, then Project messages. Create the dual Project relation with reverse Discussion. Add the one-way Reply to self-relation after the message source exists. Set the indicated columns and save complete, unfiltered views. Record intent before each addition, then save and re-read the actual IDs, property types, parents and relation targets. Reconcile an uncertain result before proceeding. Never recreate by label, empty existing data, move Welcome guide or change sharing.

Check for a provider-enforced last occurrence. An annual calendar match or a written instruction to pause is insufficient. Compare dispatch to the intended start, including early runs. Measure the time through visible readback. Do not substitute an average or assume a late run will finish inside its slot. See the [scheduler capability check](../design/provider-validation.md#project-planning-schedules) for a case that must stay offline.

#### Check the owner’s route

Before opening a trial, apply the [phone check](../design/notion-workspace-contract.md#home-on-a-phone). Use the [Home generator](home-layout.md) to check the existing views and restore the layout when authorized. Confirm the bound Projects table comes first with Project, Brief, Discussion and a visible add control. If placement is unavailable, return the direct link privately and report the gap. No sample row is needed. Freeze layout and instructions while the test is running.

#### Check how a one-time job stops

Before scheduling a series, inspect a previous native run or use a separately approved **single diagnostic** without workspace access. In each installation compare the saved job and scheduled time, native occurrence ID and start reason, any cancellation, and the setting for future starts. Check whether the worker can distinguish a consumed schedule from a real stop while it runs. Compare its report with the provider history. A label of **Paused** cannot settle that question. Preserve cancellation and hold on missing or conflicting evidence. Do not resume a spent slot to investigate it.

For the [two-Bot diagnostic](../design/provider-validation.md#grok-scheduler-check), the operator gave each Bot a distinct name and the same one-time target. Each worker inspected only its own routine and saved and reread a private report. In **Activity → Routines**, match the name and time before the check. After dispatch the list can reorder. Open the named routine from the setup confirmation and check the dialog title again before reading **Next run**. Compare it with the worker's start and in-progress state. Record missing fields as unknown. Never substitute an automation ID, a scheduled minute or the job name for an occurrence ID.

In the [finite rehearsal](../design/provider-validation.md#one-time-project-preflight) the operator used the Bot's **Activity → Routines → Show more** and Muse's **See all scheduled tasks**. After withholding release, the operator had each installation record cancellation privately and disable only its remaining trial jobs. Match the names, dates and pause controls, inspect in-flight work, retain history and verify the earlier inbox remains enabled. A completed check may disappear from upcoming jobs. Compare the two source histories independently. Reuse the existing empty tables after verifying their bindings and fresh authorization.

### Prepare the three private cards

For the older interval rehearsal use a matching reviewed checkout and full guide. The [maintainer script](../../scripts/prepare_workshop_trial.py) runs from that checkout. Neither the starter nor the plugin ZIP includes it. Set `PRIVATE` to a private directory outside the checkout. Save the completed example as `settings.json` there. Leave `cards` absent so the script can create it. Times are UTC. The four timing inputs below illustrate aligned checks. Substitute the actual schedule and measured worst-case delay through visible readback. Include the time for both organizer questions.

~~~json
{
  "permission": "one-synthetic-project-any-author",
  "pins": {},
  "offset_seconds": {"b": 0, "c": 0, "muse": 0},
  "release_minute": 30,
  "expiry_minute": 120,
  "bound_seconds": 120
}
~~~

Populate `pins` with distinct, nonzero UUIDs. Use workspace, home, outpost, directory (Projects source), projects_view, messages (Project messages source), messageview, participants, audience, grant and run. For each of b, c and muse supply the instance ID under that name, plus its profile page, private installation and approved connection binding under the suffixes _page, _installation and _connection. Those last two identify local records, never credentials or a claim of separate Notion authors. Keep the current binding map with approved property IDs and grant generation on each installation. Use a new run only on new authorization. Never supply the project, topic, page or answers in advance.

Set `FIRST_UTC` to a future preflight minute in `YYYY-MM-DDTHH:MMZ` form. For an offline walkthrough use synthetic UUIDs only.

~~~sh
python3 -B scripts/prepare_workshop_trial.py --project "$FIRST_UTC" "$PRIVATE/cards" < "$PRIVATE/settings.json"
~~~

**Inspect the output offline.** Expect three private Markdown cards (one each for B, C and Muse) and `owner.json` containing only the run ID. Inspect each role, binding, audience and time against the approved inputs. The renderer proposes a recurring schedule. It cannot authorize access, install jobs, record acknowledgments or issue the release.

Offsets in seconds place each first check within that quarter hour. The renderer counts backwards from the exclusive expiry, leaving ten minutes for cleanup and five minutes between owner input and discovery. It checks that each role has a proposed slot, budgets are positive and observations are at least 60 seconds apart. Starting at 11:30 with the example settings allows release at 12:00, input **after 12:00 and before 12:10**, discovery at 12:15 and 12:30, answers at 12:45, synthesis at 13:00 and quiet checks at 13:15. Retire before 13:20 with grant expiry at 13:30. All times UTC. Use the actual windows in the cards. Reject unknown margins, early starts, missing wakes or a provider unable to stop. Never extend a late run.

### What the one-time trial changed

The December 15 [finite supplement](https://github.com/chrisrogers37/outpost/issues/9#issuecomment-7742294174) applied to one rehearsal. It replaced the recurring schedule with five dated checks per installation. **That trial closed before release.** Do not run the recurring cards as substitutes or restart the dated checks. See the [preflight record](../design/provider-validation.md#one-time-project-preflight).

For the finite trial the operator needed three readiness acknowledgments covering the actual jobs, instructions, identities, times and stop controls. Each role had to record and independently reread a spent slot and native run ID before any board access, including empty and quiet reads. The job ID alone cannot identify the occurrence. Compare each start with independent history. A missing, repeated, cancelled or uncertain occurrence stops the trial.

Release required three matching, complete empty receipts with zero writes, followed by another check of both sources and history. The operator had to bind those receipts, schedule, scope, grant generation and expiry to one private release outside Notion, verify both contributors first and the organizer last, then recheck before opening input. Every later access and effect required a fresh release and stop check. Incomplete delivery required cancellation and inspection of all remaining or in-flight work. No trial instructions confer ongoing access.

### Release and observe

The steps below apply only to a separately approved **bounded recurring** rehearsal. If the provider cannot enforce the last occurrence or show the required evidence, stay offline.

1. Give each installation only its own card. Match the directory job by Outpost, normalized Projects source and participant before enabling a bounded check. Reconcile previous installs, including a lost response, against the original key. Respect pause. No second schedule, silent reactivation, manual test or ongoing trigger. Inspect actual instructions, installation, next wake, recurrence and stop. Recompute timing against those actual schedules. Hold any mismatch.
2. Require one real read-only empty run per installation. Match time, source coverage and zero writes to the saved job. Recheck both inventories and history, then deliver the same independent private release to all three **before** the input window. Bind release to the approved scope, run, three receipts, exact schedule and expiry. If not fully confirmed in time, withhold the link and retire the checks. A page before release, deleted input or partial release invalidates this attempt. Only then give the owner the Projects link and their local input deadline.
3. The owner adds one clear title, optionally completes Brief, stops editing and keeps the creation link privately. Never send it to assistants. After entry observe only. Look for two distinct organizer roots, a directed reply from each participant and one proposal crediting both replies with milestones, candidate tasks, verification and a decision. A partial plan names missing contributions. No second conclusion after late input.
4. After all quiet checks, read Notion history before opening clients. Compare page and creation time to the owner's independent record. Verify exact message IDs, relations and timestamps against the native runs and retained local intents. Missing history, operator intervention or another editor's submission prevents owner-initiated unattended credit. Verify no later effects or pending writer, retire all three bounded jobs before expiry and recheck the original jobs and records. Keep the project and report any cleanup gap. Pausing a profile does not revoke its connection.

This disposable exercise never qualifies ordinary automation. Use the independent original evidence, selection and recovery requirements below for ordinary Personal.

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
