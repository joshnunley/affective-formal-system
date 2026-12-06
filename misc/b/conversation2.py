"""Conversation with a value: what should be done, given what is given. A moral reasoning system.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

What happens to the thing is not something the agents perceive or misperceive during the conversation.
It is what the conversation evaluates to, the way a sentence in logic evaluates to a truth value.

    GIVEN      what has been said: each agent's stated desire and stated bodily need
    VALUE      resolve(given): what should be done with the thing, or that there is no single should
               because two bodies need it and it cannot go to both
    HIDDEN     what each body actually needs

    A conversation is SOUND when resolve(given) equals resolve(hidden).
    False agreement is a conversation that has a value and is not sound.
"""
from __future__ import annotations

import itertools
from typing import Dict, List, Optional, Tuple

from model5 import WORLD, Agent, Movement, Need, PerceivedDesire, Thing, Voice, encounter


def resolve(m: Movement, desires: Dict[str, Optional[bool]]) -> str:
    """The value of a set of desires about one movement."""
    for_it = sorted(n for n, d in desires.items() if d is True)
    against = sorted(n for n, d in desires.items() if d is False)
    if for_it and against:
        return f"CONFLICT: no single should. The bodies of {' and '.join(for_it + against)} both need {m.thing.value}"
    if for_it:
        return f"the {m.thing.value} should go to {m.to}"
    if against:
        return f"the {m.thing.value} should stay with {m.source}"
    return f"nothing should be done about the {m.thing.value}"


def converse(m: Movement, agents: Dict[str, Agent], actor: str, prior=None,
             truthful: Optional[Dict[str, bool]] = None, quiet: bool = False) -> Tuple[str, str, List[str]]:
    truthful = truthful or {}
    views = encounter(m, agents, actor, prior)
    lines: List[str] = []
    given: Dict[str, Optional[bool]] = {}

    def claim(o: str):
        if truthful.get(o, True):
            return views[o].desire_moves, views[o].desire_reason
        shown = next(iter(views[o].intends_to_show.values()), views[o].desire_moves)
        return (views[o].desire_moves, views[o].desire_reason) if shown == views[o].desire_moves else (None, None)

    for n in agents:
        for o in agents:
            if o == n:
                continue
            v = Voice(agents[n], addressee=o)
            pd = views[n].perceived_desire[o]
            if pd.moves is None:
                q = f"To {o}: do you desire that {v.movement(m, True, actor)}?"
            else:
                what = (f"desire me to {v.movement(m, pd.moves, actor, finite=False)}" if actor == n
                        else f"desire to {v.movement(m, pd.moves, actor, finite=False)}" if actor == o
                        else f"desire that {v.movement(m, pd.moves, actor)}")
                q = f"To {o}: I perceive that you {what}. Is that so?"
            moves, reason = claim(o)
            given[o] = moves
            vo = Voice(agents[o])
            if moves is None:
                a = f"I have no desire about it. My body does not need {m.thing.value}."
            else:
                clause = f"to {vo.movement(m, moves, actor, finite=False)}" if actor == o else f"that {vo.movement(m, moves, actor)}"
                a = f"I desire {clause}, {vo.because(reason, o)}."
            lines += [f"{n}: {q}", f"{o}: {a}"]
    value = resolve(m, given)
    hidden = resolve(m, {n: views[n].desire_moves for n in agents})
    if not quiet:
        for ln in lines:
            print("   " + ln)
        print(f"\n   VALUE, from what is given:   {value}")
        print(f"   from what is hidden:         {hidden}")
        print(f"   {'SOUND' if value == hidden else 'NOT SOUND: false agreement'}\n")
    return value, hidden, lines


if __name__ == "__main__":
    def pair(policy, mother_needs=(Thing.WATER,)):
        return {"Ana": Agent("Ana", [Thing.WATER], {Thing.FOOD: "Mother"}, {"Mother": "someone close"}, policy),
                "Mother": Agent("Mother", list(mother_needs), {}, {"Ana": "someone close"})}
    water = Movement(Thing.WATER, "Mother", "Ana")
    believes = {"Ana": {"Mother": PerceivedDesire(False, Need("Mother", Thing.WATER))}}
    for title, ag, tr in (("A. Ana wrongly believes Mother needs the water.", pair("comply", ()), None),
                          ("B. Both bodies need the water.", pair("conceal"), None),
                          ("C. Both need it, and Ana does not answer truthfully.", pair("conceal"), {"Ana": False})):
        print("=" * 100 + "\n" + title + "\n")
        converse(water, ag, "Ana", believes, tr)
    print("=" * 100 + "\nEvery two-agent case:")
    for label, tr in (("truthful answers", None), ("the one acting may be untruthful", {"A": False})):
        sound = total = 0; values = {}
        for a_n, b_n, dep, pol, pm, src in itertools.product((True, False), (True, False), (True, False), ("open", "comply", "conceal"), (None, True, False), ("B", WORLD)):
            agents = {"A": Agent("A", [Thing.WATER] if a_n else [], {Thing.FOOD: "B"} if dep else {}, {"B": "someone close"}, pol),
                      "B": Agent("B", [Thing.WATER] if b_n else [], {}, {"A": "someone close"})}
            prior = None if pm is None else {"A": {"B": PerceivedDesire(pm, Need("B", Thing.WATER) if not pm else Need("A", Thing.WATER))}}
            v, h, _ = converse(Movement(Thing.WATER, src, "A"), agents, "A", prior, tr, quiet=True)
            total += 1; sound += v == h
            k = "no single should" if v.startswith("CONFLICT") else "a single should"
            values[k] = values.get(k, 0) + 1
        print(f"   {label}: {total} conversations, sound {sound}, values {values}")
