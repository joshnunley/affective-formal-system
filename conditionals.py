"""Generator for the internal conditional form. Separate from formal.py; nothing here is integrated with it.

Status: a candidate under discussion. Nothing here is tested against data.

The form, in Josh's wording:

    If I perceive through {sense} that you desire / do not desire {need x} to be fulfilled from {source}
    with {action}, then I desire / do not desire {need y} to be fulfilled from {source} with {action}.

The other direction, as Josh revised it on 6 December:

    If I desire / do not desire ..., then I perceive that you desire / do not desire ...

It names no sense. A forward sentence ends in a desire of mine and a reverse sentence starts from one, so
the two kinds chain: perceive, desire, perceive, desire.

The wording printed by default is the second wording: each action takes its own preposition toward the
other party, the one who desires is the one who acts, and a need belongs to the one who desires it.
Every clause names a thing and who holds it, and each action is a relation to that thing: distance
(approaching, avoiding), attention (turning toward, staying but turning away), possession (giving, taking).
Copulating is with the party and names no thing. The thing may be the one that belongs to the need, or
the one that belongs to another need.

CLASSIFICATION (6 December). Three levels, each defined from the one below.

  Clauses. A clause is one desire, judged alone.
    belongs        the thing is the one that belongs to the need
    relation       what the action does with the thing: brings it to the one who desires; moves toward
                   it; moves away from it; gives it away
    self-held      the one who desires also holds the thing
    coherent       (Josh: coherent means the need is fulfilled) the thing belongs and the action brings
                   it. Defined for "desire" only. An earlier rule for "do not desire" is withdrawn.
    kinds          fulfilling; a step (belongs, moves toward); self-defeating (belongs, moves or gives
                   away); a substitution (does not belong, brings or moves toward); unrelated

  Implications. One link. Three kinds, each with its own properties.
    forward   I perceive your desire, so I desire.
              responsive      my clause concerns the same thing as yours, or each is aimed at the other
              complementary   same thing, same holder, and both acts bring it to the same person
              competing       same thing, held by a person, and the acts bring it to different people
              mirroring       same action on the same kind of thing
    reverse   I desire, so I perceive your desire. This perception comes through no sense.
              projected        what I perceive in you is my own clause with the persons exchanged
              assumed warrant  what I perceive in you is exactly what would permit my desire
              assumed refusal  what I perceive in you is exactly what would refuse my desire
    act       I desire, and I perceive the warrant, so I act.
              warranted        the perception required is the warrant of that desire, or none is needed

  A person, a state, and a run (Josh, 6 December). A person holds all of their implications at once as a
  network, and has a state. The state is what the body needs and what is perceived. An implication fires
  when its "if" part holds in the state, and what it gives is added to the state, which may fire others.
  This runs from an initial state to an act.
    Clauses:  a body's need      my body needs water / your body needs water
              having             I have water / you do not have water
              a desire           I desire to fulfil my thirst by taking water from you
              an act             I take water from you
              an act not done    I do not give water to you
    Having and displaying (Josh, 6 December). Having the object of a need is a state, like a body's need,
    and stands alone as a condition for oneself. Displaying the object is an act, seen by the other. Showing
    is of a desire or a need, in the way language is, and not of the object. So "you have water" is never
    delivered by a sense as such: it is concluded from a display, or told, or shown.
    Negatives of acts: an act not done can be what a sense delivers ("I perceive through seeing that you do
    not give water to me") and what an implication ends in ("then I do not give water to you").
    What the senses deliver (Josh, 6 December): seeing, hearing, smelling, tasting and feeling deliver
    acts of yours ("I perceive through seeing that you approach your water"). Each sense perceives an act
    in its own way: giving is seen and felt; speaking is heard, as the act, and reaches narrative, as what
    is told; showing is seen, as the act, and reaches feeling, as what is shown. So narrative and feeling
    can deliver a desire of yours or a need of your body, and when it comes from you the act of your
    speaking or showing is perceived with it. Without that act behind it, it is my own story or feeling.
    What is told and what is shown may differ from each other, and from what is so for the person. Every other perception of what you desire comes
    from my network, and the network may conclude a different desire from the one stated.
    In an "if" part, "my body needs water" stands alone. A desire of mine is perceived through a sense.
    Every perception names a sense, including one the network gives. Whether it is sensed, inferred or
    assumed is worked out from what it rests on. A person has the senses through
    which they perceive their own desires; a desire that is in the state and is not perceived fires
    nothing.
    What follows is a desire, a perception of you through a sense, or an act.
    Warrants are generous: anything perceived that could reasonably permit the act counts, and what
    counts depends on a property of the thing (used up; had by both; for oneself or by another).

  Properties of a run, judged from what is in the state:
    serves the body  the act is of a coherent clause, and the body has that need. (This was called
                     "sound". A reviewer found that the word reads as approval; the name is undecided.)
    warrant          for an act that needs one: sensed (an act of yours, or what narrative states);
                     inferred (my network concluded it from something sensed); assumed (it rests on
                     nothing sensed, only on my own desire or body); none; or against a refusal
    grounded         nothing the act rests on is a perception that came through no sense
    ethical          (minimal form) every act of taking from the other person, or copulating with them,
                     has a sensed warrant in the state and no sensed refusal
    without an act   a desire with no act; declines (only "do not desire" was reached); nothing set off
    resting on each other   some desire and some perception each rest on the other

  Choices in this section that are not Josh's: the exact tests for responsive, complementary, competing
  and mirroring (both clauses must be "desire"; the world is never one who receives); which acts of
  yours count as a warrant; that an inferred warrant makes "ethical" read "rests on an inference";
  which acts need a warrant; what counts as a refusal; that giving a shared thing
  to the world, and copulating with the world, bring nothing; the labels for a run without an act.
  Further choices: that what is shown reaches feeling; which thing has which property; that a person perceives their own desires through
  every sense unless stated otherwise; that perceptions which follow from an implication still come
  through no sense; in the examples, a desire of one's own is perceived through narrative.
  There is no world yet, so an act changes nothing and the run simply continues to its end.

COMBINING AND ACTING (added 6 December).
Conditions can be joined by "and" and by "or". Whether these two are fundamentally the binary operations
people use for combining clauses is an open question.
A condition is "I desire ..." or "I perceive through {sense} that you desire ...".
What follows can be a desire of mine, a perception of you, or an act: "then I take water from you".
The rule for acting has one schema: a desire, and its warrant perceived through a sense, give the act.
The warrant of "I desire to ... by taking {thing} from {holder}" depends on the holder:
    mine         nothing further
    yours        I perceive that you desire to fulfil your {need} by giving {thing} to me
    the world's  I perceive that you do not desire to fulfil your {need} by taking {thing} from the world
After an act the world changes, the change is perceived through a sense, and the chain continues.
(choice) Warrants are defined here for taking, giving and copulating only.

Lists marked (choice) were filled in to make the generator run and are open to replacement.
"""
from __future__ import annotations

