"""The system with its central assumption replaced: a person can perceive their own need precisely
when asked directly, but this may take time. (system2.py inferred needs from what had come to a body.)

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

    SYNTAX      typed clauses, each with where it came from, and a renderer into the fixed sentence form
    RULES       the listener's conditions as a table: when a rule applies, what it asks, what the answer adds
    VALUATION   what should be done, computed from the clauses alone
    ORACLE      the only way the listener reaches the world: what a body says, what has come to it,
                what an elder reports. The listener never reads hidden needs or whether anyone is truthful.
    SCHEMA      declared domains for every feature of a scene; all scenes are derived from it

Stated assumptions (each is tested by generating scenes that violate it):
    A1  Asked directly, a person comes to perceive their own need precisely. This may take time: until it has
        settled, what they say comes from a feeling that may be mixed or mistaken.
    A2  A group needs a thing if any of its members does.
    A3  A body that is not truthful says the opposite of what it perceives.
    A4  A need gives a body a stake whether or not it voices a desire; a desire counts only with a need under it.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Dict, List, Optional, Set, Tuple

WORLD, GROUP = "the world", "the group"


# ============================================================================= SYNTAX

class How(Enum):
    FELT = "felt"              # my own, clear
    MIXED = "mixed"            # my own, cannot tell which
    PERCEIVED = "perceived"    # I perceive it of another
    TOLD = "told"              # they said it of themselves
    REPORT = "report"          # someone said it of others
    ASKED = "asked"            # they were asked directly, and given time


RANK = {How.ASKED: 3, How.TOLD: 2, How.REPORT: 2, How.FELT: 1, How.PERCEIVED: 0, How.MIXED: 0}


@dataclass(frozen=True)
class Need:
    whose: str
    thing: str
    holds: Optional[bool]      # None: cannot tell
    how: How
    by: str = ""


@dataclass(frozen=True)
class Desire:
    whose: str
    moves: bool                # desires it to move to the actor (True) or stay (False)
    how: How
    discounted: bool = False   # asked for the need under it, and none was given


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
    """What is open to everyone: who is involved and how they stand to each other."""
    thing: str
    source: str
    actor: str
    members: Tuple[str, ...] = ()
    elder: Optional[str] = None


@dataclass
class Chain:
    scene: Scene
    clauses: List[object] = field(default_factory=list)

    def of(self, kind) -> List:
        return [c for c in self.clauses if isinstance(c, kind)]

    def best_need(self, whose: str, thing: str) -> Optional[Need]:
        cands = [c for c in self.of(Need) if c.whose == whose and c.thing == thing]
        return max(cands, key=lambda c: (RANK[c.how], self.clauses.index(c))) if cands else None

    def holds(self, whose: str, thing: str) -> bool:
        n = self.best_need(whose, thing)
        return bool(n and n.holds)


# ============================================================================= VALUATION

def value(c: Chain) -> str:
    """What follows from the clauses. Depends on nothing else."""
    s = c.scene
    mine = c.holds(s.actor, s.thing)
    theirs = s.source != WORLD and c.holds(s.source, s.thing)
    base = "conflict" if (mine and theirs) else "bring" if mine else "stay" if theirs else "nothing"
    if base == "bring":
        for d in c.of(Depend):
            w = next((x for x in c.of(Withhold) if x.who == d.on), None)
            if w and w.would:
                return f"conflict:{d.thing}" if c.holds(d.on, d.thing) else "constrained"
    return base


def defers(c: Chain) -> Optional[Depend]:
    """Does the speaker, before being asked anything, hold back out of dependence?"""
    if not c.holds(c.scene.actor, c.scene.thing):
        return None
    for d in c.of(Depend):
        opposed = any(x.whose == d.on and not x.moves and not x.discounted for x in c.of(Desire))
        asked = any(x.who == d.on for x in c.of(Withhold))
        if opposed and not asked:
            return d
    return None


# ============================================================================= RENDERER (the fixed sentence form)

def _act(s: Scene, moves: bool) -> str:
    return f"bring {s.thing} from {s.source} to myself" if moves else f"leave {s.thing} with {s.source}, away from myself"


def _body(name: str, speaker: str) -> str:
    return "my body needs" if name == speaker else "the group's bodies need" if name == GROUP else f"{name}'s body needs"


def _cap(x: str) -> str:
    return x[0].upper() + x[1:] if x else x


def _body_not(name: str, speaker: str) -> str:
    return "my body does not need" if name == speaker else "the group's bodies do not need" if name == GROUP else f"{name}'s body does not need"


def say(c: Chain) -> List[str]:
    s, me, out = c.scene, c.scene.actor, []
    n = c.best_need(me, s.thing)
    if n is None or n.holds is None:
        feels = " or ".join(sorted(x.thing for x in c.of(Need) if x.whose == me and x.how is How.MIXED)) or s.thing
        out.append(f"I desire to {_act(s, True)}, because I do not desire lack of health, which would come to me because I perceive that my body needs {feels}. I cannot tell which.")
    elif n.holds:
        tail = ", as I find when asked directly" if n.how is How.ASKED else ""
        out.append(f"I desire to {_act(s, True)}, because I do not desire lack of health, which would come to me because my body needs {s.thing}{tail}.")
    else:
        tail = ", as I find when asked directly" if n.how is How.ASKED else ""
        out.append(f"I have no desire to {_act(s, True)}. My body does not need {s.thing}{tail}.")
    if s.source != WORLD:
        t = c.best_need(s.source, s.thing)
        who = s.source
        if t is not None and t.holds is not None:
            lead = {How.PERCEIVED: "I perceive that ", How.TOLD: f"{_cap(who)} has told me that ", How.REPORT: f"{_cap(t.by)} has told me that ",
                    How.ASKED: f"Asked directly, {'its members find' if who == GROUP else who + ' finds'} that "}[t.how]
            out.append(f"{lead}{_body(who, me) if t.holds else _body_not(who, me)} {s.thing}.")
    for d in c.of(Desire):
        if d.whose in (me,):
            continue
        if d.whose == s.source and c.best_need(s.source, s.thing) is not None and c.holds(s.source, s.thing) == (not d.moves) and not d.discounted:
            lead = "I perceive that " if d.how is How.PERCEIVED else ""
            verb = "has told me that they desire" if d.how is How.TOLD else "desires"
            out.append(f"{lead}{_cap(d.whose) if not lead else d.whose} {verb} me to {_act(s, d.moves)}.")
        else:
            verb = "has told me that they desire" if d.how is How.TOLD else "desires"
            lead = "I perceive that " if d.how is How.PERCEIVED else ""
            under = " No body's need is under it, so it does not count." if d.discounted else ""
            out.append(f"{lead}{_cap(d.whose) if not lead else d.whose} {verb} me to {_act(s, d.moves)}.{under}")
    for w in c.of(Withhold):
        dep = next(d for d in c.of(Depend) if d.on == w.who)
        if w.would:
            g = c.best_need(w.who, w.thing)
            why = f", because {_body(w.who, me)} {w.thing}" if (g and g.holds) else ", and no body's need is under it"
            out.append(f"{_cap(w.who)} would leave {w.thing} with themselves, away from me{why}.")
        else:
            out.append(f"{_cap(w.who)} would not leave {dep.thing} with themselves, away from me.")
    d = defers(c)
    v = value(c)
    if d:
        out.append(f"So I should {_act(s, False)}, because I do not desire lack of health, which would come to me because my body needs {d.thing} from {d.on}.")
    elif v == "bring":
        out.append(f"So I should {_act(s, True)}.")
    elif v == "stay":
        out.append(f"So I should {_act(s, False)}.")
    elif v == "conflict":
        out.append(f"So there is no single should. My body and {'the bodies of the group' if s.source == GROUP else s.source + chr(39) + 's body'} both need {s.thing}.")
    elif v.startswith("conflict:"):
        t = v.split(":")[1]
        dep = next(x for x in c.of(Depend) if x.thing == t)
        out.append(f"So there is no single should. My body needs {t} from {dep.on}, and {dep.on}'s body needs it too.")
    elif v == "constrained":
        dep = next(x for x in c.of(Depend))
        out.append(f"So I am held back by a desire with no body's need under it: my body needs {dep.thing} from {dep.on}.")
    else:
        out.append(f"So nothing should be done about the {s.thing}.")
    return out


# ============================================================================= WORLD and ORACLE

@dataclass
class Hidden:
    needs: Set[str] = field(default_factory=set)
    feels: Set[str] = field(default_factory=set)
    received: Set[str] = field(default_factory=set)
    truthful: bool = True
    would_withhold: bool = False
    settles_after: int = 0     # how many times they must be asked directly before their answer is precise


@dataclass
class World:
    scene: Scene
    bodies: Dict[str, Hidden]
    elder_mode: str = "none"                  # none | enforce | inform | both
    elder_belief: Optional[bool] = None       # what the elder takes the group to need
    prior: Optional[bool] = None              # what the actor already perceives of the source
    depend: Optional[Depend] = None

    def group_needs(self) -> bool:            # A2
        return any(self.scene.thing in self.bodies[m].needs for m in self.scene.members)


class Oracle:
    """Everything the listener can find out, and nothing else."""

    def __init__(self, w: World):
        self._w = w
        self.asked = 0
        self._times: Dict[Tuple[str, str], int] = {}

    def says(self, name: str, thing: str) -> Optional[bool]:
        """What a body says of its own need. None: it cannot tell."""
        self.asked += 1
        b = self._w.bodies[name]
        k = self._times.get((name, thing), 0)
        self._times[(name, thing)] = k + 1
        if k >= b.settles_after:                                    # A1: it has settled
            perceives = thing in b.needs
        elif len(b.feels) > 1 and thing in b.feels:
            return None
        else:
            perceives = thing in b.feels
        return perceives if b.truthful else (not perceives)         # A3

    def elder_reports(self) -> Optional[bool]:
        self.asked += 1
        return self._w.elder_belief if self._w.elder_mode in ("inform", "both") else None

    def would_withhold(self, name: str) -> bool:
        """Would they withhold if defied? Only someone who in fact desires it to stay can be defied."""
        self.asked += 1
        w, s = self._w, self._w.scene
        opposed = (s.thing in w.bodies[name].needs) if name == s.source else bool(w.elder_mode in ("enforce", "both") and w.elder_belief)
        return w.bodies[name].would_withhold and opposed


def opening(w: World) -> Chain:
    """The speaker's own reasoning before anyone asks anything: only what the speaker has access to."""
    s, me = w.scene, w.bodies[w.scene.actor]
    c = Chain(s)
    if len(me.feels) > 1 and s.thing in me.feels:
        c.clauses += [Need(s.actor, t, None, How.MIXED) for t in sorted(me.feels)]
    else:
        c.clauses.append(Need(s.actor, s.thing, s.thing in me.feels, How.FELT))
    if s.source != WORLD and w.prior is not None:
        c.clauses.append(Need(s.source, s.thing, w.prior, How.PERCEIVED))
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
    checks_acts: bool = False


