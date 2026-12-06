"""Fifth formal model: several agents, each with their own perspective.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

Every sentence is written from one person's side, and keeps apart what that person desires and what they perceive.

    I desire           a movement, because a body needs something          (my own; I have it directly)
    I perceive         another's desire, another's need, another's act      (never certain; may be unknown)
    I do               a movement
    I intend to show   a movement, to someone                               (may differ from what I do)

A MOVEMENT is a thing going from a source to someone, or staying where it is.

An ENCOUNTER is one movement with one agent acting. Each agent ends up with a VIEW: their own block
of sentences. Views are never checked against each other from inside. From outside one can compute

    gaps        where two views, or a view and the facts, disagree
    reduction   the shortest form of a view, dropping lines that add nothing
    queries     what a view does not contain, phrased as the question that would fill it
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class Thing(Enum):
    WATER = "water"
    FOOD = "food"
    PARTNER = "a partner"


WORLD = "the world"


@dataclass(frozen=True)
class Movement:
    thing: Thing
    source: str          # an agent's name, or the world
    to: str              # an agent's name


@dataclass(frozen=True)
class Need:
    whose: str
    thing: Thing
    source: Optional[str] = None      # set when the thing has to come from a particular agent


@dataclass
class Agent:
    name: str
    needs: List[Thing] = field(default_factory=list)                 # what this body needs now
    depends_on: Dict[Thing, str] = field(default_factory=dict)       # what this body needs from whom
    sees_as: Dict[str, str] = field(default_factory=dict)            # how this agent refers to each other agent
    policy: str = "open"       # open | comply | conceal: what to do when someone I depend on desires otherwise
    sees_through: bool = False  # perceives what was done even when something else was shown


# ----------------------------------------------------------------------------- a view: one agent's block of sentences

@dataclass
class PerceivedDesire:
    moves: Optional[bool] = None       # None: I have no perception of what they desire
    reason: Optional[Need] = None      # None: I have no perception of why


@dataclass
class View:
    owner: str
    movement: Movement
    desire_moves: Optional[bool] = None
    desire_reason: Optional[Need] = None
    perceived_desire: Dict[str, PerceivedDesire] = field(default_factory=dict)
    did: Optional[bool] = None
    did_reason: Optional[Need] = None
    intends_to_show: Dict[str, bool] = field(default_factory=dict)
    perceived_act: Dict[str, Optional[bool]] = field(default_factory=dict)


# ----------------------------------------------------------------------------- wording, always from the owner's side

class Voice:
    def __init__(self, me: Agent, addressee: Optional[str] = None):
        self.me = me
        self.addressee = addressee      # when speaking to someone directly, they are "you"

    def ref(self, name: str, form: str = "subj") -> str:
        if name == self.me.name:
            return {"subj": "I", "obj": "me", "self": "myself", "poss": "my"}[form]
        if name == WORLD:
            return WORLD
        if name == self.addressee:
            return {"subj": "you", "obj": "you", "self": "yourself", "poss": "your"}[form]
        # Names stand in for the kind of decision-making body wherever the kind would be inferred from the
        # name (Mother: someone close; the elder: authority; the group: the collective). The kind itself
        # stays recorded in sees_as.
        return name + "'s" if form == "poss" else name

    def movement(self, m: Movement, moves: bool, actor: str, finite: bool = True) -> str:
        """The movement as a clause with the actor as subject."""
        third = actor != self.me.name
        you = actor == self.addressee
        v = (lambda b: b + "s") if (third and finite and not you) else (lambda b: b)
        lead = (self.ref(actor) + " ") if finite else ""
        def party(name):
            if name == actor:
                return "yourself" if you else ("themselves" if third else "myself")
            return self.ref(name, "obj")
        if m.thing is Thing.PARTNER:
            other = m.source if actor == m.to else m.to
            body = "your" if you else ("their" if third else "my")
            return (f"{lead}{v('join')} {body} body with {self.ref(other, 'poss')}" if moves
                    else f"{lead}{v('keep')} {body} body apart from {self.ref(other, 'poss')}")
        return (f"{lead}{v('bring')} {m.thing.value} from {party(m.source)} to {party(m.to)}" if moves
                else f"{lead}{v('leave')} {m.thing.value} with {party(m.source)}, away from {party(m.to)}")

    def need(self, n: Need) -> str:
        src = f" from {self.ref(n.source, 'obj')}" if n.source else ""
        return f"{self.ref(n.whose, 'poss')} body needs {n.thing.value}{src}"

    def because(self, n: Need, holder: str, perceived: bool = False) -> str:
        subj = "I do" if holder == self.me.name else "they do"
        p = "I perceive that " if perceived else ""
        return (f"because {p}{subj} not desire lack of health, which would come to {self.ref(n.whose, 'obj')} "
                f"because {self.need(n)}")


def render(view: View, agents: Dict[str, Agent], actor: str) -> List[str]:
    v = Voice(agents[view.owner])
    m = view.movement
    out = []
    if view.desire_moves is not None:
        out.append(f"I desire that {v.movement(m, view.desire_moves, actor)}, {v.because(view.desire_reason, view.owner)}."
                   if actor != view.owner else
                   f"I desire to {v.movement(m, view.desire_moves, actor, finite=False)}, {v.because(view.desire_reason, view.owner)}.")
    for other, pd in view.perceived_desire.items():
        who = v.ref(other)
        if pd.moves is None:
            continue
        what = (f"desires me to {v.movement(m, pd.moves, actor, finite=False)}" if actor == view.owner
                else f"desires to {v.movement(m, pd.moves, actor, finite=False)}" if actor == other
                else f"desires that {v.movement(m, pd.moves, actor)}")
        why = f", {v.because(pd.reason, other, perceived=True)}" if pd.reason else ""
        out.append(f"I perceive that {who} {what}{why}.")
    if view.did is not None:
        why = f", {v.because(view.did_reason, view.owner)}" if view.did_reason else ""
        out.append(f"{v.movement(m, view.did, actor)}{why}.")
        for other, shown in view.intends_to_show.items():
            out.append(f"I intend to show {v.ref(other, 'obj')} that {v.movement(m, shown, actor)}.")
    for other, act in view.perceived_act.items():
        if act is not None:
            out.append(f"I perceive that {v.movement(m, act, other)}.")
    return out


# ----------------------------------------------------------------------------- an encounter

def own_desire(a: Agent, m: Movement):
    """What this body's needs make it desire about the movement, if anything."""
    if m.thing is Thing.PARTNER:
        return (True, Need(a.name, Thing.PARTNER)) if (a.name in (m.source, m.to) and Thing.PARTNER in a.needs) else (None, None)
    if a.name == m.to and m.thing in a.needs:
        return True, Need(a.name, m.thing)
    if a.name == m.source and m.thing in a.needs:
        return False, Need(a.name, m.thing)
    return None, None