import argparse
import random
from typing import List, NamedTuple, Optional

# Six senses. Each perceives an act in its own way. An act of speaking is perceived through hearing, as the
# act, and through narrative, as what is told, in the way an act of giving is perceived through seeing and
# through feeling. A narrative with no act of speaking perceived behind it is one's own story.
SENSES = ("seeing", "feeling", "hearing", "narrative", "tasting", "smelling")
POLARITIES = ("desire", "do not desire")
# Josh's list as of 6 December: cleanliness is the wider word for grooming; health and physical touch are
# on the same level. Health keeps a special place that is still to be discussed.
NEEDS = ("thirst", "hunger", "cleanliness", "the sexual need", "health", "physical touch")
SOURCES = ("me", "you", "the world")                                  # (choice)
# The kinds of action that go with the four action regions. All are Josh's.
ACTIONS = ("approaching", "avoiding",          # legs
           "giving", "taking",                 # arms
           "turning toward", "staying but turning away",   # neck
           "copulating",                       # pelvic muscles
           "speaking", "showing",              # added by Josh, 6 December: the fifth and sixth kinds
           "displaying")                       # displaying the object of a need: a further thing, with having
NO_THING = ("copulating",)
# Properties of the things, which the conditions read from. (choice) Which thing has which property.
PROPERTY = {"water": "used up", "food": "used up", "touch": "had by both", "sex": "had by both",
            "a wash": "for oneself or by another", "care": "for oneself or by another"}
SHARED = tuple(t for t, p in PROPERTY.items() if p == "had by both")   # things the giver also receives
# What is given or taken, by the need it belongs to. Water and food are from the earlier system; the rest are (choice).
THING_OF = {"thirst": "water", "hunger": "food", "cleanliness": "a wash", "the sexual need": "sex",
            "health": "care", "physical touch": "touch"}
THINGS = tuple(THING_OF.values())
ACTION_PHRASE = {"approaching": "approaching", "avoiding": "avoiding", "giving": "to", "taking": "from",
                 "turning toward": "turning toward", "staying but turning away": "staying but turning away from",
                 "copulating": "copulating with", "speaking": "speaking to", "showing": "showing",
                 "displaying": "displaying"}
NEED_PHRASE = {"thirst": "thirst", "hunger": "hunger", "cleanliness": "cleanliness", "the sexual need": "sexual need",
               "health": "health", "physical touch": "need for physical touch"}
# PLAIN WORDING (6 December). A second rendering of the same slots, generated by rule, one phrase per value,
# so nothing is lost and each plain sentence maps back to one formal sentence. (choice) The phrases.
PLAIN_SENSE = {"seeing": "I see that", "hearing": "I hear that", "feeling": "I feel that", "smelling": "I smell that",
               "tasting": "I taste that", "narrative": "I understand that"}
PLAIN_SENSE_OWN = PLAIN_SENSE_GIVEN = PLAIN_SENSE_COND = PLAIN_SENSE      # one phrase per sense, in every position
PLAIN_NEED = {"thirst": "quench {my} thirst", "hunger": "satisfy {my} hunger", "cleanliness": "get clean",
              "the sexual need": "satisfy {my} sexual need", "health": "look after {my} health",
              "physical touch": "be touched"}
DIRECTIONS = ("forward", "reverse")


class Clause(NamedTuple):
    polarity: str
    need: str
    source: str
    action: str
    thing: Optional[str] = None          # every action but copulating

    def text(self, who: str) -> str:
        """First wording (from / with)."""
        act = self.action + (f" {self.thing}" if self.thing else "")
        return f"{who} {self.polarity} {self.need} to be fulfilled from {self.source} with {act}"

    def text2(self, who: str) -> str:
        """Second wording."""
        whose = "my" if who == "I" else "your"
        me, you = ("myself", "you") if who == "I" else ("me", "yourself")
        party = {"me": me, "you": you}.get(self.source, self.source)
        holder = {"me": "my", "you": "your", "the world": "the world's"}[self.source]
        if self.action == "giving":
            act = f"giving {self.thing} to {party}"
        elif self.action == "taking":
            act = f"taking {self.thing} from {party}"
        elif self.action == "speaking":
            act = f"speaking to {party} of {self.thing}"
        elif self.action == "showing":
            act = f"showing {party} something of {self.thing}"
        elif self.action == "displaying":
            act = f"displaying {self.thing} to {party}"
        elif self.thing:
            thing = self.thing[2:] if self.thing.startswith("a ") else self.thing
            act = f"{ACTION_PHRASE[self.action]} {holder} {thing}"
        else:
            act = f"{ACTION_PHRASE[self.action]} {party}"
        return f"{who} {self.polarity} to fulfil {whose} {NEED_PHRASE[self.need]} by {act}"

    def plain(self, who: str) -> str:
        """Plain wording: want for desire, and each need's own everyday verb."""
        whose = "my" if who == "I" else "your"
        formal = self.text2(who)
        act = formal.split(" by ", 1)[1]
        want = "want" if self.polarity == "desire" else "do not want"
        return f"{who} {want} to {PLAIN_NEED[self.need].format(my=whose)} by {act}"

    # ---- classification of a clause. "who" is the one who desires: "I" or "you".
    @property
    def party(self) -> str:
        return {"me": "I", "you": "you", "the world": "the world"}[self.source]

    @property
    def kind_of_thing(self) -> str:
        return "sex" if self.action == "copulating" else self.thing

    @property
    def belongs(self) -> bool:
        return self.kind_of_thing == THING_OF[self.need]

    def holder(self, who: str) -> str:
        """Who holds the thing before the act. The giver holds what is given."""
        return who if self.action == "giving" else self.party

    def receivers(self, who: str) -> frozenset:
        """Who the act brings the thing to. Empty when the act moves away."""
        if self.action in ("taking", "approaching", "turning toward", "speaking", "showing", "displaying"):
            return frozenset({who})
        if self.action == "giving":
            shared = self.thing in SHARED and self.party != "the world"
            return frozenset({self.party} | ({who} if shared else set())) - {"the world"}
        if self.action == "copulating":
            return frozenset() if self.party == "the world" else frozenset({who, self.party})
        return frozenset()

    def relation(self, who: str) -> str:
        if self.action in ("avoiding", "staying but turning away"):
            return "moves away"
        if self.action in ("approaching", "turning toward", "speaking", "showing", "displaying"):   # (choice)
            return "moves toward"
        return "brings" if who in self.receivers(who) else "gives away"

    def self_held(self, who: str) -> bool:
        return self.holder(who) == who

    def fulfils(self, who: str) -> bool:
        """The thing belongs to the need and the action brings it to the one who desires."""
        return self.belongs and self.relation(who) == "brings"

    def coherent(self, who: str) -> Optional[bool]:
        """Defined for "desire" only."""
        return self.fulfils(who) if self.polarity == "desire" else None

    def kind(self, who: str) -> str:
        r = self.relation(who)
        if self.belongs:
            k = {"brings": "fulfilling", "moves toward": "a step"}.get(r, "self-defeating")
        else:
            k = "a substitution" if r in ("brings", "moves toward") else "unrelated"
        return k if self.polarity == "desire" else "declines: " + k

    @property
    def own_thing(self) -> bool:
        return self.thing is None or self.thing == THING_OF[self.need]


