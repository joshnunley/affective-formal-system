"""A generative grammar of doing and showing, grounded in bodily needs.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

A STATEMENT has two parts that are different in kind and are never merged:

    DO    someone acts to fulfil a need
    SHOW  someone shows an act, or the absence of an act, to a particular person; this fulfils no need

Each part has the same roles:

    wisher   the decision reference who desires it
    reason   who makes lack of health follow if it is not done; a chain that must end in a body

Normal form (the wording is fixed so that every piece is visible):

    {W} desires me to {act}. I {act} because I do not desire lack of health,
    which would come to me for a reason imposed by {B}.

    {W} desires me to show {P} {acting | no acting}. I show {P} {...} because I do not desire
    lack of health, which would come to me for a reason imposed by {B}.

The four needs differ in what fulfils them, and that is where the grammar's rules per need come from:

    thirst     water: abundant, no desires, one thing for one need. Grounded in my body only.
    nutrition  food: another's body enters by way of the supply.
    grooming   another's body enters directly, but I can satisfy the need myself.
    sexual     cannot be satisfied by myself: another's whole statement is nested inside mine.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from enum import Enum
from typing import Iterator, List, Optional, Union


# ----------------------------------------------------------------------------- atoms

class Need(Enum):
    """The four needs, from the top (simplest) to the bottom (most complex)."""
    THIRST = ("drink", "drinking", "drinks", "drinking")
    NUTRITION = ("eat", "eating", "eats", "eating")
    GROOMING = ("groom", "grooming", "grooms", "grooming")
    SEXUAL = ("have sex", "having sex", "has sex", "sex")

    @property
    def base(self) -> str: return self.value[0]
    @property
    def gerund(self) -> str: return self.value[1]
    @property
    def third(self) -> str: return self.value[2]
    @property
    def noun(self) -> str: return self.value[3]


class Ref(Enum):
    """Decision references: who decides. The three other than MYSELF are provisional."""
    MYSELF = "myself"
    COLLECTIVE = "the collective"
    AUTHORITY = "authority"
    CLOSE = "someone close"


class Body(Enum):
    """Where every chain of reasons has to end."""
    MINE = "my body"
    ANOTHERS = "another's body"


class Side(Enum):
    """Whose act it is. The left/right distinction between self and other."""
    ME = "me"
    ANOTHER = "another"


Imposer = Union[Ref, Body]


@dataclass(frozen=True)
class Reason:
    """Who makes lack of health follow. A chain of decision references that must end in a body.

    chain = (authority, the collective, my body) reads: imposed by authority, whose reason is
    imposed by the collective, whose reason is imposed by my body.
    """
    chain: tuple

    def __post_init__(self):
        if not self.chain:
            raise ValueError("a reason needs at least one imposer")

    @property
    def imposer(self) -> Imposer:
        return self.chain[0]

    @property
    def ground(self) -> Optional[Body]:
        last = self.chain[-1]
        return last if isinstance(last, Body) else None

    @property
    def grounded(self) -> bool:
        return self.ground is not None and all(isinstance(x, Ref) for x in self.chain[:-1])

    def text(self, third: bool = False) -> str:
        def name(x):
            # in the nested statement the speaker is the other person, so "my body" is their own
            return "the other's own body" if (third and x is Body.MINE) else x.value
        parts = [f"a reason imposed by {name(x)}" for x in self.chain]
        return ", which rests on ".join(parts)


def reason(*chain: Imposer) -> Reason:
    return Reason(tuple(chain))


# ----------------------------------------------------------------------------- the two kinds of clause

@dataclass(frozen=True)
class Do:
    """Acting to fulfil a need."""
    need: Need
    wisher: Ref
    reason: Reason
    side: Side = Side.ME


@dataclass(frozen=True)
class Show:
    """Showing an act, or no act, to a particular person. Fulfils no need."""
    need: Need
    acting: bool              # True: shows the act. False: shows that there is no act.
    audience: Ref
    wisher: Ref
    reason: Reason
    side: Side = Side.ME      # whose act is being shown


@dataclass(frozen=True)
class Statement:
    do: Do
    show: Show
    partner: Optional["Statement"] = None     # the other person's statement, required for the sexual need

    # ---- properties of a statement

    @property
    def show_matches_do(self) -> bool:
        """Does what is shown agree with what is done (same need, same side, shown as acting)?"""
        return self.show.acting and self.show.need == self.do.need and self.show.side == self.do.side

    @property
    def unmixed(self) -> bool:
        """I wish it, the reason is my own body, and I show what I do without anyone else deciding."""
        return (self.do.wisher is Ref.MYSELF and self.do.reason.chain == (Body.MINE,)
                and self.show.wisher is Ref.MYSELF and self.show.reason.chain == (Body.MINE,)
                and self.show_matches_do)

    def departures(self) -> List[str]:
        """Each way this statement departs from the unmixed one, in words."""
        out = []
        if self.do.wisher is not Ref.MYSELF:
            out.append(f"the doing is desired by {self.do.wisher.value}")
        if self.do.reason.chain != (Body.MINE,):
            out.append(f"the reason for doing passes through {', '.join(x.value for x in self.do.reason.chain)}")
        if self.show.wisher is not Ref.MYSELF:
            out.append(f"the showing is desired by {self.show.wisher.value}")
        if self.show.reason.chain != (Body.MINE,):
            out.append(f"the reason for showing passes through {', '.join(x.value for x in self.show.reason.chain)}")
        if not self.show_matches_do:
            out.append("what is shown differs from what is done")
        return out


# ----------------------------------------------------------------------------- rules per need

def allowed_grounds(need: Need) -> tuple:
    """Which bodies can ground a reason for this need."""
    if need is Need.THIRST:
        return (Body.MINE,)                     # water has no desires and involves no one else
    return (Body.MINE, Body.ANOTHERS)          # nutrition by way of the supply; grooming and sexual directly


def requires_partner(need: Need) -> bool:
    """Only the sexual need cannot be satisfied by myself, so another's statement is nested."""
    return need is Need.SEXUAL


