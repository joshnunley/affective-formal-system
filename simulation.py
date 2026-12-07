"""First draft of a simulation for the internal conditional form in conditionals.py.

Status: a candidate under development. Nothing here is tested against data. Outcomes in this draft follow
from how each person's network was written; they show the machinery, and are not findings about people.

THE WORLD
    Two people. Each has a body whose needs come and go, a network of implications, and a stock of things.
    The world also holds things. Time runs in steps. In each step:
      1. Needs arise in each body.
      2. Each person's senses deliver the other's acts from the step before.
      3. Each person's network runs from that state (conditionals.run) and gives acts.
      4. The acts change the world.

WHAT AN ACT DOES
    taking a thing that is used up      one unit leaves the holder's stock, whether or not the taker's body
                                        needs it, and the taker's need is met. If the holder has none,
                                        nothing happens. Taking one's own uses one's own unit.
    giving a thing that is used up      to the other: an offer, and nothing moves. The other may then take it.
                                        To oneself: the same as taking one's own.
    giving or taking a thing had by both (touch)      both people's needs for it are met. With oneself, one's
                                        own need is met. With the world, nothing happens.
    a thing done for oneself or by another (a wash, care)   giving it meets the receiver's need; taking it meets
                                        the taker's need, from any holder. Giving it to the world does nothing.
    copulating                          with the other, both people's need for sex is met; with oneself, one's
                                        own. With the world, nothing happens.
    approaching, avoiding, turning, speaking, showing   nothing in the world changes. The other perceives it.
    Every act is perceived by the other, including a reach that finds nothing and an offer of what is not held.
    The world does not enforce a warrant: an act without one has the same effect as an act with one.

COUNTS
    A need is counted as unmet for a step when it is still there after that step's acts, so a need that
    arises and is met within one step counts as zero. Acts are counted by warrant whether or not they
    succeed. Each figure printed is from one run with one seed.

HOW ACTS ARE PERCEIVED
    giving, taking          through seeing and through feeling
    copulating              through feeling
    speaking                through hearing, as the act; and through narrative, as what is told
    showing                 through seeing, as the act; and through feeling, as what is shown
                            An implication can end in telling or showing a particular clause, which may not be
                            so for the person. Speaking of a thing or showing it, with no such clause, carries
                            what is so for the person about the thing: that their body needs it, when it does,
                            and each desire of theirs that concerns it.
    everything else         through seeing, displaying included
    An act not done ("I do not give water to you") is perceived by the other through the same senses.
    What a person has is taken from their stock at each step. Nobody perceives what another has except by
    its being displayed, told or shown.

THINGS OUTSIDE THE SIX (first draft of the extension to what is not a basic need)
    A thing such as new clothes belongs to no need. A desire to take it is therefore a substitution in the
    sense of conditionals.py: the clause names a need, and the thing does not belong to that need. Which
    need it stands in for is the need named in the clause acted on, so the same thing can stand in for
    different needs in different people:
        If my body needs touch, then I desire to fulfil my need for physical touch by taking new clothes from the world.
        If my body needs care,  then I desire to fulfil my health by taking new clothes from the world.
    Taking a substitute quiets the need it stands in for, for a few steps. The need is not met and returns.
    Only a thing outside the six quiets a need in this draft. Giving such a thing does nothing.

Choices in this draft that are not Josh's: everything under THE WORLD, WHAT AN ACT DOES and HOW ACTS ARE
PERCEIVED; that a person's state is rebuilt each step from the body and what was just sensed, with nothing
carried over; that a substitute quiets a need for QUIET steps; that a met need returns with a fixed chance
at each step; that acts within a step are applied in random order; the networks written below.
"""
from __future__ import annotations

import random
from collections import Counter, defaultdict
from typing import Dict, List

from conditionals import (Body, Clause, Did, Has, Person, Rule, PROPERTY, SENSES, THING_OF, SHOWN_THROUGH, TOLD_THROUGH,
                          _own, act_text, deed_text, run, sensed_text, to_other)

NEED_OF = {t: n for n, t in THING_OF.items()}
QUIET = 3                     # steps for which a substitute quiets the need it stands in for
SENSES_OF_ACT = {"giving": ("seeing", "feeling"), "taking": ("seeing", "feeling"), "copulating": ("feeling",),
                 "speaking": ("hearing",)}
FEEL = "feeling"              # in these networks a person perceives their own desire through feeling