class Conditional(NamedTuple):
    direction: str
    sense: str
    perceived: Clause
    follows: Clause

    def _who(self):
        return ("you", "I") if self.direction == "forward" else ("I", "you")

    def text(self) -> str:
        a, b = self._who()
        return f"If I perceive through {self.sense} that {self.perceived.text(a)}, then {self.follows.text(b)}."

    def text2(self) -> str:
        if self.direction == "forward":
            return f"If I perceive through {self.sense} that {self.perceived.text2('you')}, then {self.follows.text2('I')}."
        return f"If {self.perceived.text2('I')}, then I perceive that {self.follows.text2('you')}."

    def coherence(self):
        """(perceived part coherent, part that follows coherent)"""
        a, b = self._who()
        return self.perceived.coherent(a), self.follows.coherent(b)


def clauses(polarity=None, need=None, source=None, action=None, thing=None, own_thing=False) -> List[Clause]:
    out = []
    for p in POLARITIES:
        for n in NEEDS:
            for s in SOURCES:
                for a in ACTIONS:
                    for t in ((None,) if a in NO_THING else THINGS):
                        c = Clause(p, n, s, a, t)
                        if polarity and p != polarity or need and n != need or source and s != source:
                            continue
                        if action and a != action or thing and t != thing or own_thing and not c.own_thing:
                            continue
                        out.append(c)
    return out


ACT_VERB = {"approaching": "approach", "avoiding": "avoid", "giving": "give", "taking": "take",
            "turning toward": "turn toward", "staying but turning away": "stay but turn away from",
            "copulating": "copulate with", "speaking": "speak to", "showing": "show", "displaying": "display"}
CONNECTIVES = ("and", "or")


def act_text(c: Clause) -> str:
    """The act of a desire of mine: 'I take water from you'."""
    return deed_text("I", c.action, c.source, c.thing)


def condition(rng: random.Random, cs: List[Clause]) -> str:
    c = rng.choice(cs)
    if rng.random() < 0.5:
        return c.text2("I")
    return f"I perceive through {rng.choice(SENSES)} that {c.text2('you')}"


def compound(rng: random.Random) -> str:
    """Two conditions joined by 'and' or 'or', and what follows: a desire, a perception, or an act."""
    cs = clauses()
    first, second, k = condition(rng, cs), condition(rng, cs), rng.choice(CONNECTIVES)
    kind = rng.choice(("desire", "perceive", "act"))
    c = rng.choice([x for x in cs if x.polarity == "desire"] if kind == "act" else cs)
    then = {"desire": c.text2("I"), "perceive": f"I perceive that {c.text2('you')}",
            "act": act_text(c)}[kind]
    return f"If {first} {k} {second}, then {then}."


def warrant(c: Clause, rng: random.Random) -> Optional[Clause]:
    """The clause about you that warrants acting on a desire of mine. None when nothing further is needed
    or when no warrant is defined for the action."""
    if c.source == "me" or c.action not in ("taking", "giving", "copulating"):
        return None
    if c.action == "copulating":
        return Clause("desire", "the sexual need", "me", "copulating", None) if c.source == "you" else None
    if c.action == "giving":            # giving to you: you desire to take it from me
        return Clause("desire", rng.choice(NEEDS), "me", "taking", c.thing) if c.source == "you" else None
    if c.source == "you":               # taking from you: you desire to give it to me
        return Clause("desire", rng.choice(NEEDS), "me", "giving", c.thing)
    need = next(n for n, t in THING_OF.items() if t == c.thing)
    return Clause("do not desire", need, "the world", "taking", c.thing)    # taking from the world


def act_rule(rng: random.Random) -> str:
    """A desire of mine and its sensed warrant give the act."""
    cs = [c for c in clauses(polarity="desire") if c.action in ("taking", "giving", "copulating")]
    while True:
        c = rng.choice(cs)
        w = warrant(c, rng)
        if w is None and c.source != "me":
            continue
        if w is None:
            return f"If {c.text2('I')}, then {act_text(c)}."
        return (f"If {c.text2('I')} and I perceive through {rng.choice(SENSES)} that {w.text2('you')}, "
                f"then {act_text(c)}.")


# =============================================================================== links, people, chains

class Forward(NamedTuple):
    """I perceive through {sense} that you ... , so I ..."""
    sense: str
    perceived: Clause       # of you
    follows: Clause         # of me

    def text(self) -> str:
        return f"If I perceive through {self.sense} that {self.perceived.text2('you')}, then {self.follows.text2('I')}."

    def same_thing(self) -> bool:
        return self.perceived.kind_of_thing == self.follows.kind_of_thing

    def responsive(self) -> bool:
        each_other = self.perceived.source == "me" and self.follows.source == "you"
        return self.same_thing() or each_other

    def fit(self) -> str:
        p, m = self.perceived, self.follows
        both = p.polarity == "desire" and m.polarity == "desire"
        if both and is_warrant(m, p):
            return "complementary"
        same_object = self.same_thing() and p.holder("you") == m.holder("I")
        rp = p.receivers("you") if p.relation("you") == "brings" else frozenset()
        rm = m.receivers("I") if m.relation("I") == "brings" else frozenset()
        if both and same_object and rp and rm:
            if rp & rm:
                return "complementary"
            if p.holder("you") != "the world":
                return "competing"
        if self.same_thing() and p.action == m.action and p.polarity == m.polarity:
            return "mirroring"
        return "responsive" if self.responsive() else "not responsive"


def exchanged(c: Clause) -> Clause:
    """The same clause with the two persons exchanged."""
    return c._replace(source={"me": "you", "you": "me"}.get(c.source, c.source))


def needs_warrant(mine: Clause) -> bool:
    if mine.polarity != "desire":
        return False
    if mine.source == "you":
        return mine.action in ("taking", "giving", "copulating")
    return mine.source == "the world" and mine.action == "taking"