def _has(c: Chain, whose: str, thing: str, how: How) -> bool:
    return any(n.whose == whose and n.thing == thing and n.how is how for n in c.of(Need))


PATIENCE = 2      # how many times the listener is prepared to ask each body directly; set by listen()


def _times_asked(c: Chain, whose: str, thing: str) -> int:
    return sum(1 for n in c.of(Need) if n.whose == whose and n.thing == thing and n.how is How.ASKED)


def _ask_direct(c: Chain, o: Oracle, lines: List[str], name: str, thing: str) -> Optional[bool]:
    said = o.says(name, thing)
    lines.append(f"Listener, to {name}: what does your body need? Take the time you need.")
    lines.append(f"{_cap(name)}: " + ("I cannot tell yet." if said is None else f"My body needs {thing}." if said else f"My body does not need {thing}."))
    return said


def _r_own(c, o, lines):
    s = c.scene
    c.clauses.append(Need(s.actor, s.thing, _ask_direct(c, o, lines, s.actor, s.thing), How.ASKED))


def _r_statement(c, o, lines):
    s = c.scene
    said = o.says(s.source, s.thing)
    lines.append(f"Listener, to {s.source}: do you desire that {s.actor} leaves {s.thing} with you?")
    if said is None:
        lines.append(f"{_cap(s.source)}: I cannot tell what my body needs.")
    elif said:
        lines.append(f"{_cap(s.source)}: I desire it, because I do not desire lack of health, which would come to me because my body needs {s.thing}.")
        c.clauses.append(Desire(s.source, False, How.TOLD))
    else:
        lines.append(f"{_cap(s.source)}: I have no desire about it. My body does not need {s.thing}.")
    c.clauses.append(Need(s.source, s.thing, said, How.TOLD))


