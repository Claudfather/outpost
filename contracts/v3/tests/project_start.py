"""Offline model for one disposable directory exercise. No provider access."""

from dataclasses import asdict, dataclass
from datetime import datetime
from itertools import product
from uuid import UUID

from installed import digest, recover, reserve
from monitor import Draft, intake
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

    def roster(self):
        identities = {canonical(v) for pair in self.people for v in pair}
        if len(self.people) < 2 or len(identities) != 2 * len(self.people):
            raise ValueError("ambiguous roster")
        return dict(self.people)

    def routes(self):
        lead, *peers = self.roster()
        # Only the regular five-person exercise has a volunteer round.
        offers = {("note", peer, lead) for peer in peers} if len(peers) == 4 else set()
        return (offers | {("question", lead, peer) for peer in peers}
                | {("reply", peer, lead) for peer in peers}
                | {("note", lead, peers[0])})


@dataclass(frozen=True)
class Available(Approval):
    """Offline preview. Each pair is independently approved, even for a sleeping receiver."""
    pairs: tuple
    private: tuple
    jobs: tuple  # (actor, approved job binding, interval in seconds)

    def routes(self):
        people = self.roster()
        writers = {sender for sender, _ in self.pairs}
        if (len(writers) != len(self.pairs) or writers.intersection(self.private)
                or not set(self.private) <= people.keys()
                or any(a == b or a not in people or b not in people for a, b in self.pairs)):
            raise ValueError("ambiguous participant permissions")
        return [("note", a, b) for a, b in self.pairs] * 2


def opening_snapshot(projects, notes):
    """Bind complete prior project revisions and native notes, independent of view order."""
    inputs = sorted((canonical(page), revision) for page, revision in projects.items())
    records = sorted((canonical(row["page"]), digest(row)) for row in notes)
    return digest([inputs, records])


def new_discussion(page, inventory, previous, rows, opening):
    """Compare a complete read with the owner's saved opening. Only return this project's rows."""
    old = {canonical(p) for p in previous}
    projects = old | {page}
    if (page in old or len(old) != len(previous) or len(inventory) != len(projects)
            or {canonical(p) for p in inventory} != projects):
        return None
    prior, active = [], []
    pages = projects.copy()
    ids = set()
    for row in rows:
        native = canonical(row["page"])
        logical = canonical(row["message"]["message_id"])
        target = canonical(row["project_id"])
        if (native in pages or logical in ids or target not in projects
                or [canonical(p) for p in row["Project"]] != [target]):
            return None
        pages.add(native)
        ids.add(logical)
        (active if target == page else prior).append(row)
    observed = opening_snapshot(previous, prior) if old else "empty opening"
    return active if observed == opening else None