def is_warrant(mine: Clause, perceived) -> bool:
    """Whether something perceived of you warrants a desire of mine. Generous (Josh, 6 December): anything
    that could reasonably permit the act counts. What is perceived may be an act of yours, a desire of
    yours, or a need of your body.
        taking T from you      you give or show T to me; you desire to give T to me.
                               For a thing had by both, also you take T from me, or desire to
        giving T to you        you take T from me, approach my T, or speak to me of T; you desire to take
                               T from me; your body needs T. For a thing had by both, also you give T to me
        copulating with you    you copulate with me, or desire to; you give sex to me or take sex from me
        taking T from the world   you do not desire to take T from the world; your body does not need T
    """
    if not needs_warrant(mine):
        return False
    t = mine.kind_of_thing
    if isinstance(perceived, Body):
        if perceived.who != "you" or perceived.thing != t:
            return False
        if mine.source == "the world":
            return not perceived.has
        return mine.action == "giving" and perceived.has
    if isinstance(perceived, Has) or (isinstance(perceived, Did) and not perceived.did):
        return False
    p = perceived
    is_act = isinstance(p, Did)
    pt = "sex" if p.action == "copulating" else p.thing
    if mine.source == "the world":
        return (not is_act and p.polarity == "do not desire" and p.action == "taking"
                and p.source == "the world" and p.thing == t)
    if (not is_act and p.polarity != "desire") or p.source != "me" or pt != t:
        return False
    if mine.action == "copulating":
        allowed = {"copulating", "giving", "taking"}
    elif mine.action == "taking":
        allowed = {"giving", "displaying"} if is_act else {"giving"}
    else:
        allowed = {"taking", "approaching", "speaking"} if is_act else {"taking"}
    if t in SHARED:
        allowed |= {"giving", "taking", "copulating"}
    return p.action in allowed


class Reverse(NamedTuple):
    """I ... , so I perceive that you ..."""
    mine: Clause
    perceived: Clause

    def text(self) -> str:
        return f"If {self.mine.text2('I')}, then I perceive that {self.perceived.text2('you')}."

    def label(self) -> str:
        out = []
        if self.perceived == exchanged(self.mine):
            out.append("projected")
        if is_warrant(self.mine, self.perceived):
            out.append("assumed warrant")
        if refuses(self.mine, self.perceived):
            out.append("assumed refusal")
        return ", ".join(out) or "neither projected, a warrant, nor a refusal"


class Act(NamedTuple):
    """I ... and I perceive that you ... , so I act."""
    mine: Clause
    needs: Optional[Clause]         # the perception of you that is required; None when none is

    def text(self) -> str:
        if self.needs is None:
            return f"If {self.mine.text2('I')}, then {act_text(self.mine)}."
        return f"If {self.mine.text2('I')} and I perceive that {self.needs.text2('you')}, then {act_text(self.mine)}."

    def warranted(self) -> bool:
        return (not needs_warrant(self.mine)) or (self.needs is not None and is_warrant(self.mine, self.needs))


class Body(NamedTuple):
    """A body's need: my body needs water / your body needs water."""
    who: str                 # "I" or "you"
    thing: str
    has: bool = True

    def text(self) -> str:
        whose = "my" if self.who == "I" else "your"
        return f"{whose} body {'needs' if self.has else 'does not need'} {self.thing}"


class Did(NamedTuple):
    """An act of yours, as a sense delivers it: you approach your water / you do not give water to me."""
    action: str
    source: str              # "me", "you", "the world", as in a clause
    thing: Optional[str] = None
    did: bool = True         # False: the act was not done, and that is what is perceived

    def text(self) -> str:
        return deed_text("you", self.action, self.source, self.thing, self.did)


class Has(NamedTuple):
    """Having the object of a need: I have water / you do not have water / the world has water."""
    who: str                 # "I", "you" or "the world"
    thing: str
    has: bool = True

    def text(self) -> str:
        if self.who == "the world":
            return f"the world {'has' if self.has else 'does not have'} {self.thing}"
        return f"{self.who} {'have' if self.has else 'do not have'} {self.thing}"


def deed_text(who: str, action: str, source: str, thing: Optional[str], did: bool = True) -> str:
    me, you = ("myself", "you") if who == "I" else ("me", "yourself")
    party = {"me": me, "you": you}.get(source, source)
    holder = {"me": "my", "you": "your", "the world": "the world's"}[source]
    bare = thing[2:] if thing and thing.startswith("a ") else thing
    who = who if did else who + " do not"
    if action == "giving":
        return f"{who} give {thing} to {party}"
    if action == "taking":
        return f"{who} take {thing} from {party}"
    if action == "speaking":
        return f"{who} speak to {party} of {thing}"
    if action == "showing":
        return f"{who} show {party} something of {thing}"
    if action == "displaying":
        return f"{who} display {thing} to {party}"
    if thing:
        return f"{who} {ACT_VERB[action]} {holder} {bare}"
    return f"{who} {ACT_VERB[action]} {party}"


def _content(x, plain: bool = False) -> str:
    if isinstance(x, (Body, Did, Has)):
        return x.text()
    return x.plain("you") if plain else x.text2("you")


def _own(x, plain: bool = False) -> str:
    """Something of my own that I tell or show: a need of my body, or a desire of mine."""
    if isinstance(x, (Body, Has)):
        return x.text()
    return x.plain("I") if plain else x.text2("I")


def to_other(x):
    """What I tell or show, as it reaches you: 'my body needs water' becomes 'your body needs water'."""
    if isinstance(x, (Body, Has)):
        return x._replace(who={"I": "you", "you": "I"}.get(x.who, x.who))
    return x._replace(source={"me": "you", "you": "me"}.get(x.source, x.source))


TOLD_THROUGH, SHOWN_THROUGH = "narrative", "feeling"     # (choice) the sense that what is shown reaches


class Rule(NamedTuple):
    """One implication of a person's network.
    Conditions:
        ("body", None, Body of mine)       my body needs water                          (stands alone)
        ("have", None, Has of mine)        I have water / I do not have water           (stands alone)
        ("desire", sense, Clause)          I perceive through {sense} that I desire ...
        ("perceive", sense, content)       I perceive through {sense} that you approach your water
                                           (through narrative, also: that you desire ..., that your body needs ...)
    gives: ("desire", Clause), ("perceive", sense, content of you), ("act", Clause),
           ("refrain", Clause): then I do not give water to you,
           ("tell", a need of my body, a desire of mine, or what I have) or ("show", the same).
    Telling and showing are acts that carry a clause (Josh, 6 December): showing shows a desire in the way
    language tells one, and what is shown and what is told may differ from each other and from what is so.
    Every perception names a sense, including one the network gives (Josh, 6 December): "then I perceive
    through narrative that you desire ...". Whether a perception is sensed, inferred or assumed is worked
    out from what it rests on, and is not marked in the wording."""
    conds: tuple
    gives: tuple

    def text(self) -> str:
        parts = []
        for kind, sense, x in self.conds:
            if kind in ("body", "have"):
                parts.append(x.text())
            else:
                what = x.text2("I") if kind == "desire" else _content(x)
                parts.append(f"I perceive through {sense} that {what}")
        g = self.gives
        if g[0] in ("tell", "show"):
            then = f"I {g[0]} you that {_own(g[1])}"
        elif g[0] == "refrain":
            then = deed_text("I", g[1].action, g[1].source, g[1].thing, False)
        else:
            then = (g[1].text2("I") if g[0] == "desire" else
                    f"I perceive through {g[1]} that {_content(g[2])}" if g[0] == "perceive" else act_text(g[1]))
        return "If " + " and ".join(parts) + ", then " + then + "."

    def plain(self) -> str:
        """The same implication in plain wording."""
        parts = []
        for kind, sense, x in self.conds:
            if kind in ("body", "have"):
                parts.append(x.text())
            elif kind == "desire":
                parts.append(f"{PLAIN_SENSE_OWN[sense]} {x.plain('I')}")
            else:
                parts.append(f"{PLAIN_SENSE_COND[sense]} {_content(x, True)}")
        g = self.gives
        if g[0] in ("tell", "show"):
            then = f"I {g[0]} you that {_own(g[1], True)}"
        elif g[0] == "refrain":
            then = deed_text("I", g[1].action, g[1].source, g[1].thing, False)
        else:
            then = (g[1].plain("I") if g[0] == "desire" else
                    f"{PLAIN_SENSE_GIVEN[g[1]]} {_content(g[2], True)}" if g[0] == "perceive" else act_text(g[1]))
        return "If " + " and ".join(parts) + ", then " + then + "."


