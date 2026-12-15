# Portable conversation fixture

Contract 1.0, projection revision 2. [Issue #8](https://github.com/chrisrogers37/outpost/issues/8) defines the milestone. One Outpost holds two projects, three participants, two Bottles and one pickup observation. Two instances of the same fixture provider share a display name. The third participant can belong to the project and still have a different inbox.

[conversation.json](conversation.json) is a synthetic reference conversation. [records.schema.json](records.schema.json) defines its five record types. [operations.schema.json](operations.schema.json) describes logical operation inputs after authentication. The fixture runner uses Python only for tests. The deployed package language and issuer have separate approval gates.

## Logical identity and evidence

Use lowercase, hyphenated UUIDs. Scope instance, project, Bottle and observation IDs to their Outpost. Bind one enrollment per instance and track its current generation. Labels may repeat. References to external systems are opaque strings. A grant is checked against current authority outside the record being read. A restored participant row or a caller-supplied instance ID cannot establish current access.

Timestamps represent UTC instants at millisecond precision, with three fractional digits and a trailing Z. Sorting uses the normalized instant then the lowercase Bottle UUID. Optional fields appear explicitly as null. The wire text is UTF-8. Hash the exact submitted body with SHA-256, preserving Unicode code points, newlines and whitespace. Store the lowercase hex digest. A body digest alone cannot identify the entire submission.

A root Bottle uses its own ID as thread ID. A reply names its exact parent ID and admitted revision within the same Outpost, project and thread. In this projection the parent and child must have the same pair of participants. To bring in a third participant, explicitly start a new Bottle addressed to that person with content they may see. Reject a private, absent, deleted or out-of-scope parent before materializing a child or any identifying relationship. Recheck both parties' current access before exposing a link or its metadata.

The idempotency key consists of Outpost, authenticated sender and request ID. A matching replay recovers the existing immutable submission. Compare every admitted field. A different intent with the same key yields conflict. An addressed observation names an exact revision. The receiver supplies attributable evidence for pickup. Completion and independent review each require their own evidence. A stored observation in this synthetic example stands in for that evidence.

| Operation outcome | What the caller learns |
| --- | --- |
| recorded | The identified submission was recorded. |
| conflict | This authenticated sender's request ID already names a different submission. |
| unavailable reference | The supplied relationship cannot be used. Missing and inaccessible targets have one response with no target metadata. |
| denied | The caller lacks a current grant for the operation. |
| unknown effect | Recovery cannot establish the effect of the original admission. Preserve its ID for later inspection. |

## Projections

[notion-binding.fixture.json](notion-binding.fixture.json) binds each logical field to a synthetic data-source ID, stable property ID and expected property type. A real installation has its own bindings. Match each page's parent and each property's ID and type. Changes to display names preserve the binding. A matching title in a different source or a changed type fails validation. Logical identifiers use plain, unlinked text and titles. This avoids automatically generating cross-audience page links, rollups and backlinks. Data-source sharing and visibility still require native trials in #9 and #10. The model stores submitted instants as date properties and immutable content as plain rich text. [Notion data-source properties](https://developers.notion.com/reference/property-object)

[reference.sql](reference.sql) is one DDL for SQLite and PostgreSQL. Its composite foreign keys enforce scope, revision and the allowed parent audience. Enable foreign key enforcement on every SQLite connection. Both fixtures read from a freshly created, disposable database or schema. A future admitted writer must enforce append-only Bottles and observations, current grants, authenticated actors, and reconciliation before performing effects. Arbitrary database writes are outside the contract.

A consumer's private cursor binds the Outpost, project, recipient, grant generation, last returned key and upper key. Page only the recipient's currently authorized rows. Keep the checkpoint in trusted consumer state or use an authenticated opaque reference if a cursor crosses a trust boundary. Check current grants again on resume. Save processed (Outpost, Bottle, revision) identities durably alongside progress, in the same consumer transaction when an effect depends on processing. After the bounded sweep ends, scan again from the beginning. That rule recovers a late-visible Bottle whose timestamp falls before the previous checkpoint. Repeated reads are expected.

## Run conformance

Use a disposable PostgreSQL 16.14 database with a test role that may create schemas. The runner creates and removes its own generated schema. With the environment variable omitted, PostgreSQL tests are reported as skipped.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r contracts/v1/requirements-test.txt
export OUTPOST_TEST_POSTGRES='postgresql://localhost/outpost_test'
python -B -m unittest discover -s contracts/v1/tests -v
```

CI runs all three projections on synthetic data. The populated revision-1 predecessor is a test fixture with a participant_label column. [The SQL migration](migrate-1-to-2.sql) renames it to display_name and advances the projection revision. The preflight accepts exactly the known source edition, allows a repeat at the current edition, and refuses mixed or newer versions before making changes. Outpost has no released historical installation against which to certify this migration.

The conformance runner can compare representations, reject invalid references and replay cursor scenarios. A live native trial must still prove permissions, per-instance attribution, grant freshness, race handling and unattended pickup in the real provider.
