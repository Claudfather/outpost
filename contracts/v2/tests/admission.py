"""Single-writer conformance oracle for authenticated operations, with a separate test authority."""

from copy import deepcopy
from dataclasses import dataclass, field

from model import POSITIVE, TASK_KEY, TASK_OPERATIONS, UUID, key, receipt, reduce_task, validate


class Unavailable(PermissionError):
    pass


class Conflict(ValueError):
    pass


@dataclass(frozen=True)
class Permission:
    verified: tuple
    generation: int
    authority_ref: str


@dataclass(frozen=True)
class Direction:
    scope: tuple
    expected_revision: int
    claimant: Permission
    director: Permission


@dataclass
class Authority:
    # These are supplied by the verifier and owner, never by a board record.
    bindings: dict = field(default_factory=dict)  # (outpost, principal) -> current fingerprint
    grants: dict = field(default_factory=dict)  # (outpost, project, principal) -> authority_ref
    generations: dict = field(default_factory=dict)  # verified enrollment generation for each principal
    verbs: dict = field(default_factory=dict)  # verified grant -> permitted mutation operations
    humans: set = field(default_factory=set)  # independently verified (outpost, principal)
    owners: set = field(default_factory=set)
    automatic: set = field(default_factory=set)
    directions: dict = field(default_factory=dict)  # (outpost, instance, request UUID) -> Direction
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

    def grant(self, scope, verified, *, kind=None):
        grant = self.authority.actor(scope, verified)
        if not any(
            p["outpost_id"] == grant[0]
            and p["principal_id"] == verified[0]
            and p["fingerprint"] == verified[1]
            and (kind is None or p["kind"] == kind)
            for p in self.records["principals"]
        ):
            raise Unavailable("unavailable")
        if any(
            p["outpost_id"] == grant[0] and p["instance_id"] == verified[0] and p["state"] != "active"
            for p in self.records["participants"]
        ):
            raise Unavailable("unavailable")
        return grant

    def _permission(self, scope, verified, kind, verb):
        grant = self.grant(scope, verified, kind=kind)
        actor = scope[0], verified[0]
        generation = self.authority.generations.get(actor)
        if (
            not POSITIVE.is_valid(generation)
            or (kind == "human") != (actor in self.authority.humans)
            or verb not in self.authority.verbs.get(grant, ())
        ):
            raise Unavailable("unavailable")
        if kind == "assistant" and not any(
            (p["outpost_id"], p["instance_id"]) == actor and p["generation"] == generation
            for p in self.records["participants"]
        ):
            raise Unavailable("unavailable")
        return Permission(verified, generation, self.authority.grants[grant])

    def direct(self, scope, verified, instance, generation, expected_revision, request_id):
        """The human approves one request. The instance must still authenticate at checkout."""
        UUID.validate(request_id)
        POSITIVE.validate(generation)
        POSITIVE.validate(expected_revision)
        director = self._permission(scope, verified, "human", "direct")
        target = instance, self.authority.bindings.get((scope[0], instance))
        claimant = self._permission(scope, target, "assistant", "claim")
        state = self.state(scope)
        if (
            generation != claimant.generation
            or state.revision != expected_revision
            or state.status != "open"
            or state.held_claim
        ):
            raise Unavailable("unavailable")
        request = scope[0], instance, request_id
        direction = Direction(scope, expected_revision, claimant, director)
        if self.find((*scope[:2], instance), request_id, across_projects=True):
            raise Conflict("request conflict")
        if self.authority.directions.setdefault(request, direction) != direction:
            raise Conflict("direction conflict")

    def _claim_permission(self, scope, verified, mode, direction):
        kind = "human" if mode == "human" else "assistant"
        claimant = self._permission(scope, verified, kind, "claim")
        if mode == "directed":
            director = direction.director
            if (
                direction.claimant != claimant
                or self._permission(scope, director.verified, "human", "direct") != director
            ):
                raise Unavailable("unavailable")
        elif mode == "automatic":
            if (*scope[:2], verified[0]) not in self.authority.automatic:
                raise Unavailable("unavailable")
        elif mode != "human":
            raise Unavailable("unavailable")
        return claimant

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
        action = row.get("action")
        request = grant[0], verified[0], row["request_id"]
        direction = self.authority.directions.get(request)
        if direction and not (
            table == "transitions" and action == "claim" and row["claim_mode"] == "directed"
        ):
            raise Unavailable("unavailable")
        if action == "post":
            if new_task is None or key(new_task, TASK_KEY) != key(row, TASK_KEY):
                raise ValueError("missing task")
            if new_task["source_message_id"] and not self.can_read_source(new_task, verified[0]):
                raise Unavailable("unavailable")
        elif new_task is not None:
            raise ValueError("unexpected task")
        if action == "claim":
            scope = key(row, TASK_KEY)
            mode = row["claim_mode"]
            if mode == "directed":
                if (
                    direction is None
                    or direction.scope != scope
                    or direction.expected_revision != row["expected_revision"]
                ):
                    raise Unavailable("unavailable")
            claimant = self._claim_permission(scope, verified, mode, direction)
        if action in ("recover", "reconcile") and grant not in self.authority.owners:
            raise Unavailable("unavailable")
        candidate = deepcopy(self.records)
        if new_task is not None:
            candidate["tasks"].append(deepcopy(new_task))
        candidate[table].append(deepcopy(row))
        validate(candidate)
        self.records = candidate
        if action == "claim":
            if direction:
                del self.authority.directions[request]
            self.confirmed_here[scope] = row["claim_id"], claimant, mode, direction
        elif action in ("recover", "release", "close"):
            self.confirmed_here.pop(key(row, TASK_KEY), None)
        return r["target_id"]

    def may_start(self, scope, verified, claim):
        self.grant(scope, verified)
        state = self.state(scope)
        confirmation = self.confirmed_here.get(scope)
        if not confirmation or state.claim != claim or state.holder != verified[0]:
            return False
        accepted, claimant, mode, direction = confirmation
        try:
            return (
                accepted == claim and self._claim_permission(scope, verified, mode, direction) == claimant
            )
        except Unavailable:
            return False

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
