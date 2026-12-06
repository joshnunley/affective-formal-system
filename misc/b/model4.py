"""Fourth formal model: one movement, and every agent's stance toward it.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

    MOVEMENT   a thing goes from a source to someone, or stays where it is.
               The source may be the world or any agent. Nothing is assumed abundant.

    STANCE     each agent with a stake (whoever it comes from, whoever it goes to, anyone else who
               desires it one way or the other) desires the thing to move or to stay, and has a reason:
               a specific body needs a specific resource.

    ACT        I carry out the movement one way or the other, following my own stance or another's.
               If I follow another against my own desire, my reason is that my body needs something
               that comes from someone who desires it that way.

    SHOW       arises only when I act against the desire of someone my body depends on:
               I show them what they desire to see.

Consent is not a separate notion here. It is the stance of the source, or of the one it goes to.
What earlier versions called a decision reference is likewise the stance of another agent.
"""
from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Iterator, List, Optional, Tuple


class Who(Enum):
    ME = "me"
    ANOTHER = "another"
    CLOSE = "someone close"
    AUTHORITY = "authority"
    COLLECTIVE = "the collective"
    WORLD = "the world"          # a source with no desires


AGENTS = (Who.ME, Who.ANOTHER, Who.CLOSE, Who.AUTHORITY, Who.COLLECTIVE)
OTHERS = AGENTS[1:]


class Thing(Enum):
    WATER = "water"
    FOOD = "food"
    DIRT = "dirt"
    PARTNER = "a partner"


NEED_WORDS = {Thing.WATER: "water", Thing.FOOD: "food", Thing.DIRT: "to be rid of dirt", Thing.PARTNER: "a partner"}
CAN_COME_FROM_AN_AGENT = (Thing.WATER, Thing.FOOD, Thing.PARTNER)


@dataclass(frozen=True)
class Movement:
    thing: Thing
    source: Who           # for dirt: whose body it is on
    to: Who               # for dirt: the world (away)


@dataclass(frozen=True)
class Reason:
    whose: Who                      # whose body needs it; their health is what is at stake
    thing: Thing
    source: Optional[Who] = None    # set when the need is for something that comes from an agent


@dataclass(frozen=True)
class Stance:
    agent: Who
    moves: bool                     # desires the thing to move (True) or to stay (False)
    reason: Reason


@dataclass(frozen=True)
class Statement:
    movement: Movement
    stances: Tuple[Stance, ...]     # mine first
    follows: Who                    # whose stance I act on
    my_reason: Reason               # why I act as I do
    hidden_from: Optional[Who] = None   # someone I depend on, whose desire I act against
    hide_reason: Optional[Reason] = None

    @property
    def moves(self) -> bool:
        return next(s.moves for s in self.stances if s.agent is self.follows)

    def stance_of(self, w: Who) -> Optional[Stance]:
        return next((s for s in self.stances if s.agent is w), None)

    @property
    def unmixed(self) -> bool:
        """I act on my own desire, for my own body's need, and no one desires otherwise."""
        return (self.follows is Who.ME and self.my_reason.whose is Who.ME and self.my_reason.source is None
                and all(s.moves == self.moves for s in self.stances) and self.hidden_from is None)

    def notes(self) -> List[str]:
        """What the statement amounts to, read off from the stances."""
        out = []
        m, act = self.movement, self.moves
        src, dst = self.stance_of(m.source), self.stance_of(m.to)
        if m.source is not Who.ME and src is not None and act:
            out.append("the one it comes from consents" if src.moves else "the one it comes from does not consent")
        if m.to not in (Who.ME, Who.WORLD) and dst is not None and act:
            out.append("the one it goes to consents" if dst.moves else "the one it goes to does not consent")
        mine = self.stances[0]
        if mine.moves != act:
            out.append(f"I act against my own desire, following {self.follows.value}")
        against = [s.agent.value for s in self.stances[1:] if s.moves != act]
        if against:
            out.append("against the desire of " + ", ".join(against))
        if self.hidden_from:
            out.append(f"hidden from {self.hidden_from.value}")
        return out or ["everyone with a stake desires it"]


# ----------------------------------------------------------------------------- wording

def _v(base: str, third: bool) -> str:
    return base + "s" if third else base


def phrase(m: Movement, moves: bool, lead: str = "I") -> str:
    """What I do, as a clause. lead '' gives the bare infinitive."""
    pre = (lead + " ") if lead else ""
    if m.thing is Thing.DIRT:
        where = "my body" if m.source is Who.ME else f"{m.source.value}'s body"
        return f"{pre}move dirt from {where} out into the world" if moves else f"{pre}leave dirt on {where}"
    if m.thing is Thing.PARTNER:
        return f"{pre}join my body with another's" if moves else f"{pre}keep my body apart from another's"
    src = "myself" if m.source is Who.ME else m.source.value
    to = "myself" if m.to is Who.ME else m.to.value
    return f"{pre}bring {m.thing.value} from {src} to {to}" if moves else f"{pre}leave {m.thing.value} with {src}, away from {to}"


def _body(w: Who) -> str:
    return "my body" if w is Who.ME else f"{w.value}'s body"


