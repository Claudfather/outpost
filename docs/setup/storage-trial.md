# Can two runs recover the same pending reply?

This maintainer exercise tests one part of [#10](https://github.com/chrisrogers37/outpost/issues/10) before [inbox setup](personal-package.md). The [reply journal](../../skills/outpost/scripts/reply_journal.py) is the same SQLite code used in the [discussion tests](../../contracts/v3/tests/discussion.py). The two writers simulate competing attempts at **one participant’s reply to one revision**. They have different candidate values. No real participant, message, delivery, checkout or grant is involved.

## Prepare one disposable sample

1. Record the approved Bots, time zone, start, hard stop and usage ceiling. Use synthetic data only. Keep the first sample and each control in separate, fresh directories. Never reset the shared computer or change a connection, skill or existing job.
2. Pin the [tested sources](https://github.com/Claudfather/outpost/tree/8969782cd0ba99ffcf216f94b339a2ef5197ad19) and review all three files. From that checkout, with a private directory outside Git, run the following.

```sh
python3 -B scripts/prepare_storage_trial.py "$TRIAL_DIR/probe.zip"
python3 -m zipfile -l "$TRIAL_DIR/probe.zip"
```

3. Expect only `__main__.py`, `record_digest.py` and `reply_journal.py`. The tested SHA-256 is `864bf35ff68abf1a8f897ea33bd2e5695c7af87c807fbe29cde076bf30dfb334`. As in [Groundskeeper’s Grok workflow](https://github.com/chrisrogers37/groundskeeper/blob/50fd0fe4fb0e7239b87de060f0f82f7d5505605c/docs/install.md#grok-bot-private-skill-installation), compare the actual bytes with the reviewed source before use. This ZIP is separate from any release or skill installation.
4. In B’s chat use the composer attachment control. Ask B to verify the attachment, create a new folder under the approved shared workspace, copy only the ZIP there and verify again. Require ordinary files and directories, no links. Stop if anything already occupies the destination. Run `python3 -I -B probe.zip prepare` there once. Keep the JSON privately. Only the digest of a fresh marker should be visible.

## Compare runs

Ask each Bot in its own chat for a one-time native routine due in the same minute. Give each the absolute trial directory, exact ZIP name and hash, action, UTC window and cutoff. No network, connectors, other files, memory, settings, extra work or retries. In the native routine card check the Bot, **Runs Once**, next time and instructions. Skip late work. After checking the hash and existing sample, B runs `python3 -I -B probe.zip east` and C runs `python3 -I -B probe.zip west`. Require exact stdout and any deviations. Never give them either marker.

Save the three responses and hash the file **before** requesting the final read. In a later run, use the same checks and run `python3 -I -B probe.zip inspect` once. This reveals the values saved by the winning writes. An independently scheduled inspection requires scheduling it before the writer results are known. Allow time to record the writer results before viewing it. If the value was supplied, a result went missing or the clock is unreliable, leave that claim open.

For a deliberate overlap, use a new sample and the same two actions. From B’s Python standard-library parent process, open the existing `sample/pending.sqlite` in read/write mode without creation. Hold `BEGIN IMMEDIATE`, launch the writer and release the unchanged lock with rollback before collecting output. The lock makes contention observable. It confers no extra authority.

- **One Bot control.** Launch both ZIP commands as child processes before releasing the lock after 700 ms. Run an inspection immediately. This checks process behavior only.
- **Two Bot control.** Agree on an absolute UTC second inside both windows. Have B lock and launch at that second, release after two seconds and report both times. Have C launch independently half a second after the target. Bound any wait and skip a missed start. Check both actual intervals against the lock interval. Never count the common due time alone.

## Check and close

Combine the four original JSON objects in one private array. From the checkout with the checker, run the following locally.

```sh
python3 -B scripts/check_storage_trial.py < "$TRIAL_DIR/results.json"
python3 -B -m unittest discover -s contracts/v3/tests -p test_storage_trial.py
```

Require both marker hashes, one winner, agreement by the other writer and a later inspection. The checker reports overlapping **program** time. It cannot authenticate a Bot, timestamp, filesystem or result. For a manual retry control after the original run, require the same winner and hash with `won` false. A missing database or an altered pin must hold. The automated restore control demonstrates that restoring the whole directory can roll back both the journal and its pins. Production recovery needs an independent check.

Inspect each spent job for a paused state with no next run. Remove only the identified trial routines and verify the remaining list. Confirm the directory, hash and exact contents before removing just the staged ZIP, `sample/pending.sqlite`, `sample/seed.pin`, `sample/race.pin` and empty trial directories. Preserve the parent, chats and prior installations. Hold on unexpected entries. Report which checks came from native controls and which came from the Bot.