# ------------------------------------------------------------------------------- pieces of networks

def D(need, action, source, thing=None, polarity="desire") -> Clause:
    return Clause(polarity, need, source, action, thing)


def body(t):            return ("body", None, Body("I", t))
def have(t, yes=True):  return ("have", None, Has("I", t, yes))
def mine(c):            return ("desire", FEEL, c)
def sensed(sense, x):   return ("perceive", sense, x)
def gives(sense, x):    return ("perceive", sense, x)        # what the network gives: a perception of the other


def then_act(c: Clause) -> Rule:
    return Rule((mine(c),), ("act", c))


def uses_own(t):
    """Takes one's own, when one has it."""
    c = D(NEED_OF[t], "taking", "me", t)
    return (Rule((body(t), have(t)), ("desire", c)), then_act(c))


def displays(t):
    """Has the thing, and displays it to the other."""
    c = D("health", "displaying", "you", t)
    return (Rule((have(t),), ("desire", c)), then_act(c))


def asks_when_displayed(t):
    """Speaks of the thing only once the other is seen to display it, and takes it once it is seen to be given."""
    say = D(NEED_OF[t], "speaking", "you", t)
    take = D(NEED_OF[t], "taking", "you", t)
    return (Rule((body(t), sensed("seeing", Did("displaying", "me", t))), ("desire", say)), then_act(say),
            Rule((body(t), sensed("seeing", Did("giving", "me", t))), ("desire", take)), then_act(take))


def forages(t):
    """Takes from the world."""
    c = D(NEED_OF[t], "taking", "the world", t)
    return (Rule((body(t),), ("desire", c)), then_act(c))


def asks(t):
    """Speaks of the thing, and takes it once it is seen to be given."""
    say = D(NEED_OF[t], "speaking", "you", t)
    take = D(NEED_OF[t], "taking", "you", t)
    return (Rule((body(t),), ("desire", say)), then_act(say),
            Rule((body(t), sensed("seeing", Did("giving", "me", t))), ("desire", take)), then_act(take))


def gives_when_asked(t):
    """Hears the other speak of the thing, is told by it that their body needs it, and gives."""
    give = D("health", "giving", "you", t)
    return (Rule((sensed("hearing", Did("speaking", "me", t)), sensed("narrative", Body("you", t))), ("desire", give)),
            then_act(give))


def declines_when_asked(t):
    """Hears the other speak of the thing, does not desire to give, and does not give."""
    no = D("health", "giving", "you", t, "do not desire")
    return (Rule((sensed("hearing", Did("speaking", "me", t)),), ("desire", no)),
            Rule((mine(no),), ("refrain", D("health", "giving", "you", t))))


def gives_when_shown(t):
    """Sees the other show the thing, is shown by it that their body needs it, and gives."""
    give = D("health", "giving", "you", t)
    return (Rule((sensed("seeing", Did("showing", "me", t)), sensed(SHOWN_THROUGH, Body("you", t))), ("desire", give)),
            then_act(give))


def says_no_shows_yes(t):
    """The body needs the thing. Tells the other it does not, shows that it does, and takes it once it is seen to be given."""
    take = D(NEED_OF[t], "taking", "you", t)
    return (Rule((body(t),), ("tell", Body("I", t, False))), Rule((body(t),), ("show", Body("I", t))),
            Rule((body(t), sensed("seeing", Did("giving", "me", t))), ("desire", take)), then_act(take))


def takes(t):
    """Takes from the other with nothing perceived."""
    c = D(NEED_OF[t], "taking", "you", t)
    return (Rule((body(t),), ("desire", c)), then_act(c))


def assumes_offer(t):
    """Desires the other's thing, perceives an offer from that desire alone, and takes."""
    c = D(NEED_OF[t], "taking", "you", t)
    offer = D("health", "giving", "me", t)
    return (Rule((body(t),), ("desire", c)), Rule((mine(c),), gives("feeling", offer)),
            Rule((mine(c), sensed("feeling", offer)), ("act", c)))


def substitutes(t, other, source="the world"):
    """The body needs one thing and the desire that comes is for another."""
    c = D(NEED_OF[t], "taking", source, other)
    return (Rule((body(t),), ("desire", c)), then_act(c))