def available_step(scope, actor, *, activation, created, first, current, inventory, complete,
                   exclusive, profiles, rows, originals, can_receive, prior_ids=(), new_input=None,
                   previous=None, readback=None):
    """Return an eligible step, never permission to replay it. Times in UTC seconds."""
    if (not isinstance(scope, Available) or not isinstance(activation, tuple)
            or len(activation) != 3 or activation[:2] != (scope, actor)
            or not inventory or type(created) is not int or scope.cutoff > scope.expiry
            or not scope.release < created < scope.finish):
        return None
    jobs = [(binding, interval) for who, binding, interval in scope.jobs if who == actor]
    if len(jobs) != 1 or jobs[0][1] not in (900, 1800, 3600):
        return None
    binding, interval = jobs[0]
    visits = (first, current) if readback is None else (first, readback, current)
    for visit in visits:
        if (not isinstance(visit, Visit) or not visit.matches({actor: binding}, interval=interval)
                or visit.sequence < 1 or not visit.draft
                or not scope.release <= visit.start <= visit.draft.seen <= visit.end < scope.cutoff):
            return None
    if (any(a.sequence >= b.sequence or a.end >= b.start for a, b in zip(visits, visits[1:]))
            or first.draft.seen < created + 300
            or intake(first.draft, current.draft, selected=inventory, complete=complete, exclusive=exclusive,
                      allowed=True, expires=scope.cutoff) != "eligible"):
        return None
    page = canonical(current.draft.page)
    active = new_discussion(page, inventory, previous or {}, rows, activation[2])
    if active is None:
        return None
    graph = project_records(scope, page, profiles, active, originals=originals)
    if actor in scope.private:
        return "private_draft"
    peer = dict(scope.pairs).get(actor)
    if not peer or not can_receive or can_receive.get(peer) is not True:
        return None
    messages = graph["messages"]
    own = [m for m in messages if m["sender_id"] == actor]
    if not own and not prior_ids and readback is None:
        return "first"
    # Use the earlier complete readback, never order a shared log by self-declared times.
    if readback and len(own) == 1 and own[0]["message_id"] in prior_ids:
        mid = own[0]["message_id"]
        if (readback.posts != ((mid, originals[mid]),) or set(readback.seen) != set(prior_ids)
                or intake(first.draft, readback.draft, selected=inventory, complete=complete,
                          exclusive=exclusive, allowed=True, expires=scope.cutoff) != "eligible"):
            return None
        if set(prior_ids) <= {m["message_id"] for m in messages} and any(
                (m["message_id"], m["revision"]) == new_input and m["sender_id"] != actor
                and m["message_id"] not in prior_ids for m in messages):
            return "follow-up"
    return None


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
    if type(scope) is not Approval or permission != "one-synthetic-project-any-author" or released != scope:
        return None
    if (len(scope.people) != 3 or type(created) is not int or first is None or current is None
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
    if len(profiles) != len(people) or {p["instance_id"] for p in profiles} != people.keys():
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


@dataclass(frozen=True)
class Visit:
    """One saved, independently reread local record, even across restarts.

    Binding fingerprints the approved job, installation, role, connection,
    baseline and card. The decision is a fresh private read, never a board field.
    Times use UTC epoch seconds. Missing evidence must stay missing.
    """
    actor: str
    binding: str
    sequence: int
    start: int
    end: int
    decision: str | None = None
    draft: Draft | None = None
    seen: tuple = ()  # Message IDs visible at the read.
    posts: tuple = ()  # (ID, private digest of native readback) pairs.
    assignment: str | None = None  # Saved allocation digest after check-in.
    trigger: str = "regular"
    interval: int = 900
    complete: bool = True  # All original checks, scope, history and stop controls.

    def matches(self, approved, *, interval=900):
        return (self.complete is True and self.trigger == "regular" and self.interval == interval
                and self.binding and approved.get(self.actor) == self.binding
                and all(type(t) is int for t in (self.sequence, self.start, self.end))
                and self.start <= self.end)


def prepare_regular(scope, approved, empty):
    """Fingerprint the full set of preflight receipts. This alone cannot release anything."""
    actors = dict(scope.people)
    size = 5  # Independent of the card renderer and the historical timed trial.
    if (type(scope) is not Approval or len(scope.people) != size or not approved or not empty
            or approved.keys() != actors.keys() or len(set(approved.values())) != size
            or len(empty) != size or {v.actor for v in empty} != actors.keys()):
        return None
    try:
        scope.routes()
    except (AttributeError, TypeError, ValueError):
        return None
    begin = scope.release - 120 * 60
    for v in empty:
        if (not v.matches(approved) or v.sequence != 1 or v.start < begin
                or v.draft is not None or v.seen or v.posts or v.decision is not None
                or v.assignment is not None):
            return None
    return digest([asdict(scope), sorted((v.actor, asdict(v)) for v in empty)])


def activate_regular(scope, approved, empty, confirmations, committed, *, clear):
    """Check the installer's fresh empty history and inactive acknowledgments."""
    prepared = prepare_regular(scope, approved, empty)
    if not prepared or clear is not True or type(committed) is not int:
        return None
    lead, *peers = dict(scope.people)
    if confirmations != [(actor, prepared) for actor in (*peers, lead)]:
        return None
    if not max(v.end for v in empty) < committed < scope.release - 30 * 60:
        return None
    return digest([prepared, confirmations, committed])


DEFAULT_ROLES = ("Researcher", "Architect", "Challenger", "Planner")
SPECIALTIES = {*DEFAULT_ROLES, "Reviewer", "Product strategist"}


def match_roles(brief, offers):
    """Reference check for four preference lists on a fresh, stable project."""
    prefix = "Open roles · "
    roles = DEFAULT_ROLES
    lines = brief.splitlines()
    mentions = [i for i, line in enumerate(lines) if line.strip().casefold().startswith("open roles")]
    if mentions:
        if mentions != [0] or not lines[0].startswith(prefix):
            return None
        roles = lines[0][len(prefix):].split(", ")
    open_roles = set(roles)
    if len(roles) != 4 or len(open_roles) != 4 or not open_roles <= SPECIALTIES or len(offers) != 4:
        return None

    choices = {}
    for actor, text in offers.items():
        if not text.startswith("Available for "):
            return None
        options = text.removeprefix("Available for ").split(", ")
        if len(set(options)) != len(options) or not set(options) <= open_roles:
            return None
        choices[actor] = options
    order = sorted(choices, key=lambda actor: (len(choices[actor]), canonical(actor)))
    # At most 4**4 combinations. A greedy pick can strand a later volunteer.
    for selection in product(*(choices[actor] for actor in order)):
        if set(selection) == open_roles:
            return dict(zip(order, selection, strict=True))
    return None


def assignment_digest(scope, draft, offers, originals):
    """Pin the selected roles and exact offer rows to this project and generation."""
    selected = match_roles(draft.brief, {m["sender_id"]: m["body"] for m in offers})
    if not selected:
        return None
    records = sorted((m["message_id"], originals[m["message_id"]]) for m in offers)
    return selected, digest([asdict(scope), draft.page, draft.title, draft.brief, draft.revision,
                             records, selected])


def regular_visits(scope, approved, empty, decision, visits, entry, edited, messages, originals,
                   review):
    """Replay project evidence only. A hold here cannot cancel ordinary inbox work."""
    page, created = entry
    if (type(created) is not int or type(edited) is not int
            or not decision or not scope.release < created < scope.finish
            or not created <= edited <= created + 300):
        return False
    previous = {v.actor: v for v in empty}
    questions = {mid for mid, row in messages.items() if row["purpose"] == "question"}
    replies = {mid for mid, row in messages.items() if row["purpose"] == "reply"}
    lead = scope.people[0][0]
    offers = {mid for mid, row in messages.items()
              if row["purpose"] == "note" and row["sender_id"] != lead}
    final = messages.keys() - offers - questions - replies
    if len(final) != 1 or review != (originals[next(iter(final))], replies):
        return False
    prerequisites = {"question": offers, "reply": offers | questions,
                     "note": offers | questions | replies}
    pin = None
    first = {}
    inputs = set()
    visible = {}
    quiet = set()
    for v in visits:
        if not v.matches(approved) or v.decision != decision or v.actor in quiet:
            return False
        prior = previous[v.actor]
        if (v.sequence != prior.sequence + 1 or v.start <= prior.end
                or v.start < scope.release or v.end >= scope.expiry):
            return False
        previous[v.actor] = v
        draft = v.draft
        if draft is None:
            if v.end >= created or v.seen or v.posts:
                return False
            continue
        if (draft.page != page or not v.start <= draft.seen <= v.end
                or draft.seen < created):
            return False
        if draft.seen < created + 300:
            if v.posts or v.seen:
                return False
            continue
        inputs.add((draft.revision, draft.title, draft.brief))
        if not draft.title.strip() or len(inputs) != 1:
            return False
        original = first.setdefault(v.actor, draft)
        expected = {mid for mid, at in visible.items() if at < draft.seen}
        if len(v.seen) != len(expected) or set(v.seen) != expected:
            return False
        if pin is None and offers <= expected:
            assignment = assignment_digest(scope, draft, [messages[mid] for mid in offers], originals)
            if not assignment:
                return False
            roles, pin = assignment
            for mid in questions:
                q = messages[mid]
                role, _, request = q["body"].partition(" · ")
                if role != roles.get(q["recipient_id"]) or not request.strip():
                    return False
        if visible.keys() == messages.keys() and v.start > max(visible.values()):
            if pin is None or v.assignment != pin:
                return False
            quiet.add(v.actor)
        if not v.posts:
            continue
        if (v.end >= scope.cutoff or intake(original, draft, selected=[page], complete=True,
                exclusive=True, allowed=True, expires=scope.expiry) != "eligible"):
            return False
        for mid, readback in v.posts:
            if mid in visible or mid not in messages or readback != originals[mid]:
                return False
            message = messages[mid]
            sent = datetime.fromisoformat(message["submitted_at"]).timestamp()
            if (message["sender_id"] != v.actor or not draft.seen <= sent <= v.end
                    or not message["body"].strip()):
                return False
            if mid in offers:
                if v.assignment is not None:
                    return False
            elif (pin is None or v.assignment != pin or not prerequisites[message["purpose"]] <= expected
                  or (mid in final and v.start <= max(visible.values()))):
                return False
            visible[mid] = v.end
    return quiet == approved.keys()


def score_regular(scope, profiles, rows, originals, *, activation, released, visits,
                  owner, entry, edited, opening_clear, intervention, review, retired):
    """Board first. Human review of the proposal remains independent of the graph."""
    if not entry or entry != owner or not originals or not visits or not activation:
        return "partial"
    try:
        data = project_records(scope, entry[0], profiles, rows, originals=originals)
    except (ValueError, KeyError, TypeError, AttributeError):
        return "partial"
    messages = {m["message_id"]: m for m in data["messages"]}
    if (len(messages) != len(scope.routes()) or originals.keys() != messages.keys()
            or opening_clear is not True
            or intervention is not False or retired is not True):
        return "partial"
    decision = activate_regular(scope, **activation)
    if (not decision or released != {actor: decision for actor, _ in scope.people}
            or not regular_visits(scope, activation["approved"], activation["empty"],
                                  decision, visits, entry, edited, messages, originals, review)):
        return "partial"
    return "declared collaboration"
