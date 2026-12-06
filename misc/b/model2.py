"""Second formal model: every action moves a need-relevant thing from a source to someone.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

    ACTION     {someone} brings {a thing} from {a source} to {someone}       (or leaves it where it is)

    DOING      {W} desires me to ACTION. I ACTION because I do not desire lack of health,
               which would come to {me | another} for a reason imposed by {a body | a source that can withhold}.

    SHOWING    {W} desires me to show {P} that I ACTION. I show it because I do not desire lack of health,
               which would come to me for a reason imposed by {P}: {P} would keep {a thing} from me.

Statements are BUILT only in reasonable ways, instead of being generated freely and filtered:

    1. If I desire the action myself, the reason is a body directly.
    2. Someone else can impose a reason only by being a source: by keeping a needed thing from me.
    3. Water comes from the world, which is abundant and has no desires, so no one can keep it from me.
    4. Showing exists only when there is someone to show to, and the reason for showing is that person.
    5. Every reason ends in a body.
    6. The sexual need has a person as its object, so the other's own statement is part of mine.
"""
from __future__ import annotations

import itertools
import random
from dataclasses import dataclass
from enum import Enum
from typing import Iterator, List, Optional, Union


class Need(Enum):
    THIRST = "thirst"
    NUTRITION = "nutrition"
    GROOMING = "grooming"
    SEXUAL = "sexual"


class Who(Enum):
    ME = "me"
    ANOTHER = "another"
    CLOSE = "someone close"
    AUTHORITY = "authority"
    COLLECTIVE = "the collective"
    WORLD = "the world"          # a source with no desires


REFS = (Who.CLOSE, Who.AUTHORITY, Who.COLLECTIVE)          # the decision references other than myself
DECIDERS = (Who.ME,) + REFS


class Thing(Enum):
    WATER = "water"
    FOOD = "food"
    DIRT = "dirt"
    PARTNER = "a partner"       # a person: the object of the sexual need


class Place(Enum):               # where dirt is, for grooming
    MY_BODY = "my body"
    MY_DWELLING = "my dwelling"
    ANOTHERS_BODY = "another's body"


class Body(Enum):
    MINE = "my body"
    ANOTHERS = "another's body"
    OWN = "their own body"         # the body of whoever is imposing a sanction


WITHHOLDABLE = (Thing.FOOD, Thing.PARTNER)     # rule 3: not water


@dataclass(frozen=True)
class Action:
    thing: Thing
    source: Union[Who, Place]
    to: Who                       # who it reaches (for dirt: the world, meaning away)
    moves: bool = True            # False: it is left where it is

    @property
    def need(self) -> Need:
        return {Thing.WATER: Need.THIRST, Thing.FOOD: Need.NUTRITION, Thing.DIRT: Need.GROOMING, Thing.PARTNER: Need.SEXUAL}[self.thing]

    def opposite(self) -> "Action":
        return Action(self.thing, self.source, self.to, not self.moves)


@dataclass(frozen=True)
class Sanction:
    """A source keeps a needed thing from me. Itself grounded in a body (rule 5)."""
    by: Who
    thing: Thing
    ground: Body


Reason = Union[Body, Sanction]


@dataclass(frozen=True)
class Doing:
    wisher: Who
    action: Action
    reason: Reason
    health_to: Who = Who.ME


@dataclass(frozen=True)
class Showing:
    wisher: Who
    audience: Who
    shown: Action
    reason: Sanction


@dataclass(frozen=True)
class Statement:
    doing: Doing
    showing: Optional[Showing] = None
    partner: Optional[Doing] = None        # the other person's doing, for the sexual need

    @property
    def shows_what_is_done(self) -> bool:
        return self.showing is None or self.showing.shown == self.doing.action

    @property
    def unmixed(self) -> bool:
        return (self.doing.wisher is Who.ME and isinstance(self.doing.reason, Body) and self.showing is None
                and (self.partner is None or (self.partner.wisher is Who.ANOTHER and isinstance(self.partner.reason, Body))))


# ----------------------------------------------------------------------------- wording

def _verb(base: str, third: bool) -> str:
    return base + "s" if third else base