def _why(r: Reason, who: Who) -> str:
    subj = "I do" if who is Who.ME else f"{who.value} does"
    to = "me" if r.whose is Who.ME else r.whose.value
    src = ""
    if r.source is not None:
        src = " from " + ("me" if r.source is Who.ME else r.source.value)
    return (f"because {subj} not desire lack of health, which would come to {to} "
            f"because {_body(r.whose)} needs {NEED_WORDS[r.thing]}{src}")


def _cap(s: str) -> str:
    return s[0].upper() + s[1:]


def render(st: Statement) -> str:
    m = st.movement
    lines = []
    for s in st.stances:
        if s.agent is Who.ME:
            lines.append(f"I desire to {phrase(m, s.moves, '')}, {_why(s.reason, Who.ME)}.")
        else:
            what = phrase(m, s.moves, '')
            if s.agent is Who.ANOTHER:
                what = what.replace("with another's", "with theirs").replace("from another's", "from theirs")
            lines.append(f"{_cap(s.agent.value)} desires me to {what}, {_why(s.reason, s.agent)}.")
    lines.append(f"{phrase(m, st.moves)}, {_why(st.my_reason, Who.ME)}.")
    if st.hidden_from:
        shown = phrase(m, not st.moves)
        lines.append(f"I show {st.hidden_from.value} that {shown}, {_why(st.hide_reason, Who.ME)}.")
    lines.append("    [" + "; ".join(st.notes()) + "]")
    return "\n".join(lines)


# ----------------------------------------------------------------------------- construction

def movements(thing: Thing) -> Iterator[Movement]:
    if thing is Thing.DIRT:
        for owner in (Who.ME, Who.ANOTHER):
            yield Movement(Thing.DIRT, owner, Who.WORLD)
    elif thing is Thing.PARTNER:
        yield Movement(Thing.PARTNER, Who.ANOTHER, Who.ME)
    else:
        for src in (Who.WORLD,) + AGENTS:
            for to in (Who.ME, Who.ANOTHER):
                if src is not to:
                    yield Movement(thing, src, to)


def served(m: Movement, moves: bool) -> List[Reason]:
    """The bodily needs that this way of going actually serves."""
    if m.thing is Thing.DIRT:
        return [Reason(m.source, Thing.DIRT)] if moves else []          # no body needs dirt to stay
    if m.thing is Thing.PARTNER:
        return [Reason(Who.ME, Thing.PARTNER), Reason(Who.ANOTHER, Thing.PARTNER)] if moves else []
    if moves:
        return [Reason(m.to, m.thing)]                                  # the one it reaches needs it
    return [Reason(m.source, m.thing)] if m.source in AGENTS else []    # the one who has it needs it


def stakeholders(m: Movement) -> List[Who]:
    out = [Who.ME]
    for w in (m.source, m.to):
        if w in OTHERS and w not in out:
            out.append(w)
    return out


def stances_for(agent: Who, m: Movement) -> List[Stance]:
    """Every stance an agent can take for a bodily reason."""
    return [Stance(agent, moves, r) for moves in (True, False) for r in served(m, moves)]


def statements(thing: Thing, onlookers: bool = True) -> Iterator[Statement]:
    for m in movements(thing):
        base = stakeholders(m)
        extra_sets = [()] + ([(w,) for w in OTHERS if w not in base] if onlookers else [])
        for extra in extra_sets:
            parties = base + list(extra)
            options = [stances_for(p, m) for p in parties]
            if any(not o for o in options):
                continue
            for combo in _product(options):
                for follows in parties:
                    act = next(s.moves for s in combo if s.agent is follows)
                    mine = combo[0]
                    my_reasons = []
                    if mine.moves == act:
                        my_reasons.append(mine.reason)                   # I act as I desire, for my own reason
                    else:
                        # I act against my own desire: my body needs something from someone who desires it this way
                        for s in combo[1:]:
                            if s.moves == act:
                                for t in CAN_COME_FROM_AN_AGENT:
                                    my_reasons.append(Reason(Who.ME, t, s.agent))
                    for mr in my_reasons:
                        yield Statement(m, tuple(combo), follows, mr)
                        # showing: someone desires otherwise, and my body depends on them
                        for s in combo[1:]:
                            if s.moves != act:
                                for t in CAN_COME_FROM_AN_AGENT:
                                    yield Statement(m, tuple(combo), follows, mr, s.agent, Reason(Who.ME, t, s.agent))


def _product(lists):
    if not lists:
        yield ()
        return
    for x in lists[0]:
        for rest in _product(lists[1:]):
            yield (x,) + rest


if __name__ == "__main__":
    rnd = random.Random(int(sys.argv[1]) if len(sys.argv) > 1 else 2)
    print("statements the model can build:")
    allst = {}
    for t in Thing:
        allst[t] = list(statements(t))
        print(f"   {t.value:<10} {len(allst[t]):>7,}   of which unmixed {sum(s.unmixed for s in allst[t])}")
    print("\nunmixed statements (one per thing, world as source where possible):")
    for t in Thing:
        s = next(x for x in allst[t] if x.unmixed and x.moves and x.movement.to in (Who.ME, Who.WORLD)
                 and (x.movement.source in (Who.WORLD, Who.ME) or t is Thing.PARTNER))
        print(render(s) + "\n")
    print("drawn at random (three per thing):")
    for t in Thing:
        for s in rnd.sample(allst[t], 3):
            print(f"\n[{t.value}]\n" + render(s))
