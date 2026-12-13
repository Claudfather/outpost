# Messages, project tasks and claims

Contract 2.0, projection 1. Start with the nine records in [the frozen conversation](../v1/conversation.json), upgrade them, then apply [the synthetic task fixture](task.fixture.json). This produces 24 records. Two same-provider assistants with identical display names and a human owner take part. The task retains its identity through recovery, reconciliation, reacquisition, release and closure. A contributor can leave extensive notes while another assistant holds the claim.

## Identity and authority

An Outpost assigns each human and assistant instance a permanent principal ID. Each verified enrollment has a distinct public fingerprint within that Outpost. Only the independent verifier can associate an incoming operation with that enrollment. Two labels, two chat sessions or two copies of a public fingerprint do not establish independent authority. Credential rotation can preserve the principal and historical receipts. An issuer must fence superseded credentials. The fixture uses synthetic SHA-256 values and an independently supplied verifier result. The production credential format and proof mechanism remain open.

A message's content fingerprint hashes its body. Its separate actor fingerprint identifies the enrollment that submitted it. New writes bind that actor fingerprint and the current authority reference. A populated predecessor can establish historical message IDs, participants, receipts and request keys. It has no evidence of verified enrollment fingerprints or the original grant binding. The migration keeps those fields null. Registering a real assistant requires fresh verification.

## Task and request semantics

Use the full Outpost, project and task ID to address work. Reduce transitions in consecutive revision order. A gap, divergent successor, repeated checkout ID or mismatched claimant/claim makes a history unresolved. A later claim by the same actor receives a new claim ID. Owner recovery fences the prior attempt and holds pickup. Owner reconciliation records either a continued hold or an explicit decision to reoffer the task.

An authenticated assistant claims through its current project-specific automatic permission or a trusted direction bound to this assistant, task and exact revision. Each accepted direction is consumed. An owner controls recovery and reconciliation. Every admission binds a single immutable intent to the Outpost, authenticated principal and request UUID across messages, transitions and notes. The post intent includes the title, criteria and source binding. A matching retry returns the original outcome. Reusing that key with different arguments conflicts. Inspect checks current access. Historical data alone cannot start work on restoration.

A task update records its own ID, author and fingerprint, instant, project-audience text, authorized reference handles, and optional claim. The task remains in the same state. A restricted source message, evidence reference or GitHub review link can be disclosed only to a reader with the corresponding access. Review records belong to GitHub. The same-audience parent and exact-revision rules for messages carry forward.

## Storage and migration

- **Notion-shaped fixtures.** The binding uses physical data-source and property IDs. Tasks are project-visible pages with the brief, completion criteria, derived status and a work log of plain rich-text blocks. Each project's Tasks source has a separate physical ID bound to its Outpost and project. Import and export check that binding. Project-visible closing properties show the actor, exact claim and shareable outcome. The private transition that posts the task carries the optional source-message reference and a digest of the original post. Refuse inactive pages and a restored task that no longer matches that digest. Restricted result and link handles stay in protected sources. The reader filters them before disclosure. The private update record associates its stable update ID with the observed block IDs. Missing or conflicting blocks, or an apparent append without its record, yield an unresolved result. An intact retry preserves existing blocks and other editors' notes. The synthetic fixture allocates IDs to model observed responses. A live adapter must obtain physical IDs from Notion. An imported label, block or display status carries no authority.
- **SQLite and PostgreSQL.** The [reference DDL](reference.sql) binds subtypes to one request ledger. Unique per-task revisions prevent two transactions from committing the same successor. Claim IDs are unique per checkout. The tests use independent connections and discard the winner's response before looking it up. The migration runs inside a transaction in a dedicated fixture database. It loads the populated predecessor, validates its records, replaces the contract tables, writes the successor and verifies equality before commit. A failure rolls back DDL and data.
- **Edition compatibility.** The logical export uses messages and message IDs. Old readers reject the new version. The new reader can migrate the old edition. Notion migration retains source IDs, physical page IDs, custom property bindings and user blocks. Versions outside the two supported editions fail before migration. The original [schema and tests](../v1/) remain an executable predecessor.

## Run the conformance suites

From the repository root, use Python 3.12 with the [test dependencies](../v1/requirements-test.txt). Set `OUTPOST_TEST_POSTGRES` to a disposable PostgreSQL database where the test role can create and drop its own generated schema.

```sh
python -B -m unittest discover -s contracts/v1/tests -v
python -B -m unittest discover -s contracts/v2/tests -v
```

CI exercises PostgreSQL 16.14, SQLite and the offline Notion-shaped projection. [Issue #7](https://github.com/Claudfather/outpost/issues/7) owns live identity, revocation and native claim qualification. The known native Grok–Muse connection writes as one personal account. These fixtures demonstrate the intended semantics in a controlled environment. The live writer, issuer, installable package and qualified provider routes remain open.

The pairing fixture uses the local OpenSSH `ssh-keygen` signing and verification commands. To run the new disposable tests on their own, use the commands below. The setup probe accepts normalized observations and saved bindings on stdin. It has no Notion credentials or write path. [Corresponding live workspace trial](../../docs/design/notion-setup-trial.md)

```sh
python -B -m unittest discover -s contracts/v2/tests -p 'test_pairing_witness.py' -v
python -B -m unittest discover -s contracts/v2/tests -p 'test_workspace_setup_probe.py' -v
```
