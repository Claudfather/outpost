# Rehearse one reply reservation

Outpost Personal 0.2.0 includes a small Python command with the [installed skill](../../skills/outpost/SKILL.md). It checks one proposed reply against an independently supplied approval. It has no API for reading Notion, sending messages or starting jobs. The standard-library CLI and optional local MCP tool call the same function.

## What the launcher supplies

In a disposable directory, [the test launcher](../../contracts/v3/tests/test_installed_reply.py) takes a question and a declared reply from the v3 fixture, checks the pair, thread, task, revision and operation, then creates the following outside the package.

- **Assistant state** contains the [existing SQLite journal](../../skills/outpost/scripts/reply_journal.py). Initialize it only on fresh controlled setup. Keep the full original intent privately on the trusted side. The helper needs only the ID and hashes.
- **Owner state** contains a synthetic approval for one exact request and a five-minute expiry. The launcher binds the edition, project, receiving instance, installation, writer and audience. Its binding fingerprint is a comparison value. The approval starts in the explicit `ready` state. An absent record cannot grant access.
- **Request** contains `op` (`reserve` or `inspect`), `outpost_id`, `project_id`, `recipient_id`, `message_id`, `revision`, `question_sha256`, `reply_id` and `reply_sha256`. Hash the exact canonical v3 question and submission. Use the original question’s ID, revision and recipient. Extra properties, including paths and authority inputs, are refused.

The owner supplies the two absolute paths and the binding at process launch. Only the request comes from the caller. The reservation key comprises the Outpost, project, respondent, question, revision and answer step. Changing the reply ID does not open another step.

Before committing the journal, a conditional owner update consumes the current approval and saves the intended fingerprint. The helper then reopens the journal and checks the committed result against independent evidence. Only the first confirmed reservation returns `reserved`. Repeating or inspecting the same saved step returns `pending`. Both leave delivery unknown. Invalid requests and missing or expired approval return `denied`. Lost state, an unconfirmed commit or conflicting readback returns `hold`. Inspect never consumes an approval.

## Run locally

Use a disposable environment with Python 3.12, SQLite 3.38 or newer and the existing test dependencies. From the repository root run the checks below. The second pair uses the optional [official MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) and a local subprocess. No account or persistent service is needed.

```sh
python3 -m pip install -r contracts/v1/requirements-test.txt
python3 -B -m unittest discover -s contracts/v3/tests -p test_installed_reply.py -v
python3 -m pip install -r contracts/v3/requirements-mcp.txt
python3 -B -m unittest discover -s contracts/v3/tests -p test_reply_mcp.py -v
```

For a [verified disposable installation](personal-package.md), point the launcher at its actual installed root. The command below reads a single JSON request on standard input. Exit 0 means reserved or pending. Exit 1 means denied or held. Treat any unexpected response or process failure as unresolved.

```sh
python3 -I -B "$INSTALL/skills/outpost/scripts" \
  --owner "$OWNER/approvals.sqlite" --journal "$ASSISTANT/pending.sqlite" \
  --binding "$BINDING" < "$TRIAL/request.json"
```

To test MCP, the launcher appends `--mcp` and uses stdio instead of the JSON redirect. Discover exactly one tool, `outpost_reply`, then pass the same object as its `request` argument. Check a different project and a task claim first. Require denial with no state change. Reserve, inspect, retry and repeat from a fresh CLI process. Restore the assistant directory alone and require a hold. Revoke the synthetic approval and require denial. Delete the disposable environment after inspection.

## Repeat the two-Bot check

Use disposable Bots and existing usage only within the approved trial window. Keep the sample separate from the installed guide. Never attach personal settings or live approvals.

1. In a fresh local directory, use `unpack(root / "package", package_skill.build())` and `owner, journal, binding, request = provision(root)` from the [test launcher](../../contracts/v3/tests/test_installed_reply.py). Before any run, set the synthetic row’s expiry to the approved UTC cutoff in Unix seconds. Copy the initial journal to `restore/pending.sqlite`. Save the binding as `binding.txt` without a newline, the request as `two.json` and a copy with only `project_id` replaced by the message ID as `one.json`.
2. ZIP only those 19 files. Keep a separate local copy. Record SHA-256 for the ZIP, package and full tree. For each tree, sort by relative POSIX path and hash the UTF-8 concatenation of each file’s lowercase SHA-256, two spaces, relative path and newline. Run the sequence below on the local copy first and retain the resulting approval fingerprint privately.
3. In B’s chat use **Composer actions → Attach files**. Supply the ZIP digest and require a fresh folder, the expected file list, no links or extras and a matching package digest. Ask B to run the command above on `one.json` then `two.json` using `assistant/pending.sqlite`. Check status, exit code, package digest, final tree digest and saved approval fingerprint before continuing. Stop on any unexplained difference.
4. In C’s chat require the same final tree, owner and binding. Ask C to run `two.json` first with the shared journal, then with `restore/pending.sqlite`. Compare both outputs with your local results. Verify the tree stayed unchanged. Neither check may reserve again.
5. Have B recheck the exact final tree, remove only the disposable files and empty trial folders, and confirm the parent remains. Record any retained attachment. Do not reset the computer or change the installed guide, connectors or schedules.

## Observed results

On December 13, 2026 the official Python SDK 1.30.0 launched the copy installed by Codex CLI. The tool denied a claim and a different project, reserved one step and returned pending on inspection and retry. Claude Code’s installed copy saw the same step pending by CLI. Restoring the assistant directory alone caused both to hold. Expiring the approval caused both to deny. The isolated suite also restored only the owner copy and tested simultaneous callers with shared and separate journals.

On Grok, B and C ran the CLI from a staged copy. The [two-Bot trial](../design/provider-validation.md#packaged-reply-check-on-grok) records the four results and cleanup.

## Limits

The launcher simulates a trusted integration. There is no issuer, protected provider storage, verified participant or automatic reply in this exercise. The host must keep approval state current across journal restores and guard both paths and the launcher. A simultaneous restore of both stores can still erase the evidence. A local tool cannot restrict an assistant’s separate connector or filesystem access. See the [threat model](../design/security.md#personal-helper-boundary). Leave recurring monitoring off.