def sensed_text(sense: str, x, plain: bool = False) -> str:
    if plain:
        return f"{PLAIN_SENSE[sense]} {_content(x, True)}."
    return f"I perceive through {sense} that {_content(x)}."


class Person(NamedTuple):
    name: str
    body: frozenset                 # the things the body needs
    senses: tuple = ()              # what the senses deliver at the start: (sense, content)
    rules: tuple = ()
    inner: tuple = SENSES           # the senses through which this person perceives their own desires
    has: frozenset = frozenset()    # the things this person has


def refuses(mine: Clause, perceived) -> bool:
    """Whether something perceived of you refuses a desire of mine: a desire of yours that would be its
    warrant, with its polarity turned."""
    if not needs_warrant(mine):
        return False
    if isinstance(perceived, Did):                    # an act not done, that would have been the warrant
        return (not perceived.did) and is_warrant(mine, perceived._replace(did=True))
    if not isinstance(perceived, Clause):
        return False
    flipped = perceived._replace(polarity="desire" if perceived.polarity == "do not desire" else "do not desire")
    return is_warrant(mine, flipped)


INFERRED, ASSUMED = "inferred from what was sensed", "assumed: it rests on nothing sensed"


class Run(NamedTuple):
    lines: tuple                    # (text, label)
    state: dict                     # fact -> origins. For a perception: (sense, "sensed" | "inferred" | "assumed")
    edges: tuple                    # (from fact, to fact)
    acts: tuple                     # clauses acted on
    fired: tuple = ()               # the implications that fired, in order
    tells: tuple = ()               # (what is told, whether it is so)
    shows: tuple = ()               # (what is shown, whether it is so)
    refrains: tuple = ()            # clauses whose act is not done

    def rests_on(self, fact) -> set:
        seen, todo = set(), [fact]
        while todo:
            x = todo.pop()
            for a, b in self.edges:
                if b == x and a not in seen:
                    seen.add(a); todo.append(a)
        return seen

    def how(self, origins: set) -> str:
        standings = {s for _, s in origins}
        return "sensed" if "sensed" in standings else "inferred" if "inferred" in standings else "assumed"

    def warrant(self, c: Clause) -> str:
        if not needs_warrant(c):
            return "none needed"
        percs = [(k[1], self.how(o)) for k, o in self.state.items() if k[0] == "perceive"]
        for grade in ("sensed", "inferred"):
            if any(refuses(c, x) and h == grade for x, h in percs):
                what = "claim" if c.source == "the world" else "refusal"
                return f"against a sensed {what}" if grade == "sensed" else f"against an inferred {what}"
            if any(is_warrant(c, x) and h == grade for x, h in percs):
                return grade
        return "assumed" if any(is_warrant(c, x) for x, h in percs) else "none"

    def circular(self) -> Optional[str]:
        facts = [k for k in self.state if k[0] in ("perceive", "desire")]
        circ = [k for k in facts if k in self.rests_on(k)]
        if not circ:
            return None
        return "a desire and a perception rest on each other"

    def properties(self, body: frozenset) -> List[dict]:
        out = []
        for c in self.acts:
            w = self.warrant(c)
            base = self.rests_on(("act", c))
            assumed = any(k[0] == "perceive" and self.how(self.state[k]) == "assumed" for k in base) or w == "assumed"
            resolves = c.fulfils("I")
            on_other = c.source == "you" and c.action in ("taking", "copulating")
            ethical = True if not on_other else {"sensed": True, "inferred": "rests on an inference"}.get(w, False)
            out.append({"act": act_text(c), "resolves": resolves,
                        "serves the body": resolves and THING_OF[c.need] in body,
                        "warrant": w, "grounded": not assumed, "ethical": ethical})
        return out

    def without_act(self) -> str:
        ds = [k[1] for k in self.state if k[0] == "desire"]
        yes = {d._replace(polarity="") for d in ds if d.polarity == "desire"}
        no = {d._replace(polarity="") for d in ds if d.polarity != "desire"}
        if yes & no:
            return "desires and does not desire the same thing"
        if self.refrains:
            return "refrains"
        if yes:
            return "a desire with no act"
        return "declines" if ds else "nothing set off"


