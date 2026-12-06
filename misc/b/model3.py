"""Third formal model: every reason is a specific need of a specific body.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

    ACTION    {someone} brings {a thing} from {a source} to {someone}     (or leaves it where it is)

    DOING     {W} desires me to ACTION. I ACTION because I do not desire lack of health,
              which would come to {H} because {H}'s body needs {a resource}.

    SHOWING   {W} desires me to show {P} that I ACTION. I show it because I do not desire lack of health,
              which would come to me because my body needs {a resource} from {P}.

There are two kinds of reason, and both name a body and a resource:

    served need   the action itself supplies what {H}'s body needs.
                  "I bring water to myself ... because my body needs water."
                  "I leave food with the collective ... because the collective's body needs food."
    dependence    my body needs something that comes to me from someone, so I do what they desire.
                  "... because my body needs food from someone close."

Statements are built only in these ways:

    1. If I desire the action myself, the reason is a served need.
    2. A served need must be one the action actually serves.
    3. Dependence is possible only on a source: someone a needed thing comes from.
    4. Water comes only from the world, which has no desires, so no one can be depended on for it.
    5. Showing exists only when there is someone to show to, and the reason is dependence on them.
    6. The sexual need has a person as its object, so the other's own statement is part of mine.
"""
from __future__ import annotations

import random
import sys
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
    WORLD = "the world"


REFS = (Who.CLOSE, Who.AUTHORITY, Who.COLLECTIVE)
DECIDERS = (Who.ME,) + REFS


class Thing(Enum):
    WATER = "water"
    FOOD = "food"
    DIRT = "dirt"
    PARTNER = "a partner"


class Place(Enum):
    MY_BODY = "my body"
    MY_DWELLING = "my dwelling"
    ANOTHERS_BODY = "another's body"


# what a body needs, in words, for each thing
NEEDS_WORDS = {Thing.WATER: "water", Thing.FOOD: "food", Thing.DIRT: "to be rid of dirt", Thing.PARTNER: "a partner"}
# who a thing can come from, other than the world (rules 3 and 4)
SOURCES = {Thing.WATER: (), Thing.FOOD: REFS, Thing.DIRT: (), Thing.PARTNER: REFS}


@dataclass(frozen=True)
class Action:
    thing: Thing
    source: Union[Who, Place]
    to: Who
    moves: bool = True

    def opposite(self) -> "Action":
        return Action(self.thing, self.source, self.to, not self.moves)


@dataclass(frozen=True)
class Reason:
    whose: Who                      # whose body needs it, and so whose health is at stake
    thing: Thing
    source: Optional[Who] = None    # set for dependence: whom the thing comes from


@dataclass(frozen=True)
class Doing:
    wisher: Who
    action: Action
    reason: Reason


@dataclass(frozen=True)
class Showing:
    wisher: Who
    audience: Who
    shown: Action
    reason: Reason


@dataclass(frozen=True)
class Statement:
    doing: Doing
    showing: Optional[Showing] = None
    partner: Optional[Doing] = None

    @property
    def unmixed(self) -> bool:
        ok = self.doing.wisher is Who.ME and self.doing.reason.source is None and self.showing is None
        return ok and (self.partner is None or (self.partner.wisher is Who.ANOTHER and self.partner.reason.source is None))


# ----------------------------------------------------------------------------- wording

def _v(base: str, third: bool) -> str:
    return base + "s" if third else base


def phrase(a: Action, subj: str = "I") -> str:
    third = subj not in ("I", "")
    lead = (subj + " ") if subj else ""
    my = "their" if third else "my"
    if a.thing is Thing.DIRT:
        w = a.source.value
        return f"{lead}{_v('move', third)} dirt from {w} out into the world" if a.moves else f"{lead}{_v('leave', third)} dirt on {w}"
    if a.thing is Thing.PARTNER:
        other = "mine" if third else "another's"
        return f"{lead}{_v('join', third)} {my} body with {other}" if a.moves else f"{lead}{_v('keep', third)} {my} body apart from {other}"
    to = "myself" if a.to is Who.ME else a.to.value
    return (f"{lead}{_v('bring', third)} {a.thing.value} from {a.source.value} to {to}" if a.moves
            else f"{lead}{_v('leave', third)} {a.thing.value} with {a.source.value}, away from {to}")


def _body(w: Who) -> str:
    return {Who.ME: "my body", Who.ANOTHER: "another's body", Who.CLOSE: "someone close's body",
            Who.AUTHORITY: "authority's body", Who.COLLECTIVE: "the collective's body"}[w]


def _obj(w: Who) -> str:
    return "me" if w is Who.ME else w.value


def _because(r: Reason, speaker_obj: str = "I do") -> str:
    need = NEEDS_WORDS[r.thing]
    src = f" from {r.source.value}" if r.source else ""
    return (f"because {speaker_obj} not desire lack of health, which would come to {_obj(r.whose)} "
            f"because {_body(r.whose)} needs {need}{src}.")


def _wish(w: Who, what: str) -> str:
    if w is Who.ME:
        return f"I desire to {what}."
    return f"{w.value[0].upper() + w.value[1:]} desires me to {what}."


def render_doing(d: Doing) -> str:
    return f"{_wish(d.wisher, phrase(d.action, ''))} {phrase(d.action)} {_because(d.reason)}"