def sees_own_need_in_other(t):
    """The body needs a thing, the need is perceived in the other, and the thing is given to them."""
    give = D("health", "giving", "you", t)
    return (Rule((body(t),), gives("feeling", Body("you", t))), Rule((sensed("feeling", Body("you", t)),), ("desire", give)), then_act(give))


# ------------------------------------------------------------------------------- the world

class World:
    def __init__(self, people: Dict[str, tuple], arise: Dict[str, tuple], stock: Dict[str, dict],
                 rate: float = 0.4, seed: int = 0, inner: Dict[str, tuple] = None):
        self.names = list(people)
        self.people = {n: Person(n, frozenset(), (), tuple(r for group in rules for r in group),
                                 (inner or {}).get(n, SENSES)) for n, rules in people.items()}
        self.arise = arise                                   # which needs come and go in each body
        self.stock = {h: dict(stock.get(h, {})) for h in list(people) + ["the world"]}
        self.body = {n: set() for n in self.names}
        self.quiet = {n: {} for n in self.names}
        self.last = {n: [] for n in self.names}              # each person's acts in the step before
        self.sent = {n: [] for n in self.names}              # what each person's telling and showing sent, the step before
        self.rate, self.seed, self.t = rate, seed, 0
        self.arrivals, self.rng = random.Random(seed), random.Random(seed + 1)     # needs arising; order of acts
        self.unmet = {n: Counter() for n in self.names}
        self.warrants = {n: Counter() for n in self.names}
        self.events = {n: Counter() for n in self.names}
        self.log: List[str] = []
        self.history: List[dict] = []                        # one record per step, for the viewer

    def other(self, n): return self.names[1 - self.names.index(n)]

    def holder(self, n, source): return {"me": n, "you": self.other(n), "the world": "the world"}[source]

    def has(self, holder, thing) -> bool:
        """The world has as much as anyone takes of a thing it has no count for. A person has what is counted."""
        if holder == "the world" and thing not in self.stock[holder]:
            return True
        return self.stock[holder].get(thing, 0) > 0

    def use(self, holder, thing) -> None:
        if thing in self.stock[holder]:
            self.stock[holder][thing] -= 1

    def step(self) -> None:
        self.t += 1
        for n in self.names:
            for t in self.arise.get(n, ()):
                draw = self.arrivals.random()                # drawn every step, so arrivals do not depend on acts
                if t not in self.body[n] and draw < self.rate:
                    self.body[n].add(t)
        acts, record, sent_now = {}, {"t": self.t, "people": {}}, {}
        for n in self.names:
            felt = frozenset(t for t in self.body[n] if self.quiet[n].get(t, 0) < self.t)
            senses = []
            for c in self.last[self.other(n)]:
                swapped = {"me": "you", "you": "me"}.get(c.source, c.source)
                for sn in SENSES_OF_ACT.get(c.action, ("seeing",)):
                    senses.append((sn, Did(c.action, swapped, c.thing)))
            senses += self.sent[self.other(n)]
            holds = frozenset(t for t, v in self.stock[n].items() if v > 0)
            r = run(self.people[n]._replace(body=felt, senses=tuple(senses), has=holds))
            acts[n] = list(r.acts)
            # What reaches the other from this person's telling and showing, written from the other's side.
            # Speaking of a thing, or showing it, with nothing said of what is told or shown, carries what is
            # so for the person about the thing. An implication that ends in telling or showing carries its clause.
            out, spoke = [], []

            def so_about(thing):
                found = [Body("I", thing)] if thing in felt else []
                return found + [k[1] for k in r.state if k[0] == "desire" and k[1].thing == thing]

            for c in r.acts:
                if c.source == "you" and c.action in ("speaking", "showing"):
                    sense = TOLD_THROUGH if c.action == "speaking" else SHOWN_THROUGH
                    out += [(sense, to_other(x)) for x in so_about(c.thing)]
            for word, items, act, hear, sense in (("tell", r.tells, "speaking", "hearing", TOLD_THROUGH),
                                                  ("show", r.shows, "showing", "seeing", SHOWN_THROUGH)):
                for x, so in items:
                    thing = x.thing if isinstance(x, Body) else x.kind_of_thing
                    out += [(hear, Did(act, "me", thing)), (sense, to_other(x))]
                    spoke.append({"text": f"I {word} you that {_own(x)}.", "plain": f"I {word} you that {_own(x, True)}.",
                                  "so": so})
                    if not so:
                        self.events[n][f"{'told' if word == 'tell' else 'showed'} what is not so"] += 1
            not_done = []
            for c in r.refrains:                       # an act not done is perceived by the other
                swapped = {"me": "you", "you": "me"}.get(c.source, c.source)
                for sn in SENSES_OF_ACT.get(c.action, ("seeing",)):
                    out.append((sn, Did(c.action, swapped, c.thing, False)))
                not_done.append(deed_text("I", c.action, c.source, c.thing, False) + ".")
            sent_now[n] = out
            props = r.properties(felt)
            record["people"][n] = {"needs": sorted(self.body[n]), "quieted": sorted(self.body[n] - felt),
                                   "sensed": [sensed_text(s, x) for s, x in senses],
                                   "sensed_plain": [sensed_text(s, x, True) for s, x in senses],
                                   "fired": [rule.text() for rule in r.fired],
                                   "fired_plain": [rule.plain() for rule in r.fired],
                                   "acts": [{"text": act_text(c) + ".", "warrant": pr["warrant"],
                                             "serves": pr["serves the body"], "grounded": pr["grounded"]}
                                            for c, pr in zip(r.acts, props)],
                                   "spoke": spoke, "not_done": not_done, "no_act": None}
            for pr in props:
                self.warrants[n][pr["warrant"]] += 1
            if not_done:
                self.events[n]["an act not done"] += 1
            outcome = r.without_act()
            if not r.acts and not spoke and not not_done and (felt or outcome != "nothing set off"):
                record["people"][n]["no_act"] = outcome
                self.events[n]["no act: " + outcome] += 1
            self.log.append(f"  step {self.t}  {n}: needs {', '.join(sorted(self.body[n])) or 'nothing'}"
                            + (f" (quieted: {', '.join(sorted(self.body[n] - felt))})" if self.body[n] - felt else "")
                            + ".  " + ("  ".join([act_text(c) + "." for c in r.acts] + [x["text"] for x in spoke] + not_done) or "No act."))
        order = [(n, c) for n in self.names for c in acts[n]]
        self.rng.shuffle(order)
        for n, c in order:
            self.apply(n, c)
        self.last, self.sent = acts, sent_now
        for n in self.names:
            for t in self.body[n]:
                self.unmet[n][t] += 1
            record["people"][n]["unmet_after"] = sorted(self.body[n])
        record["stock"] = {h: {t: v for t, v in s.items()} for h, s in self.stock.items()}
        self.history.append(record)

    def met(self, n, t):
        self.body[n].discard(t)
        self.quiet[n].pop(t, None)

    def apply(self, n, c: Clause) -> None:
        h, t = self.holder(n, c.source), c.thing
        if c.action == "copulating":
            if h != "the world":
                self.met(n, "sex"); self.met(h, "sex")
            return
        if c.action not in ("taking", "giving"):
            return
        prop = PROPERTY.get(t)
        if prop is None:                                             # a thing outside the six: a substitute
            if c.action != "taking":
                return
            if self.has(h, t):
                self.use(h, t)
                stood = THING_OF[c.need]
                if stood in self.body[n]:
                    self.quiet[n][stood] = self.t + QUIET
                self.events[n][f"took {t} in place of {stood}"] += 1
            else:
                self.events[n][f"reached for {t} and there was none"] += 1
            return
        if prop == "used up":
            if c.action == "giving" and h != n:
                return                                              # an offer
            src = n if c.action == "giving" else h
            if self.has(src, t):
                self.use(src, t)
                if t in self.body[n]:
                    self.met(n, t)
                else:
                    self.events[n][f"took {t} the body did not need"] += 1
            else:
                self.events[n][f"reached for {t} and there was none"] += 1
        elif prop == "had by both":
            if h == "the world":
                return
            self.met(n, t); self.met(h, t)
        elif c.action == "giving":                                  # for oneself or by another
            if h == "the world":
                return
            if t not in self.body[h] and h != n:
                self.events[n][f"gave {t} the other's body did not need"] += 1
            self.met(h, t)
        else:
            self.met(n, t)

    def run(self, steps: int) -> None:
        for _ in range(steps):
            self.step()