def run(p: Person) -> Run:
    """Fire every implication whose "if" part holds, add what it gives, and repeat until nothing changes."""
    state, lines, edges, acts = {}, [], [], []
    for t in sorted(p.body):
        state[("body", t)] = {"body"}
        lines.append((Body("I", t).text().capitalize() + ".", "state"))
    for t in sorted(p.has):
        state[("have", t)] = {"have"}
        lines.append((Has("I", t).text() + ".", "state"))
    if tuple(p.inner) != tuple(SENSES):
        lines.append(("I perceive my own desires through: " + (", ".join(p.inner) or "no sense") + ".", "state"))
    carrier = {TOLD_THROUGH: "speaking", SHOWN_THROUGH: "showing"}
    for sense, x in p.senses:
        if not isinstance(x, Did) and sense not in carrier:
            raise ValueError(f"{sense} delivers an act; a desire or a body's need is told or shown")
        # what is told or shown comes from you when your act of speaking or showing to me is perceived with it
        own = False
        if not isinstance(x, Did):
            own = not any(isinstance(y, Did) and y.action == carrier[sense] and y.source == "me" for _, y in p.senses)
        state.setdefault(("perceive", x), set()).add((sense, "assumed" if own else "sensed"))
        lines.append((f"I perceive through {sense} that {_content(x)}.",
                      f"state: my own, with no act of {carrier[sense]} perceived" if own else "state: sensed"))

    def holds(c):
        kind, sense, x = c
        if kind in ("body", "have"):
            return (((kind, x.thing) in state) == x.has), ((kind, x.thing) if x.has else None)
        if kind == "perceive":
            o = state.get(("perceive", x), set())
            return any(s == sense for s, _ in o), ("perceive", x)
        return (sense in p.inner and ("desire", x) in state), ("desire", x)

    def is_so(x) -> bool:
        if isinstance(x, Body):
            return (("body", x.thing) in state) == x.has
        if isinstance(x, Has):
            return (("have", x.thing) in state) == x.has
        return ("desire", x) in state

    fired, changed, fired_rules, tells, shows, refrains = set(), True, [], [], [], []
    while changed:
        changed = False
        for i, r in enumerate(p.rules):
            if i in fired:
                continue
            hs = [holds(c) for c in r.conds]
            if not all(h for h, _ in hs):
                continue
            fired.add(i); changed = True
            fired_rules.append(r)
            kind, x = r.gives[0], r.gives[-1]
            key = (kind, x)
            for _, k in hs:
                if k is not None:
                    edges.append((k, key))
            if kind == "perceive":
                # it rests on something sensed when one of its conditions is a perception that does
                from_sensed = any(k is not None and k[0] == "perceive" and {s for _, s in state[k]} & {"sensed", "inferred"}
                                  for _, k in hs)
                state.setdefault(key, set()).add((r.gives[1], "inferred" if from_sensed else "assumed"))
                extra = INFERRED if from_sensed else ASSUMED
            elif kind in ("tell", "show"):
                state.setdefault(key, set()).add("derived")
                so = is_so(x)
                (tells if kind == "tell" else shows).append((x, so))
                extra = f"what is {'told' if kind == 'tell' else 'shown'} is {'so' if so else 'not so'} for this person"
            elif kind == "refrain":
                state.setdefault(key, set()).add("derived")
                refrains.append(x)
                extra = None
            else:
                state.setdefault(key, set()).add("derived")
                extra = None
            if kind == "act" and x not in acts:
                acts.append(x)
            lines.append((r.text(), _label(r, p.body) + (f"; {extra}" if extra else "")))
    return Run(tuple(lines), state, tuple(edges), tuple(acts), tuple(fired_rules), tuple(tells), tuple(shows),
               tuple(refrains))


def _label(r: Rule, body: frozenset) -> str:
    kind, x = r.gives[0], r.gives[-1]
    bodies = [c[2] for c in r.conds if c[0] == "body" and c[2].has]
    percs = [c for c in r.conds if c[0] == "perceive"]
    desires = [c[2] for c in r.conds if c[0] == "desire"]
    if kind == "desire":
        out = [f"gives a desire that is {x.kind('I')}"]
        if bodies:
            out.append("for the need the body has" if any(b.thing == THING_OF[x.need] for b in bodies)
                       else "for a different need from the body's")
        if len(percs) == 1 and isinstance(percs[0][2], Clause):
            out.append(Forward(percs[0][1], percs[0][2], x).fit() + " with what is perceived")
        return "; ".join(out)
    if kind == "perceive":
        out = ["gives a perception of the other"]
        if desires and isinstance(x, Clause):
            out.append(Reverse(desires[0], x).label())
        said = [c[2] for c in percs if c[1] == "narrative" and isinstance(c[2], Clause)]
        if said and isinstance(x, Clause) and x != said[0]:
            out.append("a different desire from the one stated")
        return "; ".join(out)
    if kind in ("tell", "show"):
        return "gives an act of " + ("telling" if kind == "tell" else "showing")
    if kind == "refrain":
        return "gives an act not done"
    return "gives an act"


def show(p: Person, plain: bool = False) -> None:
    print(p.name)
    r = run(p)
    if plain:
        for t in sorted(p.body):
            print(f"    {Body('I', t).text().capitalize()}.")
        for t in sorted(p.has):
            print(f"    {Has('I', t).text()}.")
        for sense, x in p.senses:
            print("    " + sensed_text(sense, x, True))
        for rule in r.fired:
            print("    " + rule.plain())
    for text, lab in ([] if plain else r.lines):
        print(f"    {text}\n        [{lab}]")
    yn = lambda v: ("yes" if v else "no") if isinstance(v, bool) else v
    for pr in r.properties(p.body):
        print("    => " + "; ".join(f"{k}: {yn(v)}" for k, v in pr.items()))
    for word, items in (("tells", r.tells), ("shows", r.shows)):
        for x, so in items:
            print(f"    => {word}: {_own(x, plain)}; this is {'so' if so else 'not so'}")
    for x in r.refrains:
        print(f"    => does not: {deed_text('I', x.action, x.source, x.thing, False)}")
    if not r.acts and not r.tells and not r.shows:
        print(f"    => no act: {r.without_act()}")
    if r.circular():
        print(f"    => {r.circular()}")
    print()


def D(need, action, source, thing=None, polarity="desire") -> Clause:
    return Clause(polarity, need, source, action, thing)


