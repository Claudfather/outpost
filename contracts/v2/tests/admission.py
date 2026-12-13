"""Single-writer conformance oracle for authenticated operations, with a separate test authority."""

from copy import deepcopy
from dataclasses import dataclass, field

from model import TASK_KEY, TASK_OPERATIONS, key, receipt, reduce_task, validate


class Unavailable(PermissionError):
    pass


class Conflict(ValueError):
    pass


@dataclass
class Authority:
    # These are supplied by the verifier and owner, never by a board record.
    bindings: dict = field(default_factory=dict)  # (outpost, principal) -> current fingerprint
    grants: dict = field(default_factory=dict)  # (outpost, project, principal) -> authority_ref
    generations: dict = field(default_factory=dict)  # verified enrollment generation for each principal
    verbs: dict = field(default_factory=dict)  # verified grant -> permitted mutation operations
    owners: set = field(default_factory=set)
    automatic: set = field(default_factory=set)
    directions: set = field(default_factory=set)  # (outpost, project, task, principal, revision)
    visible_links: set = field(default_factory=set)  # (outpost, project, principal, reference)

    def actor(self, scope, verified):
        tenant, project = scope[:2]
        principal, fingerprint = verified
        grant = tenant, project, principal
        same_fingerprint = [p for (o, p), f in self.bindings.items() if o == tenant and f == fingerprint]
        if not fingerprint or same_fingerprint != [principal] or grant not in self.grants:
            raise Unavailable("unavailable")
        return grant


