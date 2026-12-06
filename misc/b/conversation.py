"""Conversation on top of model5: does it end in disambiguation, or in a limited resource actually in conflict?

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

After an encounter, every perception an agent holds of another is UNVERIFIED. A conversation is a
sequence of questions, each about one unverified slot, and answers. An answer replaces the perception.

The claim being tested, in the model's own terms:

    If every answer is truthful, a conversation over one movement ends after finitely many questions in
    exactly one of two states:

      DISAMBIGUATED      no one's bodily need is opposed to anyone else's; the movement goes the way
                         everyone with a stake desires.
      RESOURCE CONFLICT  two bodies need the same thing and it cannot go to both.

    If some answer is not truthful, it can end in a third state: FALSE AGREEMENT.
"""
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from model5 import (WORLD, Agent, Movement, Need, PerceivedDesire, Thing, View, Voice, encounter, gaps, render)


def _say_desire(v: Voice, m: Movement, moves: Optional[bool], reason: Optional[Need], actor: str, owner: str) -> str:
    if moves is None:
        return f"I have no desire about it. My body does not need {m.thing.value}."
    clause = (f"to {v.movement(m, moves, actor, finite=False)}" if actor == owner else f"that {v.movement(m, moves, actor)}")
    return f"I desire {clause}, {v.because(reason, owner)}."


def converse(m: Movement, agents: Dict[str, Agent], actor: str, prior=None,
             truthful: Optional[Dict[str, bool]] = None, quiet: bool = False) -> Tuple[str, List[str]]:
    truthful = truthful or {}
    views = encounter(m, agents, actor, prior)
    lines: List[str] = []
    said: Dict[str, Tuple[Optional[bool], Optional[Need]]] = {}

    def claim(o: str):
        """What o says they desire. Truthful: their own desire. Otherwise: whatever fits what they showed."""
        if truthful.get(o, True):
            return views[o].desire_moves, views[o].desire_reason
        shown = next(iter(views[o].intends_to_show.values()), views[o].desire_moves)
        if shown == views[o].desire_moves:
            return views[o].desire_moves, views[o].desire_reason
        return None, None                                  # denies having any stake

    for n in agents:                                       # each agent verifies each perception they hold
        for o in agents:
            if o == n:
                continue
            v = Voice(agents[n], addressee=o)
            pd = views[n].perceived_desire[o]
            who = o
            if pd.moves is None:
                q = f"To {who}: do you desire that {v.movement(m, True, actor)}?"
            else:
                what = (f"desire me to {v.movement(m, pd.moves, actor, finite=False)}" if actor == n
                        else f"desire to {v.movement(m, pd.moves, actor, finite=False)}" if actor == o
                        else f"desire that {v.movement(m, pd.moves, actor)}")
                q = f"To {who}: I perceive that you {what}. Is that so?"
            moves, reason = claim(o)
            said[o] = (moves, reason)
            lines.append(f"{n}: {q}")
            lines.append(f"{o}: {_say_desire(Voice(agents[o]), m, moves, reason, actor, o)}")
            views[n].perceived_desire[o] = PerceivedDesire(moves, reason)
            if o == actor and views[n].perceived_act.get(actor) is not None:
                lines.append(f"{n}: To {who}: I perceived that {v.movement(m, views[n].perceived_act[actor], actor)}. Is that what you did?")
                did = views[actor].did if truthful.get(actor, True) else views[n].perceived_act[actor]
                lines.append(f"{actor}: {Voice(agents[actor]).movement(m, did, actor)}.")
                views[n].perceived_act[actor] = did

    # ---- the end state, judged from outside
    stakes = {n: (views[n].desire_moves, views[n].desire_reason) for n in agents if views[n].desire_moves is not None}
    for_it = [n for n, (mv, _) in stakes.items() if mv]
    against = [n for n, (mv, _) in stakes.items() if not mv]
    wrong = [n for n in agents for o in agents if o != n
             and (views[n].perceived_desire[o].moves != views[o].desire_moves)]
    wrong += [n for n in agents if n != actor and views[n].perceived_act.get(actor) not in (None, views[actor].did)]
    if wrong:
        outcome = "FALSE AGREEMENT: " + ", ".join(sorted(set(wrong))) + " still holds a perception that is not so"
    elif for_it and against:
        thing = m.thing.value
        outcome = f"RESOURCE CONFLICT: the bodies of {' and '.join(for_it + against)} both need {thing}, and it cannot go to both"
    else:
        way = "moves" if for_it else ("stays" if against else "is of no concern to anyone")
        outcome = f"DISAMBIGUATED: no need is opposed to another; the {m.thing.value} {way}"
    if not quiet:
        for ln in lines:
            print("   " + ln)
        print(f"\n   => {outcome}  ({len(lines) // 2} questions)\n")
    return outcome, lines


def scene(title: str, m: Movement, agents: Dict[str, Agent], actor: str, prior=None, truthful=None):
    print("=" * 100 + f"\n{title}\n")
    views = encounter(m, agents, actor, prior)
    print("   Before any conversation, from outside:")
    for g in gaps(views, agents, actor) or ["no gaps"]:
        print("     - " + g)
    print("\n   The conversation:")
    return converse(m, agents, actor, prior, truthful)


def exhaustive() -> Dict[str, int]:
    """Every combination of two agents' needs, dependence, policy and prior perception, with truthful answers."""
    import itertools
    counts: Dict[str, int] = {}
    for a_needs, b_needs, dep, policy, prior_moves, src in itertools.product(
            (True, False), (True, False), (True, False), ("open", "comply", "conceal"), (None, True, False), ("B", WORLD)):
        agents = {"A": Agent("A", [Thing.WATER] if a_needs else [], {Thing.FOOD: "B"} if dep else {}, {"B": "someone close"}, policy),
                  "B": Agent("B", [Thing.WATER] if b_needs else [], {}, {"A": "someone close"})}
        m = Movement(Thing.WATER, src, "A")
        prior = None if prior_moves is None else {"A": {"B": PerceivedDesire(prior_moves, Need("B", Thing.WATER) if not prior_moves else Need("A", Thing.WATER))}}
        outcome, _ = converse(m, agents, "A", prior, quiet=True)
        key = outcome.split(":")[0]
        counts[key] = counts.get(key, 0) + 1
    return counts


if __name__ == "__main__":
    def pair(policy, mother_needs=(Thing.WATER,)):
        return {"Ana": Agent("Ana", [Thing.WATER], {Thing.FOOD: "Mother"}, {"Mother": "someone close"}, policy),
                "Mother": Agent("Mother", list(mother_needs), {}, {"Ana": "someone close"})}
    water = Movement(Thing.WATER, "Mother", "Ana")
    believes = {"Ana": {"Mother": PerceivedDesire(False, Need("Mother", Thing.WATER))}}

    scene("A. Ana wrongly believes Mother needs the water, and went without.", water, pair("comply", ()), "Ana", believes)
    scene("B. Both bodies do need the water. Ana took it and concealed it.", water, pair("conceal"), "Ana", believes)
    scene("C. The same as B, but Ana does not answer truthfully.", water, pair("conceal"), "Ana", believes, {"Ana": False})

    print("=" * 100 + "\nEvery two-agent case in the model, with truthful answers (144 combinations):")
    for k, v in sorted(exhaustive().items()):
        print(f"   {k:<18} {v}")