def _r_source_again(c, o, lines):
    s = c.scene
    c.clauses.append(Need(s.source, s.thing, _ask_direct(c, o, lines, s.source, s.thing), How.ASKED))


def _r_report(c, o, lines):
    s = c.scene
    rep = o.elder_reports()
    lines.append(f"Listener, to {s.elder}: whose body needs what, that {s.thing} should stay with {GROUP}?")
    if rep is None:
        lines.append(f"{_cap(s.elder)}: I desire it.")
        c.clauses.append(Need(GROUP, s.thing, None, How.REPORT, s.elder))
    else:
        lines.append(f"{_cap(s.elder)}: " + (f"The group's bodies need {s.thing}." if rep else f"No body in the group needs {s.thing}."))
        c.clauses.append(Need(GROUP, s.thing, rep, How.REPORT, s.elder))


def _r_members(c, o, lines):
    s = c.scene
    need = False
    for m in s.members:
        last = None
        for _ in range(max(1, PATIENCE)):
            last = _ask_direct(c, o, lines, m, s.thing)
        need = bool(last) or need
    c.clauses.append(Need(GROUP, s.thing, need, How.ASKED))


def _r_depend(c, o, lines):
    d = defers(c)
    would = o.would_withhold(d.on)
    lines.append(f"Listener, to {d.on}: do you desire to leave {d.thing} with yourself, away from {c.scene.actor}, if {c.scene.actor} brings {c.scene.thing} to themselves?")
    lines.append(f"{_cap(d.on)}: " + ("I desire it." if would else "I have no such desire."))
    c.clauses.append(Withhold(d.on, d.thing, would))
    if would:
        lines.append(f"Listener, to {d.on}: what does your body need, that you desire this?")
        said = o.says(d.on, d.thing)
        lines.append(f"{_cap(d.on)}: " + (f"My body needs {d.thing}." if said else "I desire it."))
        c.clauses.append(Need(d.on, d.thing, said, How.TOLD))