def problems(s: Statement, depth: int = 0) -> List[str]:
    """Every rule the statement breaks. An empty list means it is well formed."""
    out = []
    for label, clause in (("doing", s.do), ("showing", s.show)):
        r = clause.reason
        if not r.grounded:
            out.append(f"the reason for {label} is not grounded in a body")
        elif r.ground not in allowed_grounds(clause.need):
            out.append(f"a reason for {label} about {clause.need.base} cannot be grounded in {r.ground.value}")
    if requires_partner(s.do.need) and s.do.side is Side.ME:
        if s.partner is None:
            out.append("the sexual need needs the other person's statement")
        else:
            if s.partner.do.need is not Need.SEXUAL:
                out.append("the other person's statement must be about the same need")
            if depth < 3:
                out += [f"in the other's statement: {p}" for p in problems(_without_partner_requirement(s.partner), depth + 1)]
    return out


def _without_partner_requirement(s: Statement) -> Statement:
    # The other's statement would in turn need mine. The mutual reference is the recursion;
    # for checking, it is cut at one level.
    return Statement(do=Do(s.do.need, s.do.wisher, s.do.reason, Side.ANOTHER), show=s.show, partner=s.partner)


# ----------------------------------------------------------------------------- normal form

@dataclass(frozen=True)
class Voice:
    """Who is speaking. First person for my statement, third person for the nested one."""
    subj: str
    obj: str
    desire: str
    do_not: str
    third: bool

    def verb(self, need: Need) -> str:
        return need.third if self.third else need.base


I = Voice("I", "me", "desire", "do not", False)
OTHER = Voice("The other", "the other", "desires", "does not", True)


def _wish(wisher: Ref, target: str, what: str, v: Voice) -> str:
    """'{W} desires {target} to {what}.' with the spelling rule for myself."""
    if wisher is Ref.MYSELF:
        if target == v.obj:
            return f"{v.subj} {v.desire} to {what}."
        return f"{v.subj} {v.desire} {target} to {what}."
    name = wisher.value[0].upper() + wisher.value[1:]
    return f"{name} desires {target} to {what}."


def _because(r: Reason, v: Voice) -> str:
    return (f"because {v.subj.lower() if v.subj != 'I' else 'I'} {v.do_not} desire lack of health, "
            f"which would come to {v.obj} for {r.text(v.third)}.")


def render_do(d: Do, v: Voice = I) -> str:
    if d.side is Side.ME:
        first = _wish(d.wisher, v.obj, d.need.base, v)
        second = f"{v.subj} {v.verb(d.need)} {_because(d.reason, v)}"
    else:
        first = _wish(d.wisher, "another", d.need.base, v)
        make = "makes" if v.third else "make"
        second = f"{v.subj} {make} another {d.need.base} {_because(d.reason, v)}"
    return f"{first} {second}"