def encounter(m: Movement, agents: Dict[str, Agent], actor: str,
              prior: Optional[Dict[str, Dict[str, PerceivedDesire]]] = None) -> Dict[str, View]:
    """One agent acts on one movement. Returns each agent's view. prior[x][y] is what x already perceives of y."""
    prior = prior or {}
    views = {n: View(n, m) for n in agents}
    for n, a in agents.items():
        views[n].desire_moves, views[n].desire_reason = own_desire(a, m)
        for other in agents:
            if other != n:
                views[n].perceived_desire[other] = prior.get(n, {}).get(other, PerceivedDesire())

    me, mine = agents[actor], views[actor]
    want = mine.desire_moves
    # who, among those I depend on, do I perceive to desire otherwise?
    opposed = [o for o, pd in mine.perceived_desire.items()
               if pd.moves is not None and want is not None and pd.moves != want and o in me.depends_on.values()]
    act, reason = want, mine.desire_reason
    if want is None:                                   # no desire of my own: I follow one I perceive
        lead = next((o for o, pd in mine.perceived_desire.items() if pd.moves is not None), None)
        if lead is not None:
            act, reason = mine.perceived_desire[lead].moves, mine.perceived_desire[lead].reason
    shows = {o: act for o in agents if o != actor}
    if opposed:
        o = opposed[0]
        thing = next(t for t, src in me.depends_on.items() if src == o)
        if me.policy == "comply":
            act, reason = mine.perceived_desire[o].moves, Need(actor, thing, o)
            shows = {x: act for x in agents if x != actor}
        elif me.policy == "conceal":
            shows[o] = mine.perceived_desire[o].moves
    mine.did, mine.did_reason, mine.intends_to_show = act, reason, ({} if act is None else shows)

    for n, a in agents.items():                        # everyone else perceives the act, and reads a desire from it
        if n == actor or act is None:
            continue
        seen = act if a.sees_through else shows[n]
        views[n].perceived_act[actor] = seen
        if m.thing is Thing.PARTNER:
            why = Need(actor, Thing.PARTNER) if seen else None
        elif seen:
            why = Need(m.to, m.thing)
        else:
            why = Need(m.source, m.thing) if m.source in agents else None
        if why is not None and why.whose == n and why.thing not in a.needs:
            why = None          # I would not explain their act by a need I know my own body does not have
        views[n].perceived_desire[actor] = PerceivedDesire(seen, why)
    return views


# ----------------------------------------------------------------------------- from outside: gaps, reduction, queries

