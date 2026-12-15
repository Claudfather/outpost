"""Offline model for one disposable directory exercise. No provider access."""

from dataclasses import asdict, dataclass
from uuid import UUID

from installed import digest, recover, reserve
from monitor import intake
from personal import validate


def canonical(value):
    uid = UUID(value)
    if not uid.int:
        raise ValueError("empty identity")
    return str(uid)


@dataclass(frozen=True)
class Approval:
    outpost: str
    directory: str
    messages: str
    run: str
    generation: str
    audience: str
    people: tuple  # Ordered (instance, profile page) pairs from private settings.
    release: int
    finish: int
    cutoff: int
    expiry: int

    def job(self, actor):
        return ("project-start", canonical(self.outpost), canonical(self.directory), actor)

    def routes(self):
        lead, first, second = (person for person, _ in self.people)
        if len({canonical(v) for pair in self.people for v in pair}) != 6:
            raise ValueError("ambiguous roster")
        return {("question", lead, first), ("question", lead, second),
                ("reply", first, lead), ("reply", second, lead), ("note", lead, first)}


def ensure_job(scope, actor, lookup, create_once, *, capacity):
    """Model a provider with conditional create and lookup including old jobs."""
    key = scope.job(actor)
    matches = lookup(key)
    if matches == () and capacity is True:
        try:
            create_once(key, scope)
        except TimeoutError:
            pass
        matches = lookup(key)
    return matches == ((scope, "active"),)


def admit(scope, receipts, released, created, first, current, *, inventory, permission,
          complete, exclusive):
    """All times are seconds on the same fake UTC clock. One independent reader."""
    if permission != "one-synthetic-project-any-author" or released != scope:
        return None
    if (type(created) is not int or first is None or current is None
            or set(receipts) != {person for person, _ in scope.people}
            or any(value != (scope, "empty") for value in receipts.values())
            or not scope.release < created < scope.finish <= first.seen
            or current.seen >= scope.cutoff or not first.title.strip()):
        return None
    scope.routes()
    page = canonical(current.page)
    if inventory is None or [canonical(p) for p in inventory] != [page]:
        return None
    if intake(first, current, selected=inventory, complete=complete, exclusive=exclusive,
              allowed=True, expires=scope.expiry) != "eligible":
        return None
    return dict(scope=asdict(scope), page=page, project_id=page,
                revision=current.revision, input=digest([current.title, current.brief]))


def project_records(scope, project_page, profiles, rows, *, originals=None, synthetic=False):
    """Project a complete native slice. Never infer scope from message text."""
    pid = canonical(project_page)
    people = {actor: canonical(page) for actor, page in scope.people}
    routes = scope.routes()
    if len(rows) > len(routes):
        raise ValueError("too many messages for the approved discussion")
    if len(profiles) != 3 or {p["instance_id"] for p in profiles} != people.keys():
        raise ValueError("foreign profile")
    pages = {r["message"]["message_id"]: canonical(r["page"]) for r in rows}
    if len(pages) != len(rows) or len(set(pages.values())) != len(rows):
        raise ValueError("duplicate native or logical message")
    messages = []
    for row in rows:
        m = row["message"]
        route = m["purpose"], m["sender_id"], m["recipient_id"]
        if route not in routes:
            raise ValueError("unexpected direction or spent role")
        routes.remove(route)
        parent = m["parent_id"]
        if (row["project_id"] != pid or [canonical(p) for p in row["Project"]] != [pid]
                or row["From"] != [people[m["sender_id"]]]
                or row["To"] != [people[m["recipient_id"]]]
                or m["task_id"] is not None or m["revision"] != 1
                or m["attribution"] != "declared" or m["evidence_ref"] is not None
                or (parent and parent not in pages)
                or row["Reply to"] != ([pages[parent]] if parent else [])):
            raise ValueError("conflicting relation, binding or proof")
        if synthetic is not True and (not originals or originals.get(m["message_id"]) != digest(row)):
            raise ValueError("independent original missing or changed")
        messages.append(m)
    questions = {m["message_id"] for m in messages if m["purpose"] == "question"}
    if any(m["purpose"] == "reply" and m["parent_id"] not in questions for m in messages):
        raise ValueError("reply must address a question")
    data = dict(outpost_id=scope.outpost, project_id=pid, participants=profiles, tasks=[],
                messages=messages, observations=[], contract_major=3, contract_minor=0,
                projection_revision=1)
    validate(data)
    return data


def step_key(binding, step):
    scope = binding["scope"]
    return (scope["run"], canonical(scope["directory"]), *step)


def save_once(path, witness, binding, step, intent, actor):
    """A missing pin or a restored journal cannot renew a spent step."""
    key = step_key(binding, step)
    if reserve(path, key, binding, intent, actor, witness) is not True:
        return False
    return recover(path, key, binding, witness) == (intent, actor)


def score(scope, owner, entry, native_runs, quiet, retired):
    if not owner or not entry:
        return "owner unconfirmed"
    if owner != entry:
        return "different entry"
    expected = {actor for actor, _ in scope.people}
    if set(native_runs) != expected or set(quiet) != expected or retired is not True:
        return "partial"
    return "observed"
