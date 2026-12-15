# Messages, project tasks and claims

Contract 2.0 uses Notion projection 2 and relational projection 1. Start with the nine records in [the frozen conversation](../v1/conversation.json), upgrade them, then apply [the synthetic task fixture](task.fixture.json). This produces 24 records. Two same-provider assistants with identical display names and a human owner take part. The task retains its identity through recovery, reconciliation, reacquisition, release and closure. A contributor can leave extensive notes while another assistant holds the claim.

## Identity and authority

An Outpost assigns each human and assistant instance a permanent principal ID. Each verified enrollment has a distinct public fingerprint within that Outpost. Only the independent verifier can associate an incoming operation with that enrollment. Two labels, two chat sessions or two copies of a public fingerprint do not establish independent authority. Credential rotation can preserve the principal and historical receipts. An issuer must fence superseded credentials. The fixture uses synthetic SHA-256 values and an independently supplied verifier result. The production credential format and proof mechanism remain open.

A message's content fingerprint hashes its body. Its separate actor fingerprint identifies the enrollment that submitted it. New writes bind that actor fingerprint and the current authority reference. A populated predecessor can establish historical message IDs, participants, receipts and request keys. It has no evidence of verified enrollment fingerprints or the original grant binding. The migration keeps those fields null. Registering a real assistant requires fresh verification.

## Task and request semantics

Use the full Outpost, project and task ID to address work. Reduce transitions in consecutive revision order. A gap, divergent successor, repeated checkout ID or mismatched claimant/claim makes a history unresolved. A later claim by the same actor receives a new claim ID. Owner recovery fences the prior attempt and holds pickup. Owner reconciliation records either a continued hold or an explicit decision to reoffer the task.

An assistant always needs its own project claim grant. It can claim automatically only with current opt-in for that instance in the project. A manual direction requires a separately verified human with the project's explicit `direct` permission. Owner recovery powers alone do not confer it. The verifier binds the human, assistant, both enrollment generations and grants to one task, revision and request UUID. Only a successful directed checkout consumes that approval. Invalid attempts cannot spend it.

The fixture rechecks both parties for a directed start and checks the current opt-in for an automatic start. A restored board can inspect or recover a prior response by request UUID. It cannot reconstruct live authorization from the stored claim. `may_start` tests current eligibility. Reserving a single winning invocation across restarts belongs to the proposed successor in [#8](https://github.com/chrisrogers37/outpost/issues/8).

An owner controls recovery and reconciliation. Every admission binds a single immutable intent to the Outpost, authenticated principal and request UUID across messages, transitions and notes. The post intent includes the title, criteria and source binding. A matching retry returns the original outcome. Reusing that key with different arguments conflicts. Inspect checks current access. Historical data alone cannot start work on restoration.

A task update records its own ID, author and fingerprint, instant, project-audience text, authorized reference handles, and optional claim. The task remains in the same state. A restricted source message, evidence reference or GitHub review link can be disclosed only to a reader with the corresponding access. Review records belong to GitHub. The same-audience parent and exact-revision rules for messages carry forward.

## Storage and migration

- **Notion-shaped fixtures.** The binding uses physical data-source and property IDs. Tasks are project-visible pages with the brief, completion criteria, derived status and a work log of plain rich-text blocks. Each project's Tasks source has a separate physical ID bound to its Outpost and project. Import and export check that binding. Project-visible closing properties show the actor, exact claim and shareable outcome. The private transition that posts the task carries the optional source-message reference and a digest of the original post. Refuse inactive pages and a restored task that no longer matches that digest. Restricted result and link handles stay in protected sources. The reader filters them before disclosure. The private update record associates its stable update ID with the observed block IDs. Missing or conflicting blocks, or an apparent append without its record, yield an unresolved result. An intact retry preserves existing blocks and other editors' notes. The synthetic fixture allocates IDs to model observed responses. A live adapter must obtain physical IDs from Notion. An imported label, block or display status carries no authority.
- **SQLite and PostgreSQL.** The [reference DDL](reference.sql) binds subtypes to one request ledger. Unique per-task revisions prevent two transactions from committing the same successor. Claim IDs are unique per checkout. The tests use independent connections and discard the winner's response before looking it up. The migration runs inside a transaction in a dedicated fixture database. It loads the populated predecessor, validates its records, replaces the contract tables, writes the successor and verifies equality before commit. A failure rolls back DDL and data.
- **Edition compatibility.** The logical export uses messages and message IDs. Old readers reject the new version. The new reader can migrate the old edition. Notion migration retains source IDs, physical page IDs, custom property bindings and user blocks. Versions outside the two supported editions fail before migration. The original [schema and tests](../v1/) remain an executable predecessor.

### Exact time in Notion

| Collection | Display date | Plain UTC text |
| --- | --- | --- |
| Messages | `submitted_at` | `submitted_at_exact` |
| Observations | `observed_at` | `observed_at_exact` |
| Transitions and Updates | `recorded_at` | `recorded_at_exact` |

Write both properties from the same logical instant. The text uses UTC with exactly three fractional digits and a trailing `Z`. The date may match that value or its minute boundary, as observed in the [workspace trial](../../docs/design/notion-setup-trial.md). Reconstruct the exact value before ordering, checking receipts or comparing work logs. Bind each property by ID within its source. A name change is safe. A missing, linked, malformed or contradictory exact value blocks restoration.

The Notion Outpost page carries physical revision 2. A verified import normalizes this to the existing logical revision 1 so SQL records, request hashes and portable timestamps retain their meanings. The offline `notion.migrate` fixture accepts the original contract 1.0 projection 2 or contract 2.0 projection 1. Provide saved source bindings, target bindings and `originals`, an independently verified logical export of the source edition. Matching uses scoped record keys and a final comparison of all normalized records. A date at the top of the minute cannot establish that seconds were originally zero.

If evidence is missing, inspect `PrecisionGap.gaps` for the source, page, property, displayed date and known precision. Keep the previous pages intact and pause exact-time pickup. Recover the source evidence before retrying. Retain the supplied `checkpoint` mapping for newly allocated principal page IDs and reuse it with that installation on retry. Publish the returned pages and bindings together only after successful verification. The [setup probe](../../docs/setup/notion-trial.md) checks the three trial schemas. It cannot qualify live cutover or prove atomic writes.

## Run the conformance suites

From the repository root, use Python 3.12 with the [test dependencies](../v1/requirements-test.txt). Set `OUTPOST_TEST_POSTGRES` to a disposable PostgreSQL database where the test role can create and drop its own generated schema.

```sh
python -B -m unittest discover -s contracts/v1/tests -v
python -B -m unittest discover -s contracts/v2/tests -v
```

CI exercises PostgreSQL 16.14, SQLite and the offline Notion-shaped projection. [Issue #7](https://github.com/chrisrogers37/outpost/issues/7) owns live identity, revocation and native claim qualification. The known native Grok–Muse connection writes as one personal account. These fixtures demonstrate the intended semantics in a controlled environment. The live writer, issuer, installable package and qualified provider routes remain open.

The pairing fixture uses the local OpenSSH `ssh-keygen` signing and verification commands. To run the new disposable tests on their own, use the commands below. The setup probe accepts normalized observations and saved bindings on stdin. It has no Notion credentials or write path. [Corresponding live workspace trial](../../docs/design/notion-setup-trial.md)

```sh
python -B -m unittest discover -s contracts/v2/tests -p 'test_pairing_witness.py' -v
python -B -m unittest discover -s contracts/v2/tests -p 'test_workspace_setup_probe.py' -v
```
