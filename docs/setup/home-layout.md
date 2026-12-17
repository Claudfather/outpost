# Regenerate Outpost Home

In a connected checkout, ask **`$outpost-home restore my Outpost Home in Notion`** in Codex or **`/outpost-home restore my Outpost Home in Notion`** in Claude Code. The [repo skill](../../.claude/skills/outpost-home/SKILL.md) prepares the private inputs, runs the generator, uses your existing Notion connection for the requested changes and checks the result. Ask for a check to see drift without writes.

The [Home v1 contract](../../contracts/v3/home-layout.json) controls the order of existing inline tables, navigation, guidance, headings, displayed columns, widths, wrapping and sorting. It starts with the real Projects table. Keep the Project title first and wrapping off so a long brief doesn't fill the phone screen. **What changed** is a preserved region for human updates and links. Regeneration neither writes summaries nor certifies that a recap is current.

This layout fits a [directory-enabled Home](../design/notion-workspace-contract.md#projects-on-home) with one Welcome guide and five inline views. The Tasks shortcut opens the guide's source database. Its linked view on Home has a different block ID. Both must use the same data source. The four-source setup without Projects still works independently. Set up missing sources separately. No view may be used as an access boundary.

## Local command

From the repository root, preview without any private data.

```sh
python3 -B scripts/outpost_home.py preview
```

For a bound page, use Python 3.12 and a private directory outside Git. The generator runs offline. The connected skill handles live writes.

```sh
umask 077
D=$(mktemp -d)
# Prepare binding.json and snapshot.json in "$D" as described below.
python3 -B scripts/outpost_home.py check --binding "$D/binding.json" --snapshot "$D/snapshot.json"
python3 -B scripts/outpost_home.py regenerate --binding "$D/binding.json" --snapshot "$D/snapshot.json" --output "$D/proposed"
```

`check` returns 0 for a match, 1 for repairable drift and 2 for a hold. `regenerate` creates a new directory with the complete Notion body in `Home.md` and the minimal ordered connector arguments in `changes.json`. An empty array means no writes. Keep both private. Never paste the rendered body over Home.

## Capture the inputs

The setup operator selects the owner's workspace and verifies the selected parent, Home, guide, audience and approved source map. Use the existing private binding on repeat runs. For a first capture, reconcile the owner's setup with the actual parent, data sources and view IDs. Never adopt a new target merely because its title matches. Keep the binding separate from the live snapshot.

1. In `binding.json` store `version` as 1 and `root` (immediate parent), `home`, `guide` and `tasks_database` (original under the guide) as bare UUIDs. Add `tables`, keyed by the five keys in the contract's `views`. Each value is an object with `block` (inline database ID), `source` (data source ID) and `view` (saved view ID), also bare UUIDs. Each Home database must have one saved table view. Keep connection credentials out of these files.
2. Use Notion **fetch** on each pinned ID, in the same workspace. In `snapshot.json` store the exact **text field** of each decoded fetch result. Keep the full page wrapper and child tags. The keys are `home`, `tasks_database`, `databases` and `views`. The last two are objects keyed like `tables`. Fetch each inline database by block ID and each saved view separately by `view://<uuid>` to include wrapping. No row queries are needed.
3. Before a live restore, verify the same audience can see all displayed fields. Resolve missing access, partial reads, unknown blocks outside the activity region, extra views, filters or mismatched sources before proceeding. Do not clear filters to make the check pass. For a new layout on an existing page, the six existing child tags alone are enough. Otherwise preserve everything between the two contracted headings.

The [offline tests](../../contracts/v3/tests/test_home_layout.py) provide synthetic inputs. When editing the contract, keep any replaced managed copy in `previous_blocks` for migration and test both the old and new layout. Run `python3 -B -m unittest discover -s contracts/v3/tests -p test_home_layout.py`.

## After a restore

The connector can apply a view update separately from the page edit. A concurrent edit or interruption can leave partial changes. Use a new snapshot and output directory, then inspect only the remaining differences. Preserve the before-state privately until you verify references, activity and [phone navigation](../design/notion-workspace-contract.md#home-on-a-phone). Remove temporary snapshots and proposals when finished. Keep the approved binding privately for the next run. No project, message, enrollment, permission or monitor is created by this process.