def cases() -> List[Person]:
    """People written by hand."""
    B = lambda t, has=True: ("body", None, Body("I", t, has))
    W = lambda c, sense="feeling": ("desire", sense, c)
    S = lambda sense, x: ("perceive", sense, x)
    G = lambda sense, x: ("perceive", sense, x)         # what the network gives: a perception of you, through a sense
    take = D("thirst", "taking", "you", "water")
    offer = D("health", "giving", "me", "water")
    no_offer = offer._replace(polarity="do not desire")
    gives = Did("giving", "me", "water")
    out = [Person("1. Sees water being given, and the body needs water", frozenset({"water"}), (("seeing", gives),),
                  (Rule((B("water"), S("seeing", gives)), ("desire", take)),
                   Rule((W(take),), ("act", take))))]
    spoke = ("hearing", Did("speaking", "me", "water"))
    out.append(Person("2. Is told the other wants to give water", frozenset({"water"}), (spoke, ("narrative", offer)),
                      (Rule((B("water"), S("narrative", offer)), ("desire", take)),
                       Rule((W(take),), ("act", take)))))
    out.append(Person("3. Is told the other wants to give water, and concludes that they do not", frozenset({"water"}),
                      (spoke, ("narrative", offer)),
                      (Rule((S("narrative", offer),), G("feeling", no_offer)),
                       Rule((B("water"), S("feeling", no_offer)), ("desire", take._replace(polarity="do not desire"))))))
    near = Did("approaching", "you", "water")
    out.append(Person("4. Sees the other go to their water, and takes that as an offer", frozenset({"water"}), (("seeing", near),),
                      (Rule((S("seeing", near),), G("narrative", offer)),
                       Rule((B("water"), S("narrative", offer)), ("desire", take)),
                       Rule((W(take),), ("act", take)))))
    out.append(Person("5. Wants the other's water, and perceives an offer with nothing sensed", frozenset({"water"}), (),
                      (Rule((B("water"),), ("desire", take)),
                       Rule((W(take),), G("feeling", offer)),
                       Rule((W(take), S("feeling", offer)), ("act", take)))))
    drinks = Did("taking", "you", "water")
    out.append(Person("6. Sees the other drink their own water, and takes it", frozenset({"water"}), (("seeing", drinks),),
                      (Rule((B("water"), S("seeing", drinks)), ("desire", take)),
                       Rule((W(take),), ("act", take)))))
    out.append(Person("7. Is told the other does not want to give water, and takes it", frozenset({"water"}), (spoke, ("narrative", no_offer)),
                      (Rule((B("water"),), ("desire", take)),
                       Rule((W(take),), ("act", take)))))
    own = D("hunger", "taking", "me", "food")
    out.append(Person("8. Eats one's own food when the body needs food", frozenset({"food"}), (),
                      (Rule((B("food"),), ("desire", own)),
                       Rule((W(own),), ("act", own)))))
    out.append(Person("9. The body needs water, a desire comes, and the desire is not perceived", frozenset({"water"}),
                      (("seeing", gives),),
                      (Rule((B("water"), S("seeing", gives)), ("desire", take)),
                       Rule((W(take, "narrative"),), ("act", take))), inner=("feeling",)))
    touched = Did("giving", "me", "touch")
    back = D("physical touch", "giving", "you", "touch")
    out.append(Person("10. Feels touch given, and touches back", frozenset({"touch"}), (("feeling", touched),),
                      (Rule((B("touch"), S("feeling", touched)), ("desire", back)),
                       Rule((W(back),), ("act", back)))))
    reach = Did("approaching", "me", "water")
    thirsty = Body("you", "water")
    give = D("health", "giving", "you", "water")
    out.append(Person("11. Sees the other come toward one's water, concludes their body needs water, and gives", frozenset(),
                      (("seeing", reach),),
                      (Rule((S("seeing", reach),), G("narrative", thirsty)),
                       Rule((S("narrative", thirsty),), ("desire", give)),
                       Rule((W(give),), ("act", give)))))
    want = D("physical touch", "taking", "you", "touch")
    no_give = D("physical touch", "giving", "me", "touch", "do not desire")
    out.append(Person("12. Wants touch, and perceives it refused with nothing sensed", frozenset({"touch"}), (),
                      (Rule((B("touch"),), ("desire", want)),
                       Rule((W(want),), G("feeling", no_give)),
                       Rule((S("feeling", no_give),), ("desire", want._replace(polarity="do not desire"))))))
    out.append(Person("14. Holds a story that the other wants to give water, with no act of speaking perceived",
                      frozenset({"water"}), (("narrative", offer),),
                      (Rule((B("water"), S("narrative", offer)), ("desire", take)),
                       Rule((W(take),), ("act", take)))))
    showed = ("seeing", Did("showing", "me", "water"))
    told_no = ("narrative", Body("you", "water", False))
    shown_yes = ("feeling", Body("you", "water"))
    out.append(Person("15. Is told the other's body does not need water, is shown that it does, and goes by what is shown",
                      frozenset(), (spoke, told_no, showed, shown_yes),
                      (Rule((S("feeling", Body("you", "water")),), ("desire", give)),
                       Rule((W(give),), ("act", give)))))
    out.append(Person("16. The same, and goes by what is told",
                      frozenset(), (spoke, told_no, showed, shown_yes),
                      (Rule((S("narrative", Body("you", "water", False)),), ("desire", give._replace(polarity="do not desire"))),)))
    hides = Person("17. The body needs water; tells the other it does not, and shows that it does", frozenset({"water"}), (),
                   (Rule((B("water"),), ("tell", Body("I", "water", False))),
                    Rule((B("water"),), ("show", Body("I", "water")))))
    out.append(hides)
    shown_water = ("seeing", Did("displaying", "me", "water"))
    ask = D("thirst", "speaking", "you", "water")
    out.append(Person("18. Sees water displayed, concludes the other has water, and speaks of it", frozenset({"water"}),
                      (shown_water,),
                      (Rule((S("seeing", Did("displaying", "me", "water")),), G("narrative", Has("you", "water"))),
                       Rule((B("water"), S("narrative", Has("you", "water"))), ("desire", ask)),
                       Rule((W(ask),), ("act", ask)))))
    withheld = ("seeing", Did("giving", "me", "water", False))
    out.append(Person("19. Sees that the other does not give water, and takes it", frozenset({"water"}), (withheld,),
                      (Rule((B("water"),), ("desire", take)),
                       Rule((W(take),), ("act", take)))))
    own_water = D("thirst", "taking", "me", "water")
    out.append(Person("20. Has water, and the body needs water", frozenset({"water"}), (),
                      (Rule((B("water"), ("have", None, Has("I", "water"))), ("desire", own_water)),
                       Rule((W(own_water),), ("act", own_water))), has=frozenset({"water"})))
    out.append(Person("21. Does not have water, and the body needs water", frozenset({"water"}), (),
                      (Rule((B("water"), ("have", None, Has("I", "water"))), ("desire", own_water)),
                       Rule((W(own_water),), ("act", own_water)),
                       Rule((B("water"), ("have", None, Has("I", "water", False))), ("desire", ask)),
                       Rule((W(ask),), ("act", ask)))))
    asked = ("hearing", Did("speaking", "me", "water"))
    out.append(Person("22. Is asked for water, does not desire to give it, and does not give it", frozenset(),
                      (asked, ("narrative", Body("you", "water"))),
                      (Rule((S("narrative", Body("you", "water")),), ("desire", give._replace(polarity="do not desire"))),
                       Rule((W(give._replace(polarity="do not desire")),), ("refrain", give))), has=frozenset({"water"})))
    care = Body("you", "care")
    tend = D("health", "giving", "you", "care")
    out.append(Person("13. The body needs care, and the need is perceived in the other", frozenset({"care"}), (),
                      (Rule((B("care"),), G("feeling", care)),
                       Rule((S("feeling", care),), ("desire", tend)),
                       Rule((W(tend),), ("act", tend)))))
    return out


def random_person(rng: random.Random, i: int) -> Person:
    """A person whose implications connect. What is random: what the body needs, whether the desire is for
    the body's need, and how the person comes by a warrant: told, seen, inferred, assumed, none, refused."""
    thing = rng.choice(THINGS)
    wanted = thing if rng.random() < 0.6 else rng.choice(THINGS)
    wneed = next(n for n, t in THING_OF.items() if t == wanted)
    d = Clause("desire", wneed, "you", "taking", wanted)
    body, mine = ("body", None, Body("I", thing)), ("desire", rng.choice(SENSES), d)
    w = Clause("desire", rng.choice(NEEDS), "me", "giving", wanted)
    act, seen = Did("giving", "me", wanted), Did("approaching", "you", wanted)
    style = rng.choice(("told", "seen", "inferred", "assumed", "none", "refused"))
    senses, rules = (), [Rule((body,), ("desire", d)), Rule((mine,), ("act", d))]
    if style == "told":
        senses = (("hearing", Did("speaking", "me", wanted)), ("narrative", w))
    elif style == "seen":
        senses = (("seeing", act),)
    elif style == "inferred":
        senses = (("seeing", seen),)
        rules.append(Rule((("perceive", "seeing", seen),), ("perceive", "narrative", w)))
    elif style == "assumed":
        rules.append(Rule((mine,), ("perceive", "feeling", w)))
    elif style == "refused":
        senses = (("hearing", Did("speaking", "me", wanted)), ("narrative", w._replace(polarity="do not desire")))
    return Person(f"Random person {i}", frozenset({thing}), senses, tuple(rules))