def render_showing(s: Showing) -> str:
    what = f"show {s.audience.value} that {phrase(s.shown)}"
    return f"{_wish(s.wisher, what)} I {what} {_because(s.reason)}"


def render_partner(d: Doing) -> str:
    theirs = phrase(d.action, "").replace("my body", "their body").replace("another's", "mine")
    wish = f"Another desires to {theirs}." if d.wisher is Who.ANOTHER else f"{d.wisher.value[0].upper() + d.wisher.value[1:]} desires another to {theirs}."
    need = NEEDS_WORDS[d.reason.thing]
    src = f" from {d.reason.source.value}" if d.reason.source else ""
    return (f"{wish} {phrase(d.action, 'Another')} because another does not desire lack of health, "
            f"which would come to another because another's body needs {need}{src}.")


def render(s: Statement) -> str:
    out = [render_doing(s.doing)]
    if s.partner is not None:
        out.append("    And the other person: " + render_partner(s.partner))
    if s.showing is not None:
        out.append(render_showing(s.showing))
    return "\n".join(out)


# ----------------------------------------------------------------------------- construction

def actions(need: Need) -> Iterator[Action]:
    for moves in (True, False):
        if need is Need.THIRST:
            for to in (Who.ME, Who.ANOTHER):
                yield Action(Thing.WATER, Who.WORLD, to, moves)
        elif need is Need.NUTRITION:
            for src in (Who.WORLD,) + REFS:
                for to in (Who.ME, Who.ANOTHER):
                    yield Action(Thing.FOOD, src, to, moves)
        elif need is Need.GROOMING:
            for place in Place:
                yield Action(Thing.DIRT, place, Who.WORLD, moves)
        else:
            yield Action(Thing.PARTNER, Who.ANOTHER, Who.ME, moves)


def served(a: Action) -> Iterator[Reason]:
    """Rule 2: the needs this action actually serves."""
    if a.thing is Thing.DIRT:
        if not a.moves:
            return                                           # no body needs dirt left where it is
        if a.source is Place.ANOTHERS_BODY:
            yield Reason(Who.ANOTHER, Thing.DIRT)
        else:
            yield Reason(Who.ME, Thing.DIRT)
            yield Reason(Who.ANOTHER, Thing.DIRT)            # my dirt reaches another's body
    elif a.thing is Thing.PARTNER:
        if a.moves:
            yield Reason(Who.ME, Thing.PARTNER)
    elif a.moves:
        yield Reason(a.to, a.thing)                          # whoever it reaches needs it
    else:
        if a.source in REFS:
            yield Reason(a.source, a.thing)                  # left with those who need it
        elif a.thing is Thing.FOOD and a.to is Who.ME:
            yield Reason(Who.ANOTHER, a.thing)               # left in the world for another; never so for water (abundant)


def dependences(on: Optional[Who] = None) -> Iterator[Reason]:
    """Rules 3 and 4: what my body needs that comes from someone."""
    for thing, sources in SOURCES.items():
        for src in sources:
            if on is None or src is on:
                yield Reason(Who.ME, thing, src)


def doings(need: Need) -> Iterator[Doing]:
    for a in actions(need):
        for w in DECIDERS:
            for r in served(a):
                yield Doing(w, a, r)
            if w is not Who.ME:                              # rule 1
                for r in dependences():
                    yield Doing(w, a, r)


def showings(d: Doing) -> Iterator[Optional[Showing]]:
    yield None
    for audience in REFS:                                    # rule 5
        for shown in (d.action, d.action.opposite()):
            for w in DECIDERS:
                for r in dependences(on=audience):
                    yield Showing(w, audience, shown, r)


def partners(d: Doing) -> Iterator[Optional[Doing]]:
    if d.action.thing is not Thing.PARTNER:
        yield None
        return
    for moves in (True, False):                              # rule 6
        a = Action(Thing.PARTNER, Who.ANOTHER, Who.ME, moves)
        if moves:
            yield Doing(Who.ANOTHER, a, Reason(Who.ANOTHER, Thing.PARTNER))
        for w in REFS:
            for thing, sources in SOURCES.items():
                for src in sources:
                    yield Doing(w, a, Reason(Who.ANOTHER, thing, src))


def statements(need: Need) -> Iterator[Statement]:
    for d in doings(need):
        for p in partners(d):
            for sh in showings(d):
                yield Statement(d, sh, p)


if __name__ == "__main__":
    rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
    print("statements the model can build, per need:")
    for n in Need:
        ds = list(doings(n))
        total = sum(len(list(partners(d))) * len(list(showings(d))) for d in ds)
        print(f"   {n.value:<10} doings {len(ds):>4}   full statements {total:>8,}")
    print("\nthe four unmixed statements:")
    for n in Need:
        s = next(x for x in statements(n) if x.unmixed and x.doing.action.moves and x.doing.reason.whose is Who.ME
                 and (x.partner is None or x.partner.action.moves))
        print("  " + render(s).replace("\n", "\n  "))
    print("\ntwelve statements drawn at random (three per need):")
    for n in Need:
        ds = list(doings(n))
        for _ in range(3):
            d = rnd.choice(ds)
            s = Statement(d, rnd.choice(list(showings(d))), rnd.choice(list(partners(d))))
            print(f"\n[{n.value}]\n" + render(s))