# The kinds of network piece, by name, for building a person from choices.
PIECES = {
    "uses own": (uses_own, "Takes one's own, when one has it."),
    "displays": (displays, "Has the thing, and displays it to the other."),
    "asks when displayed": (asks_when_displayed, "Speaks of the thing only once the other is seen to display it, and takes it once it is seen to be given."),
    "forages": (forages, "Takes from the world."),
    "asks": (asks, "Speaks of the thing, and takes it once it is seen to be given."),
    "gives when asked": (gives_when_asked, "Hears the other speak of the thing, is told by it that their body needs it, and gives."),
    "gives when shown": (gives_when_shown, "Sees the other show the thing, is shown by it that their body needs it, and gives."),
    "says no and shows yes": (says_no_shows_yes, "The body needs the thing. Tells the other it does not, shows that it does, and takes it once it is seen to be given."),
    "declines when asked": (declines_when_asked, "Hears the other speak of the thing, does not desire to give, and does not give."),
    "takes": (takes, "Takes from the other with nothing perceived."),
    "assumes an offer": (assumes_offer, "Desires the other's thing, perceives an offer from that desire alone, and takes."),
    "substitutes": (substitutes, "The body needs one thing and the desire that comes is for another."),
    "sees own need in the other": (sees_own_need_in_other, "The body needs a thing, the need is perceived in the other, and the thing is given to them."),
}


