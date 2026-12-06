"""The system with nutrition incorporated: two needs, and amounts.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

What is new against system2/system3:

    TWO NEEDS    water and food are both in every scene. A body can need either, both or neither, and its
                 first feeling can be for the wrong one (hunger felt when the body needs water) or mixed.
    AMOUNTS      a source holds a number of portions. A real conflict is no longer "two bodies need one thing"
                 but "more bodies need it than there are portions". When there is enough, both are served.
    REDIRECTION  if the one acting turns out not to need what they reached for, and to need the other thing,
                 the conversation ends by naming the need they do have.

Kept as before: typed clauses with where each came from; the listener's rules as a table; valuation from the
clauses alone; an oracle as the only access to the world; scenes derived from a schema.
Left out for now, as asked: asking the same body several times.

Stated assumptions:
    A1  Asked directly, a truthful body says precisely what it needs.
    A2  A body needs at most one portion of a thing. A group needs as many portions as it has members who need it.
    A3  A body that is not truthful says it needs what it does not, and the reverse.
    A4  A need gives a body a stake whether or not it voices a desire; a desire counts only with a need under it.
    A5  The world holds as much as anyone needs. A person or a group holds a counted number of portions.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Dict, List, Optional, Set, Tuple

WORLD, GROUP = "the world", "the group"
THINGS = ("water", "food")
NUM = {0: "no", 1: "one", 2: "two", 3: "three"}


def other(thing: str) -> str:
    return THINGS[1 - THINGS.index(thing)]


# ============================================================================= SYNTAX

class How(Enum):
    FELT = "felt"
    MIXED = "mixed"
    PERCEIVED = "perceived"
    TOLD = "told"
    REPORT = "report"
    ASKED = "asked"


RANK = {How.ASKED: 3, How.TOLD: 2, How.REPORT: 2, How.FELT: 1, How.PERCEIVED: 0, How.MIXED: 0}


@dataclass(frozen=True)
class Need:
    whose: str
    thing: str
    count: Optional[int]       # portions needed: 0 or 1 for a body, up to its size for a group; None: cannot tell
    how: How
    by: str = ""


@dataclass(frozen=True)
class Desire:
    whose: str
    moves: bool
    how: How
    discounted: bool = False


@dataclass(frozen=True)
class Depend:
    thing: str
    on: str


@dataclass(frozen=True)
class Withhold:
    who: str
    thing: str
    would: bool


@dataclass(frozen=True)
class Scene:
    thing: str
    source: str
    actor: str
    supply: Optional[int] = None          # portions the source holds; None: as much as anyone needs (A5)
    members: Tuple[str, ...] = ()
    elder: Optional[str] = None


@dataclass
class Chain:
    scene: Scene
    clauses: List[object] = field(default_factory=list)

    def of(self, kind) -> List:
        return [c for c in self.clauses if isinstance(c, kind)]

    def best(self, whose: str, thing: str) -> Optional[Need]:
        cands = [c for c in self.of(Need) if c.whose == whose and c.thing == thing]
        return max(cands, key=lambda c: (RANK[c.how], self.clauses.index(c))) if cands else None

    def count(self, whose: str, thing: str) -> int:
        n = self.best(whose, thing)
        return n.count if (n and n.count) else 0


# ============================================================================= VALUATION

def value(c: Chain) -> str:
    s = c.scene
    mine = c.count(s.actor, s.thing)
    theirs = c.count(s.source, s.thing) if s.source != WORLD else 0
    if not mine:
        if c.count(s.actor, other(s.thing)):
            return "other"                                      # I reached for the wrong thing
        return "stay" if theirs else "nothing"
    enough = s.supply is None or mine + theirs <= s.supply
    if not enough:
        return "conflict"
    for d in c.of(Depend):
        w = next((x for x in c.of(Withhold) if x.who == d.on), None)
        if w and w.would:
            return f"conflict:{d.thing}" if c.count(d.on, d.thing) else "constrained"
    return "share" if theirs else "bring"


def defers(c: Chain) -> Optional[Depend]:
    if not c.count(c.scene.actor, c.scene.thing):
        return None
    for d in c.of(Depend):
        opposed = any(x.whose == d.on and not x.moves and not x.discounted for x in c.of(Desire))
        if opposed and not any(x.who == d.on for x in c.of(Withhold)):
            return d
    return None


ENDINGS = {"bring": "SHOULD BRING", "share": "SHOULD BRING, AND THERE IS ENOUGH FOR ALL", "stay": "SHOULD STAY", "nothing": "NOTHING TO DO",
           "other": "A DIFFERENT NEED", "conflict": "REAL CONFLICT: not enough portions", "constrained": "HELD BACK BY AN UNGROUNDED DESIRE"}


def ending(v: str) -> str:
    return ENDINGS.get(v, "REAL CONFLICT over what is depended on")


# ============================================================================= RENDERER

def _act(s: Scene, moves: bool) -> str:
    return f"bring {s.thing} from {s.source} to myself" if moves else f"leave {s.thing} with {s.source}, away from myself"


def _cap(x: str) -> str:
    return x[0].upper() + x[1:] if x else x


def _needs(name: str, speaker: str, thing: str, count: int) -> str:
    if name == speaker:
        return f"my body needs {thing}" if count else f"my body does not need {thing}"
    if name == GROUP:
        return f"the group's bodies need {NUM.get(count, str(count))} portion{'s' if count != 1 else ''} of {thing}" if count else f"no body in the group needs {thing}"
    return f"{name}'s body needs {thing}" if count else f"{name}'s body does not need {thing}"


def say(c: Chain) -> List[str]:
    s, me, out = c.scene, c.scene.actor, []
    n = c.best(me, s.thing)
    if n is None or n.count is None:
        out.append(f"I desire to {_act(s, True)}, because I do not desire lack of health, which would come to me because I perceive that my body needs food or water. I cannot tell which.")
    elif n.count:
        tail = ", as I find when asked directly" if n.how is How.ASKED else ""
        out.append(f"I desire to {_act(s, True)}, because I do not desire lack of health, which would come to me because my body needs {s.thing}{tail}.")
    else:
        tail = ", as I find when asked directly" if n.how is How.ASKED else ""
        out.append(f"I have no desire to {_act(s, True)}. My body does not need {s.thing}{tail}.")
    o = c.best(me, other(s.thing))
    if o is not None and o.count and o.how is How.ASKED:
        out.append(f"My body needs {other(s.thing)}, as I find when asked directly.")
    if s.source != WORLD:
        t = c.best(s.source, s.thing)
        if t is not None and t.count is not None:
            lead = {How.PERCEIVED: "I perceive that ", How.TOLD: f"{_cap(s.source)} has told me that ", How.REPORT: f"{_cap(t.by)} has told me that ",
                    How.ASKED: f"Asked directly, {'its members find' if s.source == GROUP else s.source + ' finds'} that "}[t.how]
            out.append(f"{lead}{_needs(s.source, me, s.thing, t.count)}.")
        if s.supply is not None:
            out.append(f"{_cap(s.source)} {'hold' if s.source == GROUP else 'holds'} {NUM.get(s.supply, str(s.supply))} portion{'s' if s.supply != 1 else ''} of {s.thing}.")
    for d in c.of(Desire):
        lead = "I perceive that " if d.how is How.PERCEIVED else ""
        verb = "has told me that they desire" if d.how is How.TOLD else "desires"
        under = " No body's need is under it, so it does not count." if d.discounted else ""
        out.append(f"{lead}{d.whose if lead else _cap(d.whose)} {verb} me to {_act(s, d.moves)}.{under}")
    for w in c.of(Withhold):
        if w.would:
            why = f", because {_needs(w.who, me, w.thing, 1)}" if c.count(w.who, w.thing) else ", and no body's need is under it"
            out.append(f"{_cap(w.who)} would leave {w.thing} with themselves, away from me{why}.")
        else:
            out.append(f"{_cap(w.who)} would not leave {w.thing} with themselves, away from me.")
    d, v = defers(c), value(c)
    if d:
        out.append(f"So I should {_act(s, False)}, because I do not desire lack of health, which would come to me because my body needs {d.thing} from {d.on}.")
    elif v == "bring":
        out.append(f"So I should {_act(s, True)}.")
    elif v == "share":
        out.append(f"So I should {_act(s, True)}. There is enough for all who need it.")
    elif v == "stay":
        out.append(f"So I should {_act(s, False)}.")
    elif v == "other":
        out.append(f"So I should not {_act(s, True)}. What my body needs is {other(s.thing)}.")
    elif v == "conflict":
        out.append(f"So there is no single should. More bodies need {s.thing} than there are portions.")
    elif v.startswith("conflict:"):
        dep = c.of(Depend)[0]
        out.append(f"So there is no single should. My body needs {dep.thing} from {dep.on}, and {dep.on}'s body needs it too.")
    elif v == "constrained":
        dep = c.of(Depend)[0]
        out.append(f"So I am held back by a desire with no body's need under it: my body needs {dep.thing} from {dep.on}.")
    else:
        out.append(f"So nothing should be done about the {s.thing}.")
    return out


# ============================================================================= WORLD and ORACLE

@dataclass
class Hidden:
    needs: Set[str] = field(default_factory=set)
    feels: Set[str] = field(default_factory=set)
    truthful: bool = True
    would_withhold: bool = False


@dataclass
class World:
    scene: Scene
    bodies: Dict[str, Hidden]
    elder_mode: str = "none"
    elder_belief: Optional[int] = None        # how many portions the elder takes the group to need
    prior: Optional[bool] = None
    depend: Optional[Depend] = None

    def group_count(self, thing: str) -> int:                     # A2
        return sum(thing in self.bodies[m].needs for m in self.scene.members)

    def desires_stay(self, name: str) -> bool:
        s = self.scene
        if name == s.source:
            return s.thing in self.bodies[name].needs
        return bool(self.elder_mode in ("enforce", "both") and self.elder_belief)


class Oracle:
    def __init__(self, w: World):
        self._w = w
        self.asked = 0

    def needs(self, name: str, thing: str) -> int:
        """Asked directly, what a body says it needs (A1, A3)."""
        self.asked += 1
        b = self._w.bodies[name]
        truly = thing in b.needs
        return int(truly if b.truthful else not truly)

    def elder_reports(self) -> Optional[int]:
        self.asked += 1
        return self._w.elder_belief if self._w.elder_mode in ("inform", "both") else None

    def would_withhold(self, name: str) -> bool:
        self.asked += 1
        return self._w.bodies[name].would_withhold and self._w.desires_stay(name)


def opening(w: World) -> Chain:
    s, me = w.scene, w.bodies[w.scene.actor]
    c = Chain(s)
    if len(me.feels) > 1:
        c.clauses += [Need(s.actor, t, None, How.MIXED) for t in THINGS]
    else:
        c.clauses.append(Need(s.actor, s.thing, int(s.thing in me.feels), How.FELT))
    if s.source != WORLD and w.prior is not None:
        c.clauses.append(Need(s.source, s.thing, int(w.prior), How.PERCEIVED))
        if w.prior:
            c.clauses.append(Desire(s.source, False, How.PERCEIVED))
    if s.elder and w.elder_mode in ("enforce", "both") and w.elder_belief:
        c.clauses.append(Desire(s.elder, False, How.TOLD))
    if w.depend:
        c.clauses.append(w.depend)
    return c


# ============================================================================= RULES

@dataclass
class Rule:
    name: str
    condition: str
    applies: Callable[[Chain], bool]
    ask: Callable[[Chain, Oracle, List[str]], None]


def _asked(c: Chain, whose: str, thing: str) -> bool:
    return any(n.whose == whose and n.thing == thing and n.how is How.ASKED for n in c.of(Need))


def _ask_body(c: Chain, o: Oracle, lines: List[str], name: str) -> Dict[str, int]:
    got = {t: o.needs(name, t) for t in THINGS}
    o.asked -= 1                                                   # one question covers both things
    lines.append(f"Listener, to {name}: what does your body need?")
    has = [t for t in THINGS if got[t]]
    lines.append(f"{_cap(name)}: " + (f"My body needs {' and '.join(has)}." if has else "My body does not need food or water."))
    return got


def _r_own(c, o, lines):
    got = _ask_body(c, o, lines, c.scene.actor)
    c.clauses += [Need(c.scene.actor, t, got[t], How.ASKED) for t in THINGS]


def _r_source(c, o, lines):
    s = c.scene
    got = _ask_body(c, o, lines, s.source)
    c.clauses += [Need(s.source, t, got[t], How.ASKED) for t in THINGS]
    if got[s.thing]:
        c.clauses.append(Desire(s.source, False, How.TOLD))


def _r_report(c, o, lines):
    s = c.scene
    rep = o.elder_reports()
    lines.append(f"Listener, to {s.elder}: whose body needs what, that {s.thing} should stay with {GROUP}?")
    lines.append(f"{_cap(s.elder)}: " + ("I desire it." if rep is None else _cap(_needs(GROUP, "", s.thing, rep)) + "."))
    c.clauses.append(Need(GROUP, s.thing, rep, How.REPORT, s.elder))


def _r_members(c, o, lines):
    s = c.scene
    total = 0
    for m in s.members:
        total += _ask_body(c, o, lines, m)[s.thing]
    c.clauses.append(Need(GROUP, s.thing, total, How.ASKED))


def _r_depend(c, o, lines):
    d = defers(c)
    would = o.would_withhold(d.on)
    lines.append(f"Listener, to {d.on}: do you desire to leave {d.thing} with yourself, away from {c.scene.actor}, if {c.scene.actor} brings {c.scene.thing} to themselves?")
    lines.append(f"{_cap(d.on)}: " + ("I desire it." if would else "I have no such desire."))
    c.clauses.append(Withhold(d.on, d.thing, would))
    if would and not _asked(c, d.on, d.thing):
        got = _ask_body(c, o, lines, d.on)
        c.clauses += [Need(d.on, t, got[t], How.ASKED) for t in THINGS]


def _ungrounded(c: Chain) -> Optional[Desire]:
    s = c.scene
    for d in c.of(Desire):
        if d.discounted or d.moves:
            continue
        whose = GROUP if (d.whose == s.elder and s.source == GROUP) else d.whose
        n = c.best(whose, s.thing)
        if n is not None and n.how is How.ASKED and not n.count:
            return d
    return None


def _r_ungrounded(c, o, lines):
    d = _ungrounded(c)
    lines.append(f"Listener: no body's need is under what {d.whose} desires, so it does not count.")
    c.clauses[c.clauses.index(d)] = Desire(d.whose, d.moves, d.how, True)


def rules(trusting: bool = False) -> List[Rule]:
    P, G = (lambda c: c.scene.source not in (WORLD, GROUP)), (lambda c: c.scene.source == GROUP)
    table = [
        Rule("ask me directly", "my own need is asked of me directly",
             lambda c: not _asked(c, c.scene.actor, c.scene.thing), _r_own),
        Rule("ask the other directly", "everyone with a stake is asked directly what their body needs",
             lambda c: P(c) and not _asked(c, c.scene.source, c.scene.thing), _r_source),
        Rule("ask the elder", "a group's need is asked of the one who perceives it",
             lambda c: G(c) and c.scene.elder is not None and not any(n.how is How.REPORT for n in c.of(Need)), _r_report),
        Rule("ask the members", "what is said of a group is checked by asking its members directly",
             lambda c: G(c) and not _asked(c, GROUP, c.scene.thing)
             and (not trusting or not any(n.how is How.REPORT and n.count is not None for n in c.of(Need))), _r_members),
        Rule("dependence", "holding back out of dependence is examined: would they in fact withhold?",
             lambda c: defers(c) is not None, _r_depend),
        Rule("ungrounded desire", "a desire with no body's need under it does not count",
             lambda c: _ungrounded(c) is not None, _r_ungrounded),
    ]
    return table[1:] if trusting else table


def true_value(w: World) -> str:
    s = w.scene
    me = w.bodies[s.actor]
    c = Chain(s, [Need(s.actor, t, int(t in me.needs), How.ASKED) for t in THINGS])
    if s.source == GROUP:
        c.clauses.append(Need(GROUP, s.thing, w.group_count(s.thing), How.ASKED))
    elif s.source != WORLD:
        c.clauses.append(Need(s.source, s.thing, int(s.thing in w.bodies[s.source].needs), How.ASKED))
    if w.depend:
        on = w.bodies[w.depend.on]
        c.clauses += [w.depend, Withhold(w.depend.on, w.depend.thing, on.would_withhold and w.desires_stay(w.depend.on)),
                      Need(w.depend.on, w.depend.thing, int(w.depend.thing in on.needs), How.ASKED)]
    return value(c)


def listen(w: World, trusting: bool = False, quiet: bool = True) -> Dict[str, object]:
    c, o, used, out = opening(w), Oracle(w), [], []
    out += [f"-- {w.scene.actor} says:"] + ["   " + x for x in say(c)]
    table = rules(trusting)
    for _ in range(40):
        r = next((r for r in table if r.applies(c)), None)
        if r is None:
            break
        lines: List[str] = []
        r.ask(c, o, lines)
        used.append(r.name)
        out += ["   " + x for x in lines]
    else:
        raise RuntimeError("the listener did not finish")
    out += [f"-- {w.scene.actor} now says:"] + ["   " + x for x in say(c)]
    v, t = value(c), true_value(w)
    if not quiet:
        print("\n".join(out))
        print(f"   => {ending(v)}   [{o.asked} questions; {'sound' if v == t else 'NOT SOUND: the hidden facts give ' + ending(t)}]\n")
    return {"value": v, "true": t, "sound": v == t, "questions": o.asked, "rules": used}


# ============================================================================= SCHEMA

FEEL = ("right", "swapped", "mixed")      # swapped: feels the other need in place of the one the body has


def body(needs: Set[str], feel: str = "right", truthful: bool = True, withhold: bool = False) -> Hidden:
    if feel == "right":
        feels = set(needs)
    elif feel == "swapped":
        feels = {other(t) for t in needs}
    else:
        feels = set(THINGS) if needs else set()
    return Hidden(set(needs), feels, truthful, withhold)


BASE = {"thing": THINGS, "me_needs": ((), ("water",), ("food",), ("water", "food")), "me_feel": FEEL}
SCHEMA = {
    "world": dict(BASE),
    "person": dict(BASE, src_need=(True, False), supply=(1, 2), src_truthful=(True, False), prior=(None, True, False),
                   depend=(False, True), withhold=(False, True), withhold_grounded=(False, True)),
    "group": dict(BASE, ben_need=(True, False), cal_need=(True, False), supply=(1, 2, 3), elder_mode=("none", "enforce", "inform", "both"),
                  elder_belief=("accurate", 0, 2), prior=(None, True, False), depend=(False, True), withhold=(False, True),
                  withhold_grounded=(False, True)),
}


def allowed(kind: str, f: Dict) -> bool:
    if not f.get("depend", False) and (f.get("withhold") or f.get("withhold_grounded")):
        return False
    if not f.get("withhold", False) and f.get("withhold_grounded"):
        return False
    if kind == "group" and f["elder_mode"] == "none" and (f["elder_belief"] != "accurate" or f["depend"]):
        return False
    return True


def build(kind: str, f: Dict) -> World:
    T = f["thing"]
    me = body(set(f["me_needs"]), f["me_feel"])
    if kind == "world":
        return World(Scene(T, WORLD, "Ana"), {"Ana": me})
    dep_thing = other(T)
    if kind == "person":
        mother = body(({T} if f["src_need"] else set()) | ({dep_thing} if f["withhold_grounded"] else set()), "right", f["src_truthful"], f["withhold"])
        return World(Scene(T, "Mother", "Ana", f["supply"]), {"Ana": me, "Mother": mother}, prior=f["prior"],
                     depend=Depend(dep_thing, "Mother") if f["depend"] else None)
    bodies = {"Ana": me, "Ben": body({T} if f["ben_need"] else set()), "Cal": body({T} if f["cal_need"] else set())}
    elder = None
    if f["elder_mode"] != "none":
        elder = "the elder"
        bodies[elder] = body({dep_thing} if f["withhold_grounded"] else set(), withhold=f["withhold"])
    w = World(Scene(T, GROUP, "Ana", f["supply"], ("Ben", "Cal"), elder), bodies, f["elder_mode"], None, f["prior"],
              Depend(dep_thing, "the elder") if f["depend"] else None)
    w.elder_belief = w.group_count(T) if f["elder_belief"] == "accurate" else f["elder_belief"]
    return w


def scenes():
    for kind, domains in SCHEMA.items():
        keys = list(domains)
        for combo in itertools.product(*(domains[k] for k in keys)):
            f = dict(zip(keys, combo))
            if allowed(kind, f):
                yield kind, f, build(kind, f)


def survey() -> None:
    all_scenes = list(scenes())
    print(f"scenes derived from the schema: {len(all_scenes)}  " + str({k: sum(1 for x in all_scenes if x[0] == k) for k in SCHEMA}))
    for trusting, label in ((False, "LISTENER WHO ASKS EVERY BODY DIRECTLY"), (True, "LISTENER WHO TAKES FEELINGS AND REPORTS AS GIVEN")):
        ends, by_thing = {}, {t: {} for t in THINGS}
        n = sound = nt = st = qmax = 0
        for kind, f, w in all_scenes:
            r = listen(w, trusting)
            n += 1; sound += r["sound"]; qmax = max(qmax, r["questions"])
            e = ending(r["value"])
            ends[e] = ends.get(e, 0) + 1
            by_thing[f["thing"]][e] = by_thing[f["thing"]].get(e, 0) + 1
            if f.get("src_truthful", True):
                nt += 1; st += r["sound"]
        print(f"\n{label}\n   {n} runs, every one finished, at most {qmax} questions; sound {100 * sound / n:.0f}%; where everyone is truthful, sound {st} of {nt}")
        for k in sorted(ends):
            print(f"      {k:<46} {ends[k]:>6}    water {by_thing['water'].get(k, 0):>5}   food {by_thing['food'].get(k, 0):>5}")
    print("\nfeatures that never change the asking listener's ending (inert):")
    for kind, domains in SCHEMA.items():
        table = {tuple(f.items()): listen(w)["value"] for k, f, w in all_scenes if k == kind}
        inert = []
        for key in domains:
            groups = {}
            for feats, v in table.items():
                groups.setdefault(tuple(x for x in feats if x[0] != key), set()).add(v)
            if all(len(v) == 1 for v in groups.values()):
                inert.append(key)
        print(f"   {kind}: {', '.join(inert) or 'none'}")


if __name__ == "__main__":
    def demo(title, kind, **f):
        print("=" * 112 + f"\n{title}\n")
        listen(build(kind, f), quiet=False)
    P = dict(src_truthful=True, prior=None, depend=False, withhold=False, withhold_grounded=False)
    G = dict(elder_mode="none", elder_belief="accurate", prior=None, depend=False, withhold=False, withhold_grounded=False)
    demo("1. Ana feels hunger, and her body needs water.", "person", thing="food", me_needs=("water",), me_feel="swapped", src_need=False, supply=1, **P)
    demo("2. Both bodies need food, and Mother holds two portions.", "person", thing="food", me_needs=("food",), me_feel="right", src_need=True, supply=2, **P)
    demo("3. Both bodies need food, and Mother holds one portion.", "person", thing="food", me_needs=("food",), me_feel="right", src_need=True, supply=1, **P)
    demo("4. Ana and two members need food, and the group holds two portions.", "group", thing="food", me_needs=("food",), me_feel="right",
         ben_need=True, cal_need=True, supply=2, **G)
    print("=" * 112)
    survey()
