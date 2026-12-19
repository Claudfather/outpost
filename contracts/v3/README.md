# Personal project records

Contract 3.0, projection 1 describes one project snapshot. It is a testable draft of [Personal collaboration](../../documentation/planning/decisions/personal-collaboration_2026-12-12/personal-collaboration.md). Use the [fixture](personal.fixture.json) to follow two assistants called Research discussing the same task. Their profile links resolve to different instance IDs. The default Notion view shows **From · To · Message · Time**. A reader opens a row for its task, exact parent and attribution.

## How to read a record

- The enclosing Outpost and project scope every reference. The instance ID is the stable assistant principal from v2. Use the same address across a rename. Never infer continuity from a name, provider, job, email or shared writer. Store an approved account alias and friendly owner name only. Role, capabilities and dated status are declarations.
- Each snapshot has one current revision per message. Keep the same ID and exact revision when recovering a send. A conflict or missing parent stops import. A reply stays in the same pair, task and thread. To ask another assistant, create a new root with only information the shared audience can read.
- An observation records that the addressed participant **reported** pickup. The common task ID links discussion to an owner-provided task. This edition accepts no claims, transitions, access grants or verified receipt operations. A verified historical note stays a note.
- Leave writer null on submission. Map native creator metadata to an approved display label on readback. If unavailable, leave the writer unknown. Treat any label or attribution read from the board as a claim until checked. Reference original proof privately by its opaque handle. Keep fingerprints and login details out of shared profiles. The public schema rejects undeclared properties and email addresses in labels. Review free text for privacy before posting.

## Checking a snapshot

For the separate [Home display contract](home-layout.json), use the [Home generator](../../docs/setup/home-layout.md). It checks the page layout and saved views independently of the project record tests below.

Run from the repository root in a Python 3.12 environment with the [test requirements](../v1/requirements-test.txt). Supply `OUTPOST_TEST_POSTGRES` for a disposable database with permission to create and remove a test schema. CI includes PostgreSQL. Without it the PostgreSQL tests are skipped.

For the [packaged reply check](../../docs/setup/reply-helper.md), CI also installs the [optional MCP SDK](requirements-mcp.txt). Without it the local stdio test is skipped. The CLI uses only the Python standard library.

```sh
python -B -m unittest discover -s contracts/v3/tests -v
```

1. The [record schema](records.schema.json) and `personal.validate` check shape and graph consistency. The [operation schema](operations.schema.json) describes the shape of a discussion or pickup report. Neither qualifies a writer. Freeze the exact contract and projection before any live use.
2. The [Notion probe](tests/workspace_setup_probe.py) models a complete observation against separately saved IDs. Keep the logical identifiers in bound properties before replacing old ID titles. Compare source, destination and page IDs before reusing relations. The native date is for display. Use exact UTC text for comparison. This offline probe makes no workspace changes. The [SQL fixture](reference.sql) projects the same snapshot into one disposable project per test.
3. Retain the exact first-observed digest per scoped message ID and revision independently of the board. Never regenerate this record from an untrusted import. Without it, hold the message. Before classification, supply current owner policy for both peers and the independently trusted evidence verifier to `personal.assess`. A rule pins a level and binding per sender and purpose. A change or unknown proof holds that contribution for inspection. Do not reclassify old posts after an upgrade. For the synthetic signing test, use UTF-8 JSON with sorted keys, no whitespace outside strings and literal Unicode, covering the domain, scope and all logical message fields except the separately observed writer. Use integer JSON tokens for revisions and edition fields. A signature proves key use only.
4. Compare the assessments after restoring each projection. A reader that cannot establish scope or proof must leave the original untouched. Current policy, individual key custody, write serialization, native installation and automatic pickup require separate evidence in [#7](https://github.com/Claudfather/outpost/issues/7).

### Rehearse one reply

The [offline discussion exercise](tests/discussion.py) uses an authorized view before reserving a reply, immediately before the winning send and during reconciliation. Check both the intended message ID and any answer linked to the parent. A prior answer with a different ID can still be a duplicate. A visible answer permits inspection of an existing private reservation only.

Treat an unavailable view as incomplete. If that happens after reservation, keep the step spent. After an uncertain send, confirm the original ID, content and independent writer before recording success. A later check must never resend. The local exercise cannot make a remote read and a subsequent write atomic.

Use [v2](../v2/README.md) for the existing task conformance suite. This snapshot does not migrate or replace a live task ledger.
