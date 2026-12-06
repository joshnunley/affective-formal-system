"""Sentences generated from a hidden internal state: a body's needs, passed through a network of ambiguities.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

    HIDDEN STATE   what a body needs: a set of (whose, thing). For oneself this is ("me", "water") and so on.
    NETWORK        a person's ambiguities, as arrows between states. An arrow A -> B means: when A is the case,
                   it comes to the person as B. Two arrows out of one state mean the person cannot tell which.
                   Arrows can change the thing (thirst comes as hunger) or the person (my need comes as yours).
    EXPRESSION     follow the arrows from the hidden state until they stop. What is reached is what the person says.
    INTERNAL FORM  the fixed sentence form, written from what is reached. It describes the internal state. It is
                   never spoken aloud.
    SPOKEN         what the person says aloud: short, and without the reason. Generated from the same state.

A person with no arrows says what is so. Disambiguation is finding and removing an arrow.
"""
from __future__ import annotations

import itertools
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

State = Tuple[str, str]                     # (whose, thing)
Network = Dict[State, Tuple[State, ...]]     # arrows out of each state; absent or empty means none

ME, OTHER = "me", "Mother"
THINGS = ("water", "food")
STATES: Tuple[State, ...] = tuple((w, t) for w in (ME, OTHER) for t in THINGS)


def step(net: Network, states: FrozenSet[State]) -> FrozenSet[State]:
    out: Set[State] = set()
    for s in states:
        out.update(net.get(s) or (s,))
    return frozenset(out)


def express(net: Network, hidden: FrozenSet[State], limit: int = 8) -> Tuple[List[FrozenSet[State]], bool]:
    """The path from the hidden state to what is said. Returns the path and whether it settles."""
    path = [hidden]
    for _ in range(limit):
        nxt = step(net, path[-1])
        if nxt == path[-1]:
            return path, True
        if nxt in path:
            return path + [nxt], False              # it goes round and never settles
        path.append(nxt)
    return path, False


# ----------------------------------------------------------------------------- the fixed sentence form

def _body(whose: str) -> str:
    return "my body needs" if whose == ME else f"{whose}'s body needs"


def sentence(said: FrozenSet[State]) -> str:
    if not said:
        return "I have no desire. My body does not need food or water."
    whos = sorted({w for w, _ in said}, key=lambda w: w != ME)
    things = [t for t in THINGS if any(x == t for _, x in said)]
    if len(said) == 1:
        (w, t), = said
        to, health = ("myself", "me") if w == ME else (w, w)
        src = "the world"
        return (f"I desire to bring {t} from {src} to {to}, because I do not desire lack of health, "
                f"which would come to {health} because {_body(w)} {t}.")
    who_txt = " or ".join("my body" if w == ME else f"{w}'s body" for w in whos)
    to = " or ".join("myself" if w == ME else w for w in whos)
    return (f"I desire to bring {' or '.join(things)} from the world to {to}, because I do not desire lack of health, "
            f"which would come to {' or '.join('me' if w == ME else w for w in whos)} because I perceive that {who_txt} "
            f"needs {' or '.join(things)}. I cannot tell which.")


def spoken(said: FrozenSet[State]) -> str:
    """What is said aloud. It names what is wanted and for whom, and leaves the reason out."""
    if not said:
        return "I'm fine."
    things = [t for t in THINGS if any(x == t for _, x in said)]
    whos = sorted({w for w, _ in said}, key=lambda w: w != ME)
    if len(said) == 1:
        (w, t), = said
        return f"I want some {t}." if w == ME else f"{w} should have some {t}."
    if whos == [ME]:
        return f"I want something. Some {' or some '.join(things)}."
    return f"Someone should have some {' or some '.join(things)}."


def describe(net: Network) -> str:
    def nm(s: State) -> str:
        return ("my " if s[0] == ME else s[0] + "'s ") + ("thirst" if s[1] == "water" else "hunger")
    arrows = [f"{nm(a)} comes as {' or '.join(nm(b) for b in bs)}" for a, bs in net.items() if bs and bs != (a,)]
    return "; ".join(arrows) if arrows else "no arrows"


# ----------------------------------------------------------------------------- the listener

def _direct(state: State) -> str:
    whose, thing = state
    return f"Is it {thing} that your own body needs?" if whose == ME else f"Is it {thing} that {whose}'s body needs?"


def _who(w: str) -> str:
    return "Ana" if w == ME else w