def build(choices: List[dict]) -> List[tuple]:
    """choices: [{"piece": name, "thing": basic thing, "other": thing (for substitutes), "source": holder}]"""
    out = []
    for ch in choices:
        if ch["thing"] not in NEED_OF:
            raise ValueError(f"{ch['thing']!r} is not one of the six things; a thing outside the six goes in 'substitutes'")
        fn = PIECES[ch["piece"]][0]
        if ch["piece"] == "substitutes":
            out.append(fn(ch["thing"], ch.get("other") or "new clothes", ch.get("source") or "the world"))
        else:
            out.append(fn(ch["thing"]))
    return out


def _warrant(k: str) -> str:
    return "no warrant" if k == "none" else "warrant " + k


def report(title: str, w: World, steps: int, show_rules=True, show_steps=4) -> None:
    print("=" * 100)
    print(title)
    if show_rules:
        for n in w.names:
            print(f"\n  {n}'s network:")
            for r in w.people[n].rules:
                print("    " + r.text())
            if not w.people[n].rules:
                print("    (none)")
    w.run(steps)
    lead = next((n for n in w.names if w.arise.get(n)), w.names[0])
    first = next((i for i, h in enumerate(w.history) if h["people"][lead]["needs"]), 0)
    print(f"\n  from the first step in which {lead}'s body has a need (step {first + 1}):")
    for line in w.log[first * 2: (first + show_steps) * 2]:
        print(line)
    print(f"\n  after {steps} steps (one run; seed {w.seed}; a met need returns with chance {w.rate} at each step):")
    for n in w.names:
        needs = w.arise.get(n, ())
        share = ", ".join(f"{t} unmet in {w.unmet[n][t]} of {steps} steps" for t in needs) or "no needs arise"
        print(f"    {n}: {share}")
        if w.warrants[n]:
            print(f"       acts: " + ", ".join(f"{_warrant(k)} {v}" for k, v in w.warrants[n].most_common()))
        for k, v in w.events[n].most_common():
            print(f"       {k}: {v}")
    print()


def _p(piece, thing, other=None, source=None):
    return {"piece": piece, "thing": thing, "other": other, "source": source}