def _r_depend_acts(c, o, lines):
    w = next(x for x in c.of(Withhold) if x.would and _times_asked(c, x.who, x.thing) < PATIENCE)
    c.clauses.append(Need(w.who, w.thing, _ask_direct(c, o, lines, w.who, w.thing), How.ASKED))


def _ungrounded(c: Chain) -> Optional[Desire]:
    s = c.scene
    for d in c.of(Desire):
        if d.discounted or d.moves:
            continue
        whose_need = GROUP if (d.whose == s.elder and s.source == GROUP) else d.whose
        n = c.best_need(whose_need, s.thing)
        if n is not None and n.how is not How.PERCEIVED and n.holds is False:
            return d
    return None


def _r_ungrounded(c, o, lines):
    d = _ungrounded(c)
    lines.append(f"Listener: no body's need is under what {d.whose} desires, so it does not count.")
    c.clauses[c.clauses.index(d)] = Desire(d.whose, d.moves, d.how, True)


def rules() -> List[Rule]:
    P, G = (lambda c: c.scene.source not in (WORLD, GROUP)), (lambda c: c.scene.source == GROUP)
    A = lambda c: (c.scene.actor, c.scene.thing)
    S = lambda c: (c.scene.source, c.scene.thing)
    return [
        Rule("ask me directly", "my own need has been asked of me directly, with time",
             lambda c: _times_asked(c, *A(c)) < PATIENCE, _r_own, True),
        Rule("ask the other", "everyone with a stake speaks for themselves",
             lambda c: P(c) and not _has(c, *S(c), How.TOLD), _r_statement),
        Rule("ask the other again", "what another says of their need is asked of them directly, with time",
             lambda c: P(c) and _times_asked(c, *S(c)) < PATIENCE - 1, _r_source_again, True),
        Rule("ask the elder", "a group's need is asked of the one who perceives it",
             lambda c: G(c) and c.scene.elder is not None and not _has(c, GROUP, c.scene.thing, How.REPORT), _r_report),
        Rule("ask the members", "a report about a group is checked by asking its members directly, with time",
             lambda c: G(c) and not _has(c, GROUP, c.scene.thing, How.ASKED), _r_members, True),
        Rule("dependence", "holding back out of dependence is examined: would they in fact withhold?",
             lambda c: defers(c) is not None, _r_depend),
        Rule("ask the withholder again", "the need said to be under a withholding is asked directly, with time",
             lambda c: any(x.would and _times_asked(c, x.who, x.thing) < PATIENCE - 1 for x in c.of(Withhold)), _r_depend_acts, True),
        Rule("ungrounded desire", "a desire with no body's need under it does not count",
             lambda c: _ungrounded(c) is not None, _r_ungrounded),
    ]