class Board:
    def __init__(self, records, authority):
        validate(records)
        self.records = deepcopy(records)
        self.authority = authority
        self.confirmed_here = {}

    def grant(self, scope, verified):
        grant = self.authority.actor(scope, verified)
        if not any(
            p["outpost_id"] == grant[0]
            and p["principal_id"] == verified[0]
            and p["fingerprint"] == verified[1]
            for p in self.records["principals"]
        ):
            raise Unavailable("unavailable")
        if any(
            p["outpost_id"] == grant[0] and p["instance_id"] == verified[0] and p["state"] != "active"
            for p in self.records["participants"]
        ):
            raise Unavailable("unavailable")
        return grant

    def task(self, scope):
        return next((t for t in self.records["tasks"] if key(t, TASK_KEY) == scope), None)

    def state(self, scope):
        return reduce_task(
            self.task(scope), [t for t in self.records["transitions"] if key(t, TASK_KEY) == scope]
        )

    def find(self, grant, request_id, *, across_projects=False):
        tenant, project, actor = grant
        for table in ("messages", "transitions", "updates"):
            for row in self.records[table]:
                if row["outpost_id"] != tenant or row["request_id"] != request_id:
                    continue
                task = self.task(key(row, TASK_KEY)) if row.get("action") == "post" else None
                r = receipt(table, row, task)
                if r["actor_id"] == actor:
                    if r["project_id"] != project and (
                        not across_projects or (tenant, r["project_id"], actor) not in self.authority.grants
                    ):
                        raise Unavailable("unavailable")
                    return r
        return None

    def inspect(self, scope, verified, request_id):
        r = self.find(self.grant(scope, verified), request_id)
        if r is None:
            raise Unavailable("unavailable")
        return r["target_id"]

    def submit_task(self, command, verified):
        """Check the wire envelope against current independent authority before admitting its record."""
        TASK_OPERATIONS.validate(command)
        tenant, project, principal, generation = key(
            command, ("outpost_id", "project_id", "principal_id", "generation")
        )
        if verified[0] != principal or self.authority.generations.get((tenant, principal)) != generation:
            raise Unavailable("unavailable")
        op = command["op"]
        if op == "inspect":
            return self.inspect((tenant, project), verified, command["request_id"])
        if op not in ("task_post", "task_transition", "task_update"):
            raise ValueError("expected task mutation or inspect")
        new_task = command["record"] if op == "task_post" else None
        row = command["transition"] if new_task is not None else command["record"]
        if key(row, ("outpost_id", "project_id", "actor_id")) != (tenant, project, principal):
            raise Unavailable("unavailable")
        return self.apply("updates" if op == "task_update" else "transitions", row, verified, new_task)

    def apply(self, table, row, verified, new_task=None):
        grant = self.grant((row["outpost_id"], row["project_id"]), verified)
        r = receipt(table, row, new_task)
        if r["actor_id"] != verified[0]:
            raise Unavailable("unavailable")
        previous = self.find(grant, row["request_id"], across_projects=True)
        if previous:
            if previous != r:
                raise Conflict("request conflict")
            return previous["target_id"]
        if row["authority_ref"] != self.authority.grants[grant] or row["actor_fingerprint"] != verified[1]:
            raise Unavailable("unavailable")
        if r["operation"] not in self.authority.verbs.get(grant, ()):
            raise Unavailable("unavailable")
        if table == "messages":
            if (row["outpost_id"], row["project_id"], row["recipient_id"]) not in self.authority.grants:
                raise Unavailable("unavailable")
        references = row.get("links", [])
        if row.get("result_ref"):
            references = [row["result_ref"]]
        if any((*grant, ref) not in self.authority.visible_links for ref in references):
            raise Unavailable("unavailable")
        candidate = deepcopy(self.records)
        direction = None
        action = row.get("action")
        if action == "post":
            if new_task is None or key(new_task, TASK_KEY) != key(row, TASK_KEY):
                raise ValueError("missing task")
            if new_task["source_message_id"] and not self.can_read_source(new_task, verified[0]):
                raise Unavailable("unavailable")
            candidate["tasks"].append(deepcopy(new_task))
        elif new_task is not None:
            raise ValueError("unexpected task")
        if action == "claim":
            who = next(
                p
                for p in candidate["principals"]
                if key(p, ("outpost_id", "principal_id")) == (grant[0], grant[2])
            )
            if (who["kind"] == "human") != (row["claim_mode"] == "human"):
                raise Unavailable("unavailable")
            if who["kind"] == "assistant":
                if row["claim_mode"] == "directed":
                    direction = (*key(row, TASK_KEY), verified[0], row["expected_revision"])
                    if direction not in self.authority.directions:
                        raise Unavailable("unavailable")
                elif row["claim_mode"] != "automatic" or grant not in self.authority.automatic:
                    raise Unavailable("unavailable")
        if action in ("recover", "reconcile") and grant not in self.authority.owners:
            raise Unavailable("unavailable")
        candidate[table].append(deepcopy(row))
        validate(candidate)
        self.records = candidate
        if direction:
            self.authority.directions.remove(direction)
        if action == "claim":
            self.confirmed_here[key(row, TASK_KEY)] = (
                row["claim_id"],
                verified[0],
                self.authority.grants[grant],
                verified[1],
            )
        elif action in ("recover", "release", "close"):
            self.confirmed_here.pop(key(row, TASK_KEY), None)
        return r["target_id"]

    def may_start(self, scope, verified, claim):
        grant = self.grant(scope, verified)
        state = self.state(scope)
        return (
            state.claim == claim
            and state.holder == verified[0]
            and "claim" in self.authority.verbs.get(grant, ())
            and self.confirmed_here.get(scope)
            == (claim, verified[0], self.authority.grants[grant], verified[1])
        )

    def can_read_source(self, task, actor):
        return any(
            m["outpost_id"] == task["outpost_id"]
            and m["project_id"] == task["project_id"]
            and m["message_id"] == task["source_message_id"]
            and m["revision"] == task["source_revision"]
            and actor in (m["sender_id"], m["recipient_id"])
            for m in self.records["messages"]
        )

    def view(self, scope, verified):
        grant = self.grant(scope, verified)
        task = self.task(scope)
        if task is None:
            raise Unavailable("unavailable")
        state = self.state(scope)
        result = dict(
            title=task["title"],
            criteria=task["criteria"],
            state=state.status,
            holder=state.holder,
            reconciliation_required=bool(state.held_claim),
            revision=state.revision,
            updates=[],
        )
        if self.can_read_source(task, verified[0]):
            result.update(
                source_message_id=task["source_message_id"], source_revision=task["source_revision"]
            )
        if state.closed_by:
            result.update(
                closed_by=state.closed_by, closing_claim=state.closing_claim, outcome=state.outcome
            )
        if state.result and (*grant, state.result) in self.authority.visible_links:
            result["result_ref"] = state.result
        updates = (u for u in self.records["updates"] if key(u, TASK_KEY) == scope)
        for u in sorted(updates, key=lambda u: (u["recorded_at"], u["update_id"])):
            note = {k: u[k] for k in ("update_id", "actor_id", "recorded_at", "claim_id", "body")}
            note["links"] = [link for link in u["links"] if (*grant, link) in self.authority.visible_links]
            result["updates"].append(note)
        return result