def phrase(a: Action, subj: str = "I") -> str:
    """The action as a clause. subj 'I' gives first person; '' gives the bare infinitive; else third person."""
    third = subj not in ("I", "")
    me = {"I": "myself", "": "myself"}.get(subj, "itself")
    my = "my" if not third else "their"
    lead = (subj + " ") if subj else ""
    if a.thing is Thing.DIRT:
        where = a.source.value
        return f"{lead}{_verb('move', third)} dirt from {where} out into the world" if a.moves else f"{lead}{_verb('leave', third)} dirt on {where}"
    if a.thing is Thing.PARTNER:
        other = "another's" if not third else "mine"
        return f"{lead}{_verb('join', third)} {my} body with {other}" if a.moves else f"{lead}{_verb('keep', third)} {my} body apart from {other}"
    to = me if a.to is Who.ME else a.to.value
    src = a.source.value
    return f"{lead}{_verb('bring', third)} {a.thing.value} from {src} to {to}" if a.moves else f"{lead}{_verb('leave', third)} {a.thing.value} with {src}, away from {to}"


def _name(w: Who, cap: bool = False) -> str:
    s = "I" if w is Who.ME else w.value
    return s[0].upper() + s[1:] if cap else s


def _sanction(s: Sanction) -> str:
    by = s.by.value
    return (f"{by}: {by} would keep {s.thing.value} from me because {by} does not desire lack of health, "
            f"which would come to {by} for a reason imposed by {s.ground.value}")


def _reason(r: Reason) -> str:
    return r.value if isinstance(r, Body) else _sanction(r)


def render_doing(d: Doing) -> str:
    wish = f"I desire to {phrase(d.action, '')}." if d.wisher is Who.ME else f"{_name(d.wisher, True)} desires me to {phrase(d.action, '')}."
    to = "me" if d.health_to is Who.ME else d.health_to.value
    return f"{wish} {phrase(d.action)} because I do not desire lack of health, which would come to {to} for a reason imposed by {_reason(d.reason)}."


def render_showing(s: Showing) -> str:
    what = f"show {s.audience.value} that {phrase(s.shown)}"
    wish = f"I desire to {what}." if s.wisher is Who.ME else f"{_name(s.wisher, True)} desires me to {what}."
    return f"{wish} I {what} because I do not desire lack of health, which would come to me for a reason imposed by {_sanction(s.reason)}."


def render_partner(d: Doing) -> str:
    theirs = phrase(d.action, "").replace("my body", "their body").replace("another's", "mine")
    wish = f"Another desires to {theirs}." if d.wisher is Who.ANOTHER else f"{_name(d.wisher, True)} desires another to {theirs}."
    if isinstance(d.reason, Body):
        why = "another's own body"
    else:
        why = _sanction(d.reason).replace("from me", "from another")
    return f"{wish} {phrase(d.action, 'Another')} because another does not desire lack of health, which would come to another for a reason imposed by {why}."


def render(s: Statement) -> str:
    out = [render_doing(s.doing)]
    if s.partner is not None:
        out.append("    And the other person: " + render_partner(s.partner))
    if s.showing is not None:
        out.append(render_showing(s.showing))
    return "\n".join(out)


# ----------------------------------------------------------------------------- construction (reasonable by construction)

def actions(need: Need) -> Iterator[Action]:
    for moves in (True, False):
        if need is Need.THIRST:
            for to in (Who.ME, Who.ANOTHER):
                yield Action(Thing.WATER, Who.WORLD, to, moves)                      # rule 3: only the world is its source
        elif need is Need.NUTRITION:
            for src in (Who.WORLD,) + REFS:
                for to in (Who.ME, Who.ANOTHER):
                    yield Action(Thing.FOOD, src, to, moves)
        elif need is Need.GROOMING:
            for place in Place:
                yield Action(Thing.DIRT, place, Who.WORLD, moves)
        else:
            yield Action(Thing.PARTNER, Who.ANOTHER, Who.ME, moves)


def sanctions(by: Optional[Who] = None) -> Iterator[Sanction]:
    for b in ((by,) if by else REFS):
        for thing in WITHHOLDABLE:
            for ground in (Body.OWN, Body.ANOTHERS):
                yield Sanction(b, thing, ground)


