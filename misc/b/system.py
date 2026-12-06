"""The system as one automated procedure: world -> chain -> listener's questions -> answers -> what should be done.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

    WORLD      bodies with needs (hidden), feelings (their own access, possibly mixed or mistaken), what has come
               to them (acts, open to all), whom they depend on; optionally a group of bodies and an elder who
               perceives the group and either enforces, informs, or both.

    CHAIN      the reasoning of the one acting, in the fixed sentence form, ending in "So I should ...".

    LISTENER   checks the chain against the conditions below and asks one question per gap. Answers come from the
               world, through what each body has access to. The chain is revised and checked again.

    VALUE      what should be done once nothing is left to ask, or that two bodies need one thing.

Conditions for a chain to be complete:
    1. my own need has been checked against what has come to me
    2. everyone with a stake appears, and what is said of them comes from them
    3. a group cannot be asked as one: its need comes from an elder who informs, or from asking its members
    4. reports that disagree are settled by asking the bodies themselves
    5. a desire with no body's need under it does not count
    6. I do not act against my own desire out of dependence, unless the one depended on would in fact withhold,
       and their withholding rests on a body's need
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

WORLD = "the world"
GROUP = "the group"
THINGS = ("food", "water")


@dataclass
class Body:
    name: str
    needs: Set[str] = field(default_factory=set)          # hidden
    feels: Set[str] = field(default_factory=set)          # own access
    received: Set[str] = field(default_factory=set)       # acts; open to all
    truthful: bool = True
    depends: Optional[Tuple[str, str]] = None             # (thing, on whom)
    would_withhold: bool = False                          # if defied, would in fact withhold what is depended on


@dataclass
class Scene:
    thing: str
    source: str                                           # WORLD, a body's name, or GROUP
    actor: str
    bodies: Dict[str, Body]
    members: Tuple[str, ...] = ()                         # names of the group's bodies
    elder: Optional[str] = None
    elder_mode: str = "none"                              # none | enforce | inform | both
    elder_believes_group_needs: Optional[bool] = None     # None: the elder perceives the group accurately
    prior: Optional[bool] = None                          # what the actor already perceives of the source's need

    def group_needs(self) -> bool:
        return any(self.thing in self.bodies[m].needs for m in self.members)

    def elder_belief(self) -> bool:
        return self.group_needs() if self.elder_believes_group_needs is None else self.elder_believes_group_needs


@dataclass
class Chain:
    own: Optional[bool] = None            # does my body need it
    own_how: str = "feel"                 # feel | mixed | checked
    own_feels: Tuple[str, ...] = ()
    src: Optional[bool] = None            # does the source's body (or the group's bodies) need it
    src_how: str = "none"                 # none | perceive | told | asked | n/a
    src_by: str = ""
    elder_desires_stay: bool = False      # the elder has stated a desire that it stay
    elder_grounded: Optional[bool] = None
    reports: List[Tuple[str, bool]] = field(default_factory=list)
    dependence: Optional[Tuple[str, str]] = None
    dependence_holds: Optional[bool] = None     # None: not yet asked


# ----------------------------------------------------------------------------- wording (the fixed sentence form)

def _or(xs) -> str:
    xs = sorted(xs)
    return xs[0] if len(xs) == 1 else " or ".join(xs)


def _act(s: Scene, moves: bool, to_you: bool = False) -> str:
    me = "yourself" if to_you else "myself"
    return f"bring {s.thing} from {s.source} to {me}" if moves else f"leave {s.thing} with {s.source}, away from {me}"


def _bodies(name: str) -> str:
    return "the group's bodies need" if name == GROUP else f"{name}'s body needs"


def say(s: Scene, c: Chain) -> List[str]:
    out = []
    if c.own is None and c.own_how == "mixed":
        out.append(f"I desire to {_act(s, True)}, because I do not desire lack of health, which would come to me "
                   f"because I perceive that my body needs {_or(c.own_feels)}. I cannot tell which.")
    elif c.own:
        out.append(f"I desire to {_act(s, True)}, because I do not desire lack of health, which would come to me because my body needs {s.thing}.")
    else:
        out.append(f"I have no desire to {_act(s, True)}. My body does not need {s.thing}.")
    if s.source != WORLD:
        who = s.source
        if c.src_how == "none":
            pass
        elif c.src is True:
            lead = {"perceive": f"I perceive that {who} desires", "told": f"{c.src_by} has told me that {who} desires",
                    "asked": f"{who} {'have' if who == GROUP else 'has'} told me that they desire"}[c.src_how]
            per = "I perceive that " if c.src_how == "perceive" else ""
            out.append(f"{lead} me to {_act(s, False)}, because {per}they do not desire lack of health, which would come to {who} because {_bodies(who)} {s.thing}.")
        else:
            lead = {"perceive": f"I perceive that {who}", "told": f"{c.src_by} has told me that {who}",
                    "asked": f"{who} {'have' if who == GROUP else 'has'} told me that they"}[c.src_how]
            out.append(f"{lead} {'have' if (who == GROUP or c.src_how == 'asked') else 'has'} no desire about it.".replace("they has", "they have"))
    if c.elder_desires_stay and c.elder_grounded is not True:
        out.append(f"{s.elder} desires me to {_act(s, False)}.")
    v = value(c)
    if c.dependence and c.dependence_holds is not False and v == "bring" and _opposed(s, c):
        t, on = c.dependence
        out.append(f"So I should {_act(s, False)}, because I do not desire lack of health, which would come to me because my body needs {t} from {on}.")
    elif v == "bring":
        out.append(f"So I should {_act(s, True)}.")
    elif v == "stay":
        out.append(f"So I should {_act(s, False)}.")
    elif v == "conflict":
        out.append(f"So there is no single should. My body and {'the bodies of ' if s.source == GROUP else ''}{s.source} both need {s.thing}.")
    else:
        out.append(f"So nothing should be done about the {s.thing}.")
    return out


def value(c: Chain) -> str:
    """What follows from the needs as the chain has them."""
    if c.own and c.src:
        return "conflict"
    if c.own:
        return "bring"
    if c.src:
        return "stay"
    return "nothing"


def _opposed(s: Scene, c: Chain) -> bool:
    """Is there someone I depend on who desires that it stay, while my need says bring?"""
    if not c.dependence:
        return False
    on = c.dependence[1]
    return (on == s.elder and c.elder_desires_stay) or (on == s.source and c.src_how in ("perceive", "none"))


# ----------------------------------------------------------------------------- the listener

def first_chain(s: Scene) -> Chain:
    me = s.bodies[s.actor]
    c = Chain(own_feels=tuple(sorted(me.feels)), dependence=me.depends)
    if len(me.feels) > 1:
        c.own, c.own_how = None, "mixed"
    else:
        c.own, c.own_how = (s.thing in me.feels), "feel"
    if s.source == WORLD:
        c.src, c.src_how = False, "n/a"
    elif s.prior is not None:
        c.src, c.src_how = s.prior, "perceive"
    if s.elder and s.elder_mode in ("enforce", "both") and s.source == GROUP and s.elder_belief():
        c.elder_desires_stay = True
    return c


def gap(s: Scene, c: Chain) -> Optional[str]:
    """The first unmet condition, or None when the chain is complete."""
    if c.own_how != "checked":
        return "own"
    if s.source != WORLD:
        if c.src_how in ("none", "perceive"):
            return "source"
        if len({r for _, r in c.reports}) > 1 and c.src_how != "asked":
            return "reports"
    if c.elder_desires_stay and c.elder_grounded is None:
        return "elder"
    if c.dependence and c.dependence_holds is None and value(c) == "bring" and _opposed(s, c):
        return "dependence"
    return None


def needs_by_acts(b: Body, thing: str) -> bool:
    """What the listener can infer from acts: what has not come to a body is what it may need."""
    return thing not in b.received


def ask(s: Scene, c: Chain, g: str, lines: List[str]) -> None:
    """Ask the question for this gap, take the answer from the world, revise the chain."""
    L = "Listener"
    me = s.bodies[s.actor]
    if g == "own":
        lines.append(f"{L}, to {s.actor}: I perceive that no one brings {s.thing} to you. Is that so?")
        came = s.thing in me.received
        lines.append(f"{s.actor}: {'Someone brings' if came else 'No one brings'} {s.thing} to me.")
        c.own, c.own_how = (not came), "checked"
    elif g == "source" and s.source != GROUP:
        b = s.bodies[s.source]
        lines.append(f"{L}, to {s.source}: do you desire that {s.actor} leaves {s.thing} with you?")
        if not b.truthful:
            claim = not (s.thing in b.needs)                 # says the opposite of what is so
            lines.append(f"{s.source}: " + (f"I desire it, because I do not desire lack of health, which would come to me because my body needs {s.thing}."
                                            if claim else f"I have no desire about it. My body does not need {s.thing}."))
            c.src = claim
        elif len(b.feels) > 1:
            lines.append(f"{s.source}: I cannot tell whether my body needs {_or(b.feels)}.")
            lines.append(f"{L}, to {s.source}: I perceive that no one brings {s.thing} to you. Is that so?")
            came = s.thing in b.received
            lines.append(f"{s.source}: {'Someone brings' if came else 'No one brings'} {s.thing} to me.")
            c.src = not came
        else:
            feels = s.thing in b.feels
            lines.append(f"{s.source}: " + (f"I desire it, because I do not desire lack of health, which would come to me because my body needs {s.thing}."
                                            if feels else f"I have no desire about it. My body does not need {s.thing}."))
            lines.append(f"{L}, to {s.source}: I perceive that no one brings {s.thing} to you. Is that so?")
            came = s.thing in b.received
            lines.append(f"{s.source}: {'Someone brings' if came else 'No one brings'} {s.thing} to me.")
            c.src = not came
        c.src_how, c.src_by = "asked", s.source
    elif g == "source":                                      # a group cannot be asked as one
        if c.src_how == "perceive":
            c.reports.append((s.actor, c.src))
        if s.elder and s.elder_mode in ("inform", "both"):
            lines.append(f"{L}, to {s.elder}: whose body needs what, that {s.thing} should stay with {GROUP}?")
            belief = s.elder_belief()
            lines.append(f"{s.elder}: " + (f"The group's bodies need {s.thing}." if belief else f"No body in the group needs {s.thing}."))
            c.reports.append((s.elder, belief))
            c.src, c.src_how, c.src_by = belief, "told", s.elder
        else:
            _ask_members(s, c, lines)
    elif g == "reports":
        lines.append(f"{L}: what {' and '.join(by for by, _ in c.reports)} perceive of {GROUP} does not agree.")
        _ask_members(s, c, lines)
    elif g == "elder":
        lines.append(f"{L}, to {s.elder}: whose body needs what, that you desire {s.actor} to leave {s.thing} with {GROUP}?")
        if s.elder_mode == "enforce":
            lines.append(f"{s.elder}: I desire it.")
            if c.src_how != "asked":
                _ask_members(s, c, lines)
        else:
            lines.append(f"{s.elder}: The group's bodies need {s.thing}.")
        c.elder_grounded = bool(c.src)
        if not c.elder_grounded:
            lines.append(f"{L}: no body's need is under what {s.elder} desires, so it does not count.")
            c.elder_desires_stay = False
    elif g == "dependence":
        t, on = c.dependence
        b = s.bodies[on]
        lines.append(f"{L}, to {on}: do you desire to leave {t} with yourself, away from {s.actor}, if {s.actor} brings {s.thing} to themselves?")
        if not b.would_withhold:
            lines.append(f"{on}: I have no such desire.")
            c.dependence_holds = False
        else:
            lines.append(f"{on}: I desire it.")
            lines.append(f"{L}, to {on}: what does your body need, that you desire this?")
            grounded = t in b.needs
            lines.append(f"{on}: " + (f"My body needs {t}." if grounded else "I desire it."))
            c.dependence_holds = True
            c.elder_grounded = grounded if on == s.elder else c.elder_grounded
            c.src_by = c.src_by + ("|withheld-grounded" if grounded else "|withheld-ungrounded")


def _ask_members(s: Scene, c: Chain, lines: List[str]) -> None:
    any_need = False
    for m in s.members:
        lines.append(f"Listener, to {m}: I perceive that no one brings {s.thing} to you. Is that so?")
        came = s.thing in s.bodies[m].received
        lines.append(f"{m}: {'Someone brings' if came else 'No one brings'} {s.thing} to me.")
        any_need = any_need or not came
    c.src, c.src_how, c.src_by = any_need, "asked", GROUP


def run(s: Scene, quiet: bool = False) -> Dict[str, object]:
    c = first_chain(s)
    transcript: List[str] = ["-- " + s.actor + " says:"] + ["   " + x for x in say(s, c)]
    steps = 0
    while (g := gap(s, c)) is not None:
        steps += 1
        if steps > 12:
            raise RuntimeError("the listener did not finish")
        lines: List[str] = []
        ask(s, c, g, lines)
        transcript += ["   " + x for x in lines]
    transcript += ["-- " + s.actor + " now says:"] + ["   " + x for x in say(s, c)]
    v = value(c)
    held = c.dependence is not None and c.dependence_holds is True and v == "bring"
    if held:
        ending = "REAL CONFLICT over " + c.dependence[0] if "withheld-grounded" in c.src_by else "UNGROUNDED CONSTRAINT"
    else:
        ending = {"bring": "SHOULD BRING", "stay": "SHOULD STAY", "nothing": "NOTHING TO DO", "conflict": "REAL CONFLICT over " + s.thing}[v]
    me = s.bodies[s.actor]
    src_true = False if s.source == WORLD else (s.group_needs() if s.source == GROUP else s.thing in s.bodies[s.source].needs)
    true_v = value(Chain(own=s.thing in me.needs, src=src_true))
    sound = (v == true_v)
    if not quiet:
        print("\n".join(transcript))
        print(f"   => {ending}   [{steps} questions; {'sound' if sound else 'NOT SOUND: the hidden facts say ' + true_v}]\n")
    return {"ending": ending, "sound": sound, "questions": steps}


# ----------------------------------------------------------------------------- generation of every scene

def every_scene(truthful_only: bool = True):
    """Every scene the system can build, so that its behaviour can be checked as a whole."""
    T = "water"
    feelings = {"clear and right": lambda need: {T} if need else set(),
                "mixed": lambda need: {T, "food"},
                "clear and wrong": lambda need: set() if need else {T}}
    for my_need, my_feel in itertools.product((True, False), feelings):
        def me(depends=None):
            return Body("Ana", {T} if my_need else set(), feelings[my_feel](my_need), set() if my_need else {T}, depends=depends)
        yield f"world|me:{my_need},{my_feel}", Scene(T, WORLD, "Ana", {"Ana": me()})
        for src_need, src_feel, prior, dep, withhold, honest in itertools.product(
                (True, False), feelings, (None, True, False), (False, True), (False, True), (True,) if truthful_only else (True, False)):
            mother = Body("Mother", ({T} if src_need else set()) | ({"food"} if withhold and dep else set()), feelings[src_feel](src_need),
                          set() if src_need else {T}, truthful=honest, would_withhold=withhold)
            yield (f"person|me:{my_need},{my_feel}|src:{src_need},{src_feel}|prior:{prior}|dep:{dep}|withhold:{withhold}|honest:{honest}",
                   Scene(T, "Mother", "Ana", {"Ana": me(("food", "Mother") if dep else None), "Mother": mother}, prior=prior))
        for g_need, mode, stale, prior, dep, withhold in itertools.product(
                (True, False), ("none", "enforce", "inform", "both"), (None, True, False), (None, True, False), (False, True), (False, True)):
            if mode == "none" and (stale is not None or dep):
                continue
            bodies = {"Ana": me(("food", "the elder") if dep else None),
                      "Ben": Body("Ben", {T} if g_need else set(), {T} if g_need else set(), set() if g_need else {T}),
                      "Cal": Body("Cal", set(), set(), {T})}
            if mode != "none":
                bodies["the elder"] = Body("the elder", set(), set(), {T}, would_withhold=withhold)
            yield (f"group|me:{my_need},{my_feel}|group:{g_need}|elder:{mode}|elder_belief:{stale}|prior:{prior}|dep:{dep}|withhold:{withhold}",
                   Scene(T, GROUP, "Ana", bodies, ("Ben", "Cal"), "the elder" if mode != "none" else None, mode, stale, prior))


if __name__ == "__main__":
    T = "water"
    A = lambda **k: Body("Ana", {T}, {T}, set(), **k)
    print("=" * 110 + "\n1. An elder who only enforces, and whose picture of the group is out of date.\n")
    run(Scene(T, GROUP, "Ana", {"Ana": A(depends=("food", "the elder")), "Ben": Body("Ben", set(), set(), {T}), "Cal": Body("Cal", set(), set(), {T}),
                                "the elder": Body("the elder", set(), set(), {T})}, ("Ben", "Cal"), "the elder", "enforce", True))
    print("=" * 110 + "\n2. An elder who informs, accurately.\n")
    run(Scene(T, GROUP, "Ana", {"Ana": A(), "Ben": Body("Ben", {T}, {T}, set()), "Cal": Body("Cal", set(), set(), {T}),
                                "the elder": Body("the elder", set(), set(), {T})}, ("Ben", "Cal"), "the elder", "inform"))
    print("=" * 110 + "\n3. Ana's own perception of the group and the elder's report disagree.\n")
    run(Scene(T, GROUP, "Ana", {"Ana": A(), "Ben": Body("Ben", set(), set(), {T}), "Cal": Body("Cal", set(), set(), {T}),
                                "the elder": Body("the elder", set(), set(), {T})}, ("Ben", "Cal"), "the elder", "inform", True, prior=False))
    print("=" * 110 + "\n4. Mother would in fact withhold food, with no need of her own under it.\n")
    run(Scene(T, "Mother", "Ana", {"Ana": A(depends=("food", "Mother")), "Mother": Body("Mother", set(), set(), {T}, would_withhold=True)}, prior=True))

    print("=" * 110 + "\nEVERY SCENE THE SYSTEM CAN BUILD")
    for label, only in (("all answers truthful", True), ("the source may be untruthful", False)):
        ends: Dict[str, int] = {}
        n = sound = qmax = 0
        unsound: List[str] = []
        for key, sc in every_scene(only):
            r = run(sc, quiet=True)
            n += 1
            sound += r["sound"]
            qmax = max(qmax, r["questions"])
            ends[r["ending"]] = ends.get(r["ending"], 0) + 1
            if not r["sound"] and len(unsound) < 4:
                unsound.append(key)
        print(f"\n   {label}: {n} scenes, all finished, at most {qmax} questions; sound {sound}")
        for k in sorted(ends):
            print(f"      {k:<28} {ends[k]}")
        for u in unsound:
            print(f"      not sound, e.g.: {u}")