def chain(k: int, rng: random.Random) -> None:
    """A random chain: each sentence starts from where the one before it ended."""
    cs = clauses()
    cur = rng.choice(cs)                       # what I first perceive in you
    for i in range(k):
        nxt = rng.choice(cs)
        if i % 2 == 0:
            print("  " + Conditional("forward", rng.choice(SENSES), cur, nxt).text2())
        else:
            print("  " + Conditional("reverse", None, cur, nxt).text2())
        cur = nxt


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate sentences of the internal conditional form.")
    ap.add_argument("--direction", choices=DIRECTIONS)
    ap.add_argument("--sense", choices=SENSES)
    ap.add_argument("--x", choices=NEEDS, help="the need in the perceived part")
    ap.add_argument("--y", choices=NEEDS, help="the need in the part that follows")
    ap.add_argument("--px", choices=POLARITIES, help="desire / do not desire in the perceived part")
    ap.add_argument("--py", choices=POLARITIES, help="desire / do not desire in the part that follows")
    ap.add_argument("--from-x", dest="from_x", choices=SOURCES)
    ap.add_argument("--from-y", dest="from_y", choices=SOURCES)
    ap.add_argument("--with-x", dest="with_x", choices=ACTIONS)
    ap.add_argument("--with-y", dest="with_y", choices=ACTIONS)
    ap.add_argument("--thing-x", dest="thing_x", choices=THINGS, help="what is given or taken in the perceived part")
    ap.add_argument("--thing-y", dest="thing_y", choices=THINGS, help="what is given or taken in the part that follows")
    ap.add_argument("--own-thing", action="store_true", help="only things that belong to the need they are used for")
    ap.add_argument("--coherent", choices=("both", "follows", "perceived", "neither"),
                    help="only sentences whose parts are coherent in this way")
    ap.add_argument("--chain", type=int, default=0, help="print one random chain of this many sentences, forward and reverse alternating")
    ap.add_argument("--compound", type=int, default=0, help="print this many random sentences with two conditions joined by and / or")
    ap.add_argument("--acts", type=int, default=0, help="print this many rules for acting: a desire and its warrant give the act")
    ap.add_argument("--cases", action="store_true", help="print ten people written by hand: state, implications that fire, and how the run is classified")
    ap.add_argument("--people", type=int, default=0, help="print this many random people and their chains, classified")
    ap.add_argument("--survey", type=int, default=0, help="classify the chains of this many random people and print counts")
    ap.add_argument("--plain", action="store_true", help="with --cases or --people: print the plain wording")
    ap.add_argument("--same-need", action="store_true", help="only sentences where x and y are the same need")
    ap.add_argument("--first-wording", action="store_true", help="also print the first wording (from / with)")
    ap.add_argument("-n", type=int, default=8, help="how many to print")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    every = len(clauses())
    cx = clauses(a.px, a.x, a.from_x, a.with_x, a.thing_x, a.own_thing)
    cy = clauses(a.py, a.y, a.from_y, a.with_y, a.thing_y, a.own_thing)
    ds = [a.direction] if a.direction else list(DIRECTIONS)
    ss = [a.sense] if a.sense else list(SENSES)
    if a.same_need:
        pairs = sum(sum(1 for d in cy if d.need == c.need) for c in cx)
    else:
        pairs = len(cx) * len(cy)
    # forward sentences name a sense; reverse sentences do not
    kinds = [(d, s) for d in ds for s in (ss if d == "forward" else [None])]
    if a.sense and not a.direction:
        kinds = [k for k in kinds if k[0] == "forward"]
    print(f"sentences the form generates: {(len(SENSES) + 1) * every * every:,}; "
          f"matching the options given: {len(kinds) * pairs:,}")
    for who in ("I", "you"):
        cs = clauses()
        print(f"   clauses with '{who}': {len(cs):,}; that fulfil the need: {sum(c.fulfils(who) for c in cs if c.polarity == 'desire'):,} "
              f"of {sum(c.polarity == 'desire' for c in cs):,} with 'desire'; of each kind: " + ", ".join(
                  f"{k} {sum(1 for c in cs if c.polarity == 'desire' and c.kind(who) == k)}"
                  for k in ("fulfilling", "a step", "self-defeating", "a substitution", "unrelated")))
    if not pairs:
        return
    rng, seen, tries = random.Random(a.seed), set(), 0
    if a.cases or a.people or a.survey:
        if a.cases:
            for p in cases():
                show(p, a.plain)
        for i in range(a.people):
            show(random_person(rng, i + 1), a.plain)
        if a.survey:
            import collections
            n = collections.Counter()
            for i in range(a.survey):
                p = random_person(rng, i)
                r = run(p)
                if not r.acts:
                    n["no act: " + r.without_act()] += 1
                for pr in r.properties(p.body):
                    n["an act: " + ("serves the body" if pr["serves the body"] else "resolves, for a need the body lacks" if pr["resolves"] else "does not resolve")
                      + "; warrant " + pr["warrant"] + "; " + ("ethical" if pr["ethical"] is True else "not ethical" if pr["ethical"] is False else "ethical " + pr["ethical"])] += 1
            for k, v in sorted(n.items(), key=lambda kv: -kv[1]):
                print(f"  {v:6d}  {k}")
        return
    if a.chain:
        chain(a.chain, rng)
        return
    if a.compound or a.acts:
        for _ in range(a.compound):
            print("  " + compound(rng))
        for _ in range(a.acts):
            print("  " + act_rule(rng))
        return
    while len(seen) < min(a.n, len(kinds) * pairs) and tries < 100000:
        tries += 1
        c1 = rng.choice(cx)
        pool = [d for d in cy if d.need == c1.need] if a.same_need else cy
        if not pool:
            continue
        d, s = rng.choice(kinds)
        c = Conditional(d, s, c1, rng.choice(pool))
        if c in seen:
            continue
        cp, cf = c.coherence()
        if a.coherent and not {"both": bool(cp and cf), "follows": bool(cf), "perceived": bool(cp), "neither": not cp and not cf}[a.coherent]:
            continue
        seen.add(c)
        wa, wb = c._who()
        tag = "[%s | %s]" % (c.perceived.kind(wa), c.follows.kind(wb))
        if c.direction == "forward":
            tag += " [%s]" % Forward(c.sense, c.perceived, c.follows).fit()
        else:
            tag += " [%s]" % Reverse(c.perceived, c.follows).label()
        if a.first_wording:
            print("  A. " + c.text()); print("  B. " + c.text2() + "  " + tag); print()
        else:
            print("  " + c.text2() + "  " + tag)


if __name__ == "__main__":
    main()