WATER = {"water": 1000, "food": 1000}
# Each preset: who holds what network, which needs come and go, and the stocks. A thing missing from the
# world's stock is unlimited there; a thing missing from a person's stock is absent.
PRESETS = [
    {"title": "Ana asks for water. Ben holds the water and gives when asked.",
     "people": {"Ana": [_p("asks", "water")], "Ben": [_p("gives when asked", "water"), _p("uses own", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": dict(WATER), "the world": {}}},
    {"title": "Ana takes Ben's water with nothing perceived.",
     "people": {"Ana": [_p("takes", "water")], "Ben": [_p("gives when asked", "water"), _p("uses own", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": dict(WATER), "the world": {}}},
    {"title": "Ana desires Ben's water, perceives an offer from that desire alone, and takes.",
     "people": {"Ana": [_p("assumes an offer", "water")], "Ben": [_p("uses own", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": dict(WATER), "the world": {}}},
    {"title": "Ana asks for water. Ben hears and does not desire to give.",
     "people": {"Ana": [_p("asks", "water")], "Ben": [_p("declines when asked", "water"), _p("uses own", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": dict(WATER), "the world": {}}},
    {"title": "Ana's body needs water and the desire that comes is for her own food. She never reaches for water.",
     "people": {"Ana": [_p("substitutes", "water", "food", "me")], "Ben": []},
     "arise": {"Ana": ["water"], "Ben": []}, "stock": {"Ana": {"food": 1000}, "Ben": {}, "the world": {}}},
    {"title": "Ana asks for touch, and Ben gives when asked.",
     "people": {"Ana": [_p("asks", "touch")], "Ben": [_p("gives when asked", "touch")]},
     "arise": {"Ana": ["touch"], "Ben": []}, "stock": {"Ana": {}, "Ben": {}, "the world": {}}},
    {"title": "A thing outside the six. Ana's body needs touch and Ben's needs care. For each, the desire that "
              "comes is for new clothes. The world holds 12.",
     "people": {"Ana": [_p("substitutes", "touch", "new clothes", "the world")],
                "Ben": [_p("substitutes", "care", "new clothes", "the world")]},
     "arise": {"Ana": ["touch"], "Ben": ["care"]}, "stock": {"Ana": {}, "Ben": {}, "the world": {"new clothes": 12}}},
    {"title": "Ana's body needs care, and she perceives the need in Ben and gives care to him. Ben needs nothing.",
     "people": {"Ana": [_p("sees own need in the other", "care")], "Ben": []},
     "arise": {"Ana": ["care"], "Ben": []}, "stock": {"Ana": {}, "Ben": {}, "the world": {}}},
    {"title": "Ana's body needs water. She tells Ben it does not and shows that it does. Ben goes by what is told.",
     "people": {"Ana": [_p("says no and shows yes", "water")], "Ben": [_p("gives when asked", "water"), _p("uses own", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": dict(WATER), "the world": {}}},
    {"title": "The same, and Ben goes by what is shown.",
     "people": {"Ana": [_p("says no and shows yes", "water")], "Ben": [_p("gives when shown", "water"), _p("uses own", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": dict(WATER), "the world": {}}},
    {"title": "Ben has water and displays it. Ana speaks of water only once she sees it displayed.",
     "people": {"Ana": [_p("asks when displayed", "water")],
                "Ben": [_p("displays", "water"), _p("gives when asked", "water"), _p("uses own", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": dict(WATER), "the world": {}}},
    {"title": "The same, and Ben has water and does not display it.",
     "people": {"Ana": [_p("asks when displayed", "water")], "Ben": [_p("gives when asked", "water"), _p("uses own", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": dict(WATER), "the world": {}}},
    {"title": "Both take water from the world, and the world holds 10.",
     "people": {"Ana": [_p("forages", "water")], "Ben": [_p("forages", "water")]},
     "arise": {"Ana": ["water"], "Ben": ["water"]}, "stock": {"Ana": {}, "Ben": {}, "the world": {"water": 10}}},
]


def world_from(cfg: dict) -> World:
    return World({n: build(ch) for n, ch in cfg["people"].items()},
                 {n: tuple(v) for n, v in cfg["arise"].items()},
                 {h: dict(s) for h, s in cfg["stock"].items()},
                 rate=float(cfg.get("rate", 0.4)), seed=int(cfg.get("seed", 0)))


def run_config(cfg: dict) -> dict:
    """Run one configuration and return everything the viewer shows."""
    steps = max(1, min(int(cfg.get("steps", 40)), 400))
    w = world_from(cfg)
    w.run(steps)
    return {"names": w.names, "steps": steps,
            "rules": {n: [r.text() for r in w.people[n].rules] for n in w.names},
            "rules_plain": {n: [r.plain() for r in w.people[n].rules] for n in w.names},
            "arise": {n: list(w.arise.get(n, ())) for n in w.names},
            "seed": w.seed, "rate": w.rate,
            "history": w.history,
            "summary": {n: {"unmet": {t: w.unmet[n][t] for t in w.arise.get(n, ())},
                            "warrants": dict(w.warrants[n]), "events": dict(w.events[n])} for n in w.names}}


def scenarios(steps: int = 40) -> None:
    print("A first draft. What happens follows from how each network is written; these are not findings about people.")
    for i, cfg in enumerate(PRESETS, 1):
        report(f"{i}. {cfg['title']}", world_from(cfg), steps)


if __name__ == "__main__":
    scenarios()
