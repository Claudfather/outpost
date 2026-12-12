"""Conformance model of private consumer state. No cursor signing or runtime admission."""
from dataclasses import asdict, dataclass


class Unavailable(PermissionError):
    pass


@dataclass(frozen=True)
class Grant:
    outpost: str
    project: str
    subject: str
    generation: int

    @property
    def scope(self):
        return self.outpost, self.project, self.subject


def page(fetch_visible, grant, current, cursor=None, size=2):
    # Authentication has already supplied grant; current is the fixture's independent authority.
    if current.get(grant.scope) != grant.generation:
        raise Unavailable("unavailable")
    if size < 1 or size > 100:
        raise ValueError("page size")
    if cursor is not None and cursor["grant"] != asdict(grant):
        raise Unavailable("unavailable")
    rows = fetch_visible(grant.scope)
    if not rows:
        return [], None
    upper = tuple(cursor["upper"]) if cursor else rows[-1][:2]
    after = tuple(cursor["after"]) if cursor else ()
    eligible = [row for row in rows if after < row[:2] <= upper]
    batch = eligible[:size]
    if len(eligible) <= size:
        return batch, None
    return batch, {"grant": asdict(grant), "upper": upper, "after": batch[-1][:2]}