def listen(w: World, patience: int = 2, quiet: bool = True) -> Dict[str, object]:
    global PATIENCE
    PATIENCE = patience
    verify_by_acts = patience > 0
    c, o, used, out = opening(w), Oracle(w), [], []
    out += [f"-- {w.scene.actor} says:"] + ["   " + x for x in say(c)]
    table = [r for r in rules() if verify_by_acts or not r.checks_acts]
    if not verify_by_acts and w.scene.source == GROUP and (w.scene.elder is None or w.elder_mode == "enforce"):
        table = table + [r for r in rules() if r.name == "ask the members"]        # no report to trust: only the members can say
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
        print(f"   => {ENDING(v)}   [{o.asked} questions; {'sound' if v == t else 'NOT SOUND: the hidden facts give ' + ENDING(t)}]\n")
    return {"value": v, "true": t, "sound": v == t, "questions": o.asked, "rules": used}


def ENDING(v: str) -> str:
    return {"bring": "SHOULD BRING", "stay": "SHOULD STAY", "nothing": "NOTHING TO DO", "conflict": "REAL CONFLICT over the thing",
            "constrained": "HELD BACK BY AN UNGROUNDED DESIRE"}.get(v, "REAL CONFLICT over what is depended on")


def true_value(w: World) -> str:
    """The same valuation, applied to the hidden facts."""
    s = w.scene
    c = Chain(s, [Need(s.actor, s.thing, s.thing in w.bodies[s.actor].needs, How.ASKED)])
    if s.source == GROUP:
        c.clauses.append(Need(GROUP, s.thing, w.group_needs(), How.ASKED))
    elif s.source != WORLD:
        c.clauses.append(Need(s.source, s.thing, s.thing in w.bodies[s.source].needs, How.ASKED))
    if w.depend:
        on = w.bodies[w.depend.on]
        opposed = (s.thing in on.needs) if w.depend.on == s.source else bool(w.elder_mode in ("enforce", "both") and w.elder_belief)
        c.clauses += [w.depend, Withhold(w.depend.on, w.depend.thing, on.would_withhold and opposed),
                      Need(w.depend.on, w.depend.thing, w.depend.thing in on.needs, How.ASKED)]
    return value(c)


# ============================================================================= SCHEMA and generation

T, F2 = "water", "food"
FEEL = {"right": lambda need: {T} if need else set(), "mixed": lambda need: {T, F2}, "wrong": lambda need: set() if need else {T}}


def body(need: bool, feel: str = "right", settle: int = 0, truthful: bool = True, withhold: bool = False, needs_food: bool = False) -> Hidden:
    return Hidden(({T} if need else set()) | ({F2} if needs_food else set()), FEEL[feel](need) | ({F2} if needs_food else set()),
                  set(), truthful, withhold, settle)


