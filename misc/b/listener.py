"""Chains of affective reasoning, and an ideal listener who finds the gaps in them.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

A CHAIN is one speaker's reasoning about one movement: claims about bodily needs and desires, ending in what
the speaker concludes should be done. A chain is VALID when every link holds:

    1. every desire in it rests on a bodily need
    2. the speaker's own need is felt clearly, not merely perceived as one of several
    3. every other agent with a stake appears in it
    4. what is said of another agent has been confirmed by that agent, not only perceived
    5. the speaker does not act against their own desire out of dependence on someone
    6. the conclusion is what follows from the claims

The IDEAL LISTENER checks each link and, for each one that fails, asks the question that would repair it.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

WORLD = "the world"


@dataclass(frozen=True)
class Movement:
    thing: str
    source: str
    to: str


@dataclass
class Claim:
    """One line of the chain: whose desire, which way, on what need, and how the speaker comes to say it."""
    whose: str
    moves: Optional[bool]                 # desires it to move, to stay, or (None) has no desire about it
    need: Optional[Tuple[str, ...]] = None     # the thing(s) their body needs; more than one means it is mixed
    how: str = "feel"                     # feel: my own, directly | perceive: I perceive it | told: they said so


@dataclass
class Chain:
    speaker: str
    movement: Movement
    claims: List[Claim]
    should_move: bool                     # the conclusion: I bring it, or I leave it
    depends: Optional[Tuple[str, str]] = None     # (thing, on whom): my body needs this from them


# ----------------------------------------------------------------------------- wording

def _act(m: Movement, moves: bool, speaker: str, finite: bool = True, you: Optional[str] = None) -> str:
    def p(name):
        return "myself" if name == speaker else ("you" if name == you else name)
    lead = "I " if finite else ""
    return f"{lead}bring {m.thing} from {p(m.source)} to {p(m.to)}" if moves else f"{lead}leave {m.thing} with {p(m.source)}, away from {p(m.to)}"


def _needs(names: Tuple[str, ...]) -> str:
    return names[0] if len(names) == 1 else " or ".join(names)


def say(c: Chain) -> List[str]:
    m, me = c.movement, c.speaker
    out = []
    for cl in c.claims:
        if cl.whose == me:
            if cl.moves is None:
                out.append("I have no desire about it.")
                continue
            line = f"I desire to {_act(m, cl.moves, me, False)}"
            if cl.need:
                per = "I perceive that " if (cl.how == "perceive" or len(cl.need) > 1) else ""
                line += f", because I do not desire lack of health, which would come to me because {per}my body needs {_needs(cl.need)}"
            out.append(line + ".")
        else:
            lead = "I perceive that " if cl.how == "perceive" else ""
            verb = "has told me that they desire" if cl.how == "told" else "desires"
            if cl.moves is None:
                out.append(f"{lead}{cl.whose} {'has told me that they have' if cl.how == 'told' else 'has'} no desire about it.")
                continue
            line = f"{lead}{cl.whose} {verb} me to {_act(m, cl.moves, me, False)}"
            if cl.need:
                per = "I perceive that " if cl.how == "perceive" else ""
                line += f", because {per}they do not desire lack of health, which would come to {cl.whose} because {cl.whose}'s body needs {_needs(cl.need)}"
            out.append(line + ".")
    tail = ""
    if c.depends:
        tail = f", because I do not desire lack of health, which would come to me because my body needs {c.depends[0]} from {c.depends[1]}"
    out.append(f"So I should {_act(m, c.should_move, me, False)}{tail}.")
    return out


# ----------------------------------------------------------------------------- the ideal listener

def follows(c: Chain) -> Optional[bool]:
    """What the claims, taken as given, say should be done. None: no single should."""
    wants = [cl.moves for cl in c.claims if cl.moves is not None]
    if not wants:
        return None
    return wants[0] if all(w == wants[0] for w in wants) else None


def listen(c: Chain) -> List[Tuple[str, str]]:
    """Each gap in the chain, with the question that would repair it."""
    m, me = c.movement, c.speaker
    gaps = []
    mine = next((cl for cl in c.claims if cl.whose == me), None)
    if mine is None:
        gaps.append(("the speaker's own desire is missing", f"To {me}: do you desire that you {_act(m, True, me, False).replace('myself', 'yourself')}?"))
    elif mine.moves is not None and not mine.need:
        gaps.append(("a desire with no bodily need under it", f"To {me}: what does your body need, that you desire this?"))
    elif mine.need and (len(mine.need) > 1 or mine.how == "perceive"):
        for t in mine.need:
            gaps.append(("the speaker's own need is perceived, not felt clearly", f"To {me}: I perceive that no one brings {t} to you. Is that so?"))
    for who in (m.source, m.to):
        if who in (me, WORLD):
            continue
        cl = next((x for x in c.claims if x.whose == who), None)
        if cl is None:
            gaps.append((f"{who} has a stake and does not appear", f"To {who}: do you desire that {me} {_act(m, True, me, False).replace('myself', 'themselves').replace('bring', 'brings')}?"))
        elif cl.how == "perceive":
            q = (f"To {who}: {me} perceives that you desire them to {_act(m, cl.moves, me, False).replace('myself', 'themselves').replace(who, 'you')}. Is that so?"
                 if cl.moves is not None else f"To {who}: {me} perceives that you have no desire about it. Is that so?")
            gaps.append((f"what is said of {who} is perceived, not confirmed", q))
        elif cl.moves is not None and not cl.need:
            gaps.append((f"{who}'s desire has no bodily need under it", f"To {who}: what does your body need, that you desire this?"))
    if c.depends:
        thing, on = c.depends
        gaps.append((f"the speaker acts out of dependence on {on} for {thing}",
                     f"To {on}: do you desire to leave {thing} with yourself, away from {me}, if {me} does what they desire?"))
    f = follows(c)
    if not c.depends:
        if f is None and any(cl.moves is not None for cl in c.claims):
            gaps.append(("the claims are opposed, so no single should follows", "To both: do both bodies need it, and can it not go to both?"))
        elif f is not None and f != c.should_move:
            gaps.append(("the conclusion is not what follows from the claims", f"To {me}: what you have said leads to the other conclusion. What have you left out?"))
    return gaps


def show(title: str, c: Chain):
    print("\n" + title)
    for line in say(c):
        print("   " + line)
    g = listen(c)
    if not g:
        print("   => VALID. The listener has nothing to ask.")
    for why, q in g:
        print(f"   => GAP: {why}.\n      {q}")


if __name__ == "__main__":
    w_world = Movement("water", WORLD, "Ana")
    w = Movement("water", "Mother", "Ana")
    show("1. Nothing is missing.",
         Chain("Ana", w_world, [Claim("Ana", True, ("water",))], True))
    show("2. Nothing is missing, with another person involved.",
         Chain("Ana", w, [Claim("Ana", True, ("water",)), Claim("Mother", None, how="told")], True))
    show("3. Mother has a stake and is left out.",
         Chain("Ana", w, [Claim("Ana", True, ("water",))], True))
    show("4. What Ana says of Mother is only her perception.",
         Chain("Ana", w, [Claim("Ana", True, ("water",)), Claim("Mother", False, ("water",), "perceive")], False))
    show("5. A desire with nothing under it.",
         Chain("Ana", w, [Claim("Ana", True), Claim("Mother", None, how="told")], True))
    show("6. Ana cannot tell what her own body needs.",
         Chain("Ana", w, [Claim("Ana", True, ("food", "water")), Claim("Mother", None, how="told")], True))
    show("7. Ana goes against her own desire because she depends on Mother.",
         Chain("Ana", w, [Claim("Ana", True, ("water",)), Claim("Mother", None, how="told")], False, depends=("food", "Mother")))
    show("8. The conclusion does not follow.",
         Chain("Ana", w, [Claim("Ana", True, ("water",)), Claim("Mother", None, how="told")], False))
    show("9. Both have said they need it.",
         Chain("Ana", w, [Claim("Ana", True, ("water",)), Claim("Mother", False, ("water",), "told")], True))