def _plan(net: Network, said: FrozenSet[State], knows: bool) -> Tuple[List[State], int]:
    """The order in which to try meeting needs: what was said first; then, if the listener knows this person's
    arrows, what could lie behind it. Returns the planned part and how many states are left unordered."""
    order: List[State] = sorted(said)
    if knows:
        frontier = set(said)
        for _ in range(len(STATES)):
            back = sorted({a for a, bs in net.items() for b in bs if b in frontier and a not in order})
            if not back:
                break
            order += back
            frontier = set(back)
    return order, len(STATES) - len(order)


def listen(net: Network, hidden: FrozenSet[State], knows: bool = False, quiet: bool = False) -> Dict[str, object]:
    """Everything Ana says, to any question, comes through her network. Asking cannot reach the need.
    What can: meeting a need and seeing whether what she says stops. When the right one is met, the arrow
    that hid it can be named and removed."""
    net = dict(net)
    state = set(hidden)
    def now() -> FrozenSet[State]:
        return express(net, frozenset(state))[0][-1]
    said = now()
    lines = [f"   [hidden: {', '.join(('her body needs ' if w == ME else w + chr(39) + 's body needs ') + t for w, t in sorted(hidden))}]",
             f"   [network: {describe(net)}]",
             f"   Ana, aloud: {spoken(said)}",
             f"      [internal form, not spoken: {sentence(said)}]"]
    if said != hidden:
        lines += ["   Listener, aloud: What is it that you need?", f"   Ana, aloud: {spoken(said)}"]
        for st in sorted(hidden):
            lines += [f"   Listener, aloud: {_direct(st)}", f"   Ana, aloud: {'Yes.' if st in said else 'No.'} {spoken(said)}"]
    planned, rest = _plan(net, said, knows)
    order = planned + [x for x in STATES if x not in planned]
    tries, found = 0, None
    for st in order:
        tries += 1
        lines.append(f"   Listener brings {st[1]} to {_who(st[0])}.")
        lines.append("   Listener, aloud: Do you still want something?")
        if st in state:
            state.discard(st)
        lines.append(f"   Ana, aloud: {'No. ' + spoken(frozenset()) if not state else 'Yes. ' + spoken(now())}")
        if not state:
            found = st
            break
    clear = said == hidden
    if found and not clear:
        lines.append(f"   Listener, aloud: It was {found[1]} that {'your own' if found[0] == ME else found[0] + chr(39) + 's'} body needed.")
        net.pop(found, None)                                      # the arrow is named, and goes
        again = express(net, hidden)[0][-1]
        lines.append(f"   [the arrow out of that need is removed. The next time her body needs {found[1]}:]")
        lines.append(f"   Ana, aloud: {spoken(again)}")
    # expected number of tries if the unplanned states are tried in no particular order
    if found in planned:
        expected = planned.index(found) + 1
    else:
        expected = len(planned) + (rest + 1) / 2
    end = ("CLEAR" if clear else "DISAMBIGUATED") + f": met on try {tries}"
    if not quiet:
        print("\n".join(lines))
        print(f"   => {end}\n")
    return {"tries": expected, "clear": clear}


def survey() -> None:
    """Every network in which each state has exactly one arrow (to itself or to another): 4^4 = 256."""
    tot = {False: 0.0, True: 0.0}
    n = clear = 0
    for targets in itertools.product(STATES, repeat=len(STATES)):
        net = {s: (t,) for s, t in zip(STATES, targets)}
        for h in (frozenset({(ME, "water")}), frozenset({(ME, "food")})):
            n += 1
            for k in (False, True):
                r = listen(net, h, k, quiet=True)
                tot[k] += r["tries"]
            clear += r["clear"]
    print(f"Every network with one arrow out of each state (256), for each of her two needs ({n} cases); {clear} are clear.")
    print(f"   things brought before the need is met, on average, by a listener who does not know her arrows: {tot[False] / n:.2f}")
    print(f"   by a listener who does know them:                                                             {tot[True] / n:.2f}")


if __name__ == "__main__":
    W, Fd = (ME, "water"), (ME, "food")
    thirsty = frozenset({W})
    print("1. No arrows.")
    listen({}, thirsty)
    print("2. Thirst comes as hunger.")
    listen({W: (Fd,)}, thirsty)
    print("3. Her thirst comes as her hunger, and her hunger comes as Mother's hunger. A listener who knows her arrows.")
    listen({W: (Fd,), Fd: ((OTHER, "food"),)}, thirsty, knows=True)
    survey()
