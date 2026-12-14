# Can a recurring inbox find a new task?

Use this maintainer rehearsal on an **existing, disposable Personal project**. Each enrolled participant saves its own role and project map in a recurring native job. After installation the operator introduces one new creative brief in Notion. The team should discover it, ask questions, reply, compose something useful and then stop posting on subsequent checks.

This tests discovery with known roles, a title prefix and one permitted sequence. It leaves the standard starter on demand. A schedule can remember instructions without enforcing them. Keep the [Personal trigger checks](notion-trial.md#before-any-personal-trigger) for any general rollout.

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