def body_reasons(a: Action) -> Iterator[tuple]:
    """(ground, whose health) pairs that a body can impose directly for this action."""
    if a.thing is Thing.DIRT and not a.moves:
        return                                   # no body imposes leaving dirt where it is; only a source can
    if a.thing is Thing.DIRT:
        if a.source is Place.ANOTHERS_BODY:
            yield Body.ANOTHERS, Who.ANOTHER
        else:
            yield Body.MINE, Who.ME
            yield Body.ANOTHERS, Who.ME          # my dirt reaches another's body, and that comes back to me
    elif a.thing is Thing.PARTNER:
        yield Body.MINE, Who.ME
    elif a.to is Who.ME:
        yield Body.MINE, Who.ME
    else:
        yield Body.ANOTHERS, Who.ANOTHER


def doings(need: Need) -> Iterator[Doing]:
    for a in actions(need):
        for w in DECIDERS:
            for ground, whose in body_reasons(a):                      # rule 1, and trust in another's knowledge of the body
                yield Doing(w, a, ground, whose)
            if w is not Who.ME:
                for s in sanctions():                                  # rule 2
                    yield Doing(w, a, s, Who.ME)


def showings(d: Doing) -> Iterator[Optional[Showing]]:
    yield None                                                         # no one to show to
    for audience in REFS:                                              # rule 4
        for shown in (d.action, d.action.opposite()):
            for w in DECIDERS:
                for s in sanctions(by=audience):
                    yield Showing(w, audience, shown, s)


def partners(d: Doing) -> Iterator[Optional[Doing]]:
    if d.action.thing is not Thing.PARTNER:
        yield None
        return
    for moves in (True, False):                                        # rule 6
        a = Action(Thing.PARTNER, Who.ANOTHER, Who.ME, moves)
        yield Doing(Who.ANOTHER, a, Body.ANOTHERS, Who.ANOTHER)
        for w in REFS:
            for s in sanctions():
                yield Doing(w, a, s, Who.ANOTHER)


def statements(need: Need) -> Iterator[Statement]:
    for d in doings(need):
        for p in partners(d):
            for sh in showings(d):
                yield Statement(d, sh, p)


def count(need: Need) -> int:
    nd = sum(1 for _ in doings(need))
    per_show = 1 + len(REFS) * 2 * len(DECIDERS) * (len(WITHHOLDABLE) * 2)
    per_partner = sum(1 for _ in partners(next(doings(need))))
    return nd * per_show * per_partner


def check(s: Statement) -> List[str]:
    """The six rules, checked independently of how the statement was built."""
    out = []
    d = s.doing
    if d.wisher is Who.ME and not isinstance(d.reason, Body): out.append("rule 1")
    for r in [d.reason] + ([s.showing.reason] if s.showing else []) + ([s.partner.reason] if s.partner else []):
        if isinstance(r, Sanction):
            if r.by not in REFS: out.append("rule 2")
            if r.thing is Thing.WATER: out.append("rule 3")
    if d.action.thing is Thing.WATER and d.action.source is not Who.WORLD: out.append("rule 3")
    if s.showing and (s.showing.audience not in REFS or s.showing.reason.by is not s.showing.audience): out.append("rule 4")
    if (d.action.thing is Thing.PARTNER) != (s.partner is not None): out.append("rule 6")
    return out


if __name__ == "__main__":
    import sys
    rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 11)
    print("statements the model can build, per need:")
    for n in Need:
        print(f"   {n.value:<10} doings {sum(1 for _ in doings(n)):>5}   full statements {count(n):>9,}")
    print("\nthe four unmixed statements:")
    for n in Need:
        s = next(x for x in statements(n) if x.unmixed and x.doing.action.moves and (x.partner is None or x.partner.action.moves))
        print("  " + render(s).replace("\n", "\n  "))
    print("\ntwelve statements drawn at random (three per need):")
    for n in Need:
        ds = list(doings(n))
        for _ in range(3):
            d = rnd.choice(ds)
            s = Statement(d, rnd.choice(list(showings(d))), rnd.choice(list(partners(d))))
            assert check(s) == [], check(s)
            print(f"\n[{n.value}]\n" + render(s))