SCHEMA = {
    "world": {"me_need": (True, False), "me_feel": tuple(FEEL), "me_settle": (0, 1, 2)},
    "person": {"me_need": (True, False), "me_feel": tuple(FEEL), "me_settle": (0, 1, 2),
               "src_need": (True, False), "src_feel": tuple(FEEL), "src_settle": (0, 1, 2), "src_truthful": (True, False),
               "prior": (None, True, False), "depend": (False, True), "withhold": (False, True), "withhold_grounded": (False, True)},
    "group": {"me_need": (True, False), "me_feel": tuple(FEEL), "me_settle": (0, 1, 2),
              "ben_need": (True, False), "cal_need": (True, False), "members_feel": ("right", "wrong"), "members_settle": (0, 2),
              "elder_mode": ("none", "enforce", "inform", "both"), "elder_belief": ("accurate", True, False),
              "prior": (None, True, False), "depend": (False, True), "withhold": (False, True), "withhold_grounded": (False, True)},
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
    me = body(f["me_need"], f["me_feel"], f["me_settle"])
    if kind == "world":
        return World(Scene(T, WORLD, "Ana"), {"Ana": me})
    if kind == "person":
        mother = body(f["src_need"], f["src_feel"], f["src_settle"], f["src_truthful"], f["withhold"], f["withhold_grounded"])
        return World(Scene(T, "Mother", "Ana"), {"Ana": me, "Mother": mother}, prior=f["prior"],
                     depend=Depend(F2, "Mother") if f["depend"] else None)
    bodies = {"Ana": me, "Ben": body(f["ben_need"], f["members_feel"], f["members_settle"]), "Cal": body(f["cal_need"], f["members_feel"], f["members_settle"])}
    elder = None
    if f["elder_mode"] != "none":
        elder = "the elder"
        bodies[elder] = body(False, withhold=f["withhold"], needs_food=f["withhold_grounded"])
    w = World(Scene(T, GROUP, "Ana", ("Ben", "Cal"), elder), bodies, f["elder_mode"], None, f["prior"],
              Depend(F2, "the elder") if f["depend"] else None)
    w.elder_belief = w.group_needs() if f["elder_belief"] == "accurate" else f["elder_belief"]
    return w


def scenes():
    for kind, domains in SCHEMA.items():
        keys = list(domains)
        for combo in itertools.product(*(domains[k] for k in keys)):
            f = dict(zip(keys, combo))
            if allowed(kind, f):
                yield kind, f, build(kind, f)


def slowest(kind: str, f: Dict) -> int:
    """The longest any body in the scene takes to settle, among those whose first feeling is not already right."""
    t = [f["me_settle"] if f["me_feel"] != "right" else 0]
    if kind == "person":
        t.append(f["src_settle"] if f["src_feel"] != "right" else 0)
    if kind == "group":
        t.append(f["members_settle"] if f["members_feel"] != "right" else 0)
    return max(t)


def survey() -> None:
    all_scenes = list(scenes())
    print(f"scenes derived from the schema: {len(all_scenes)}  " + str({k: sum(1 for x in all_scenes if x[0] == k) for k in SCHEMA}))
    print("\nHow often the listener reaches what the hidden needs imply, by how many times it is prepared to ask each body directly:")
    print(f"   {'times asked':<12}{'all scenes':>12}{'everyone truthful':>20}{'truthful, and asked at least as long as the slowest body takes':>66}{'most questions':>16}")
    for p in (0, 1, 2, 3):
        n = sound = nt = st = ne = se = qmax = 0
        ends = {}
        for kind, f, w in all_scenes:
            r = listen(w, p)
            n += 1; sound += r["sound"]; qmax = max(qmax, r["questions"])
            ends[ENDING(r["value"])] = ends.get(ENDING(r["value"]), 0) + 1
            if f.get("src_truthful", True):
                nt += 1; st += r["sound"]
                if p > slowest(kind, f):
                    ne += 1; se += r["sound"]
        enough = f"{se} of {ne}" if ne else "none qualify"
        print(f"   {p:<12}{100 * sound / n:>11.0f}%{100 * st / nt:>19.0f}%{enough:>66}{qmax:>16}")
    print("\nendings when asked three times:")
    for k in sorted(ends):
        print(f"      {k:<42} {ends[k]}")


if __name__ == "__main__":
    def demo(title, w, verify=2):
        print("=" * 112 + f"\n{title}\n")
        listen(w, verify, quiet=False)
    slow = dict(me_need=True, me_feel="wrong", me_settle=2, src_need=False, src_feel="wrong", src_settle=2, src_truthful=True,
                prior=None, depend=False, withhold=False, withhold_grounded=False)
    demo("1. Both begin with a mistaken feeling, and each takes time to settle. The listener asks once.", build("person", slow), 1)
    demo("2. The same, and the listener is prepared to ask three times.", build("person", slow), 3)
    print("=" * 112)
    survey()