def render_show(s: Show, v: Voice = I) -> str:
    whose = "" if s.side is Side.ME else "another "
    thing = f"{whose}{s.need.gerund}" if s.acting else f"no {whose}{s.need.noun}"
    aud = "myself" if (s.audience is Ref.MYSELF and not v.third) else s.audience.value
    first = _wish(s.wisher, v.obj, f"show {aud} {thing}", v)
    show = "shows" if v.third else "show"
    second = f"{v.subj} {show} {aud} {thing} {_because(s.reason, v)}"
    return f"{first} {second}"


def render(s: Statement, v: Voice = I, indent: str = "") -> str:
    lines = [indent + render_do(s.do, v), indent + render_show(s.show, v)]
    if s.partner is not None:
        lines.append(indent + "    Within this, the other person's statement:")
        lines.append(render(Statement(s.partner.do, s.partner.show), OTHER, indent + "    "))
    return "\n".join(lines)


# ----------------------------------------------------------------------------- generation

def reasons(need: Need, max_refs: int = 1) -> Iterator[Reason]:
    """Every grounded reason for a need, with up to max_refs decision references before the body."""
    for body in allowed_grounds(need):
        for n in range(max_refs + 1):
            for refs in itertools.product([r for r in Ref if r is not Ref.MYSELF], repeat=n):
                if len(set(refs)) == len(refs):
                    yield Reason(tuple(refs) + (body,))


def statements(need: Need, max_refs: int = 1, with_partner: bool = False) -> Iterator[Statement]:
    """Every flat well-formed statement about my own act for one need."""
    rs = list(reasons(need, max_refs))
    for dw, dr, acting, aud, sw, sr in itertools.product(Ref, rs, (True, False), Ref, Ref, rs):
        yield Statement(Do(need, dw, dr), Show(need, acting, aud, sw, sr))


def unmixed(need: Need) -> Statement:
    mine = reason(Body.MINE)
    return Statement(Do(need, Ref.MYSELF, mine), Show(need, True, Ref.MYSELF, Ref.MYSELF, mine))


# ----------------------------------------------------------------------------- worked scenes

M, CO, AU, CL = Ref.MYSELF, Ref.COLLECTIVE, Ref.AUTHORITY, Ref.CLOSE
MINE, THEIRS = Body.MINE, Body.ANOTHERS

SCENES = {
    "the fast": Statement(
        Do(Need.THIRST, M, reason(MINE)),
        Show(Need.THIRST, False, CO, CO, reason(CO, MINE))),
    "the second plate": Statement(
        Do(Need.NUTRITION, CL, reason(CL, MINE)),
        Show(Need.NUTRITION, True, CO, CO, reason(CO, MINE))),
    "washing hands": Statement(
        Do(Need.GROOMING, AU, reason(CO, THEIRS)),
        Show(Need.GROOMING, False, CL, CL, reason(CL, MINE))),
    "before the visit": Statement(
        Do(Need.GROOMING, CL, reason(CO, THEIRS)),
        Show(Need.GROOMING, False, CO, M, reason(MINE))),
    "the feverish child": Statement(
        Do(Need.THIRST, M, reason(AU, MINE), Side.ANOTHER),
        Show(Need.THIRST, True, CL, M, reason(MINE), Side.ANOTHER)),
    "the village road": Statement(
        Do(Need.SEXUAL, M, reason(MINE)),
        Show(Need.SEXUAL, False, CO, AU, reason(CO, MINE)),
        partner=Statement(
            Do(Need.SEXUAL, M, reason(MINE)),
            Show(Need.SEXUAL, False, CO, AU, reason(CO, MINE)))),
}


if __name__ == "__main__":
    for name, s in SCENES.items():
        print(f"== {name}")
        print(render(s))
        p = problems(s)
        print("   well formed" if not p else "   PROBLEMS: " + "; ".join(p))
        d = s.departures()
        print("   unmixed" if not d else "   departs from unmixed: " + "; ".join(d))
        print()
    print("== the four unmixed statements")
    for n in Need:
        print(render_do(unmixed(n).do))
    print()
    print("== how many flat statements about my own act, with at most one decision reference before the body")
    for n in Need:
        print(f"   {n.base:<9} {sum(1 for _ in statements(n)):>6}   (grounds allowed: {', '.join(b.value for b in allowed_grounds(n))})")