def gaps(views: Dict[str, View], agents: Dict[str, Agent], actor: str) -> List[str]:
    out = []
    a = views[actor]
    for o, shown in a.intends_to_show.items():
        if shown != a.did:
            out.append(f"{actor} did one thing and intended to show {o} another")
        seen = views[o].perceived_act.get(actor)
        if seen is not None and seen != shown:
            out.append(f"{o} perceived something other than what {actor} intended to show")
        if seen is not None and seen != a.did:
            out.append(f"{o} perceives an act that did not happen")
    for n, v in views.items():
        for o, pd in v.perceived_desire.items():
            true = views[o].desire_moves
            if pd.moves is not None and true is not None and pd.moves != true:
                out.append(f"{n} perceives a desire in {o} that {o} does not have")
            if pd.reason is not None and pd.reason.whose in agents and pd.reason.source is None \
                    and pd.reason.thing not in agents[pd.reason.whose].needs:
                out.append(f"{n} perceives a need in {pd.reason.whose} that their body does not have")
    if a.did is not None and a.desire_moves is not None and a.did != a.desire_moves:
        out.append(f"{actor} acted against their own desire")
    return list(dict.fromkeys(out))


def reduce(view: View, agents: Dict[str, Agent], actor: str) -> List[str]:
    """The shortest form: drop an intention that equals the act, and a perceived desire that equals my own."""
    slim = View(view.owner, view.movement, view.desire_moves, view.desire_reason, {}, view.did, view.did_reason, {}, dict(view.perceived_act))
    for o, pd in view.perceived_desire.items():
        if pd.moves is not None and pd.moves != view.desire_moves:
            slim.perceived_desire[o] = pd
    for o, shown in view.intends_to_show.items():
        if shown != view.did:
            slim.intends_to_show[o] = shown
    if slim.did is not None and slim.did == slim.desire_moves and slim.did_reason == slim.desire_reason:
        slim.did_reason = None                         # the reason was already given with the desire
    return render(slim, agents, actor)


def queries(view: View, agents: Dict[str, Agent], actor: str) -> List[str]:
    """What this view does not contain, as the question its owner would have to ask."""
    v = Voice(agents[view.owner])
    out = []
    for o, pd in view.perceived_desire.items():
        if pd.moves is None:
            out.append(f"To {v.ref(o, 'obj')}: do you desire that {v.movement(view.movement, True, actor)}?")
        elif pd.reason is None:
            out.append(f"To {v.ref(o, 'obj')}: what does your body need, that you desire this?")
    for o in agents:
        if o not in (view.owner, actor) and False:
            pass
    if view.owner != actor and view.perceived_act.get(actor) is not None and not agents[view.owner].sees_through:
        out.append(f"To {v.ref(actor, 'obj')}: is what I perceived what you did?")
    return out


def show(title: str, m: Movement, agents: Dict[str, Agent], actor: str, prior=None) -> Dict[str, View]:
    views = encounter(m, agents, actor, prior)
    print("=" * 100 + f"\n{title}\n")
    for n in agents:
        print(f"-- {n}'s side")
        for line in render(views[n], agents, actor):
            print("   " + line)
        print()
    print("-- from outside")
    for g in gaps(views, agents, actor) or ["no gaps: every view agrees with the others and with what happened"]:
        print("   " + g)
    print("\n-- shortest form of each side")
    for n in agents:
        print(f"   {n}: " + " ".join(reduce(views[n], agents, actor)))
    print("\n-- what each side would have to ask")
    for n in agents:
        for q in queries(views[n], agents, actor) or ["nothing"]:
            print(f"   {n}: {q}")
    print()
    return views


if __name__ == "__main__":
    def pair(policy="open", sees_through=False, mother_needs=(Thing.WATER,)):
        return {
            "Ana": Agent("Ana", [Thing.WATER], {Thing.FOOD: "Mother"}, {"Mother": "someone close", "the elder": "authority"}, policy),
            "Mother": Agent("Mother", list(mother_needs), {}, {"Ana": "someone close", "the elder": "authority"}, "open", sees_through),
        }
    water = Movement(Thing.WATER, "Mother", "Ana")
    knows = {"Ana": {"Mother": PerceivedDesire(False, Need("Mother", Thing.WATER))}}

    show("1. Unmixed: water from the world, no one else involved",
         Movement(Thing.WATER, WORLD, "Ana"), {"Ana": Agent("Ana", [Thing.WATER])}, "Ana")
    show("2. Both bodies need the water Mother holds. Ana depends on Mother for food and conceals.",
         water, pair("conceal"), "Ana", knows)
    show("3. The same, but Ana complies.", water, pair("comply"), "Ana", knows)
    show("4. The same, but Ana has no perception of what Mother desires.", water, pair("conceal"), "Ana")
    show("5. Ana perceives a need Mother does not have, and holds back for nothing.",
         water, pair("comply", mother_needs=()), "Ana", knows)
    three = pair("conceal")
    three["the elder"] = Agent("the elder", [], {}, {"Ana": "the collective", "Mother": "the collective"}, "open", sees_through=True)
    show("6. A third party who sees what was done.", water, three, "Ana", knows)
