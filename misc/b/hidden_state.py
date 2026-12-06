"""A hidden state the person cannot read in themselves, which another can reach with the right questions.

Status: a formalisation of a candidate framework under development. Nothing here is tested against data.

Three things are kept apart for each person:

    what their body needs        hidden, from everyone including themselves
    what they feel               their own access to it; may be ambiguous (several candidates) or mistaken
    what has come to them        acts; these they can report, and others can perceive

A truthful person can only report what they feel and what has happened. So a truthful conversation can
still end in false agreement if the feeling is mixed. The other person has two ways to reach the hidden state:

    ask about acts      "Has water come to you?"  What has not come is what the body may need.
    try and ask again   bring one thing, then ask whether the need is still felt.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Set

from model5 import Thing


@dataclass
class Person:
    name: str
    needs: Set[Thing]                                  # hidden
    feels: Set[Thing]                                  # what it feels like it could be
    received: Set[Thing] = field(default_factory=set)  # what has come to them lately


def _or(things) -> str:
    names = sorted(t.value for t in things)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " or " + names[-1]


HEALTH_ME = "because I do not desire lack of health, which would come to me because"
HEALTH_YOU = "because I perceive that you do not desire lack of health, which would come to you because"


GIVER = "Mother"


def report(p: Person) -> str:
    """What the person can truthfully say, in the normal form. A single clear feeling is stated as a need of
    the body. A mixed feeling can only be stated as something perceived."""
    if not p.feels:
        return "I have no desire about it. My body does not need food or water."
    things = _or(p.feels)
    if len(p.feels) == 1:
        return f"I desire to bring {things} from {GIVER} to myself, {HEALTH_ME} my body needs {things}."
    return (f"I desire to bring {things} from {GIVER} to myself, {HEALTH_ME} I perceive that my body needs "
            f"{things}. I cannot tell which.")


def converse(asker: str, p: Person, ask_about_acts: bool, try_and_ask: bool) -> str:
    say = lambda who, line: print(f"   {who}: {line}")
    to = f"To {p.name}: "
    say(asker, to + "I perceive that you desire something. What do you desire me to bring from myself to you?")
    say(p.name, report(p))
    perceived = set(p.feels)

    if ask_about_acts:
        perceived = set()
        for t in Thing:
            if t is Thing.PARTNER:
                continue
            say(asker, to + f"I perceive that no one brings {t.value} to you. Is that so?")
            came = t in p.received
            say(p.name, f"Someone brings {t.value} to me." if came else f"No one brings {t.value} to me.")
            if not came:
                perceived.add(t)
        if perceived:
            x = _or(perceived)
            say(asker, to + f"I perceive that you desire me to bring {x} from myself to you, {HEALTH_YOU} your body needs {x}.")
        else:
            say(asker, to + "I perceive that you have no desire about it, because I perceive that your body does not need food or water.")

    if try_and_ask and len(perceived) > 1:
        for t in sorted(perceived, key=lambda x: x.value):
            say(asker, f"I bring {t.value} from myself to {p.name}, because I do not desire lack of health, "
                       f"which would come to {p.name} because I perceive that their body needs {t.value}.")
            say(asker, to + f"I perceive that your body no longer needs anything. Is that so?")
            if p.needs <= {t}:
                p.received.add(t)
                say(p.name, "I have no desire about it now. My body does not need anything.")
                perceived = {t}
                break
            rest = _or(perceived - {t}) if len(perceived) > 1 else _or(perceived)
            say(p.name, f"I still desire something, {HEALTH_ME} I perceive that my body needs something.")
            perceived.discard(t)

    if perceived == p.needs:
        return f"DISAMBIGUATED: {p.name}'s body needs {_or(p.needs)}, and now both perceive it" if p.needs else "DISAMBIGUATED: no need"
    if len(perceived) > 1 and p.needs <= perceived:
        return f"STILL AMBIGUOUS: it could be {_or(perceived)}; neither can tell which"
    return (f"FALSE AGREEMENT: both take it that {p.name}'s body needs {_or(perceived) if perceived else 'nothing'}, "
            f"and it needs {_or(p.needs)}. No one was untruthful.")


def scene(title: str, p: Person, acts: bool, tries: bool):
    print(f"\n{title}")
    print(f"   [hidden: body needs {_or(p.needs)}; feels it could be {_or(p.feels) if p.feels else 'nothing'}; "
          f"has received {_or(p.received) if p.received else 'nothing'}]")
    print("   => " + converse("Mother", p, acts, tries))


if __name__ == "__main__":
    W, F = Thing.WATER, Thing.FOOD
    scene("1. Ana cannot tell thirst from hunger. Mother asks only what she needs.",
          Person("Ana", {W}, {W, F}, {F}), acts=False, tries=False)
    scene("2. The same. Mother asks what has come to her.",
          Person("Ana", {W}, {W, F}, {F}), acts=True, tries=False)
    scene("3. Ana feels hunger, and her body needs water. Mother asks only what she needs.",
          Person("Ana", {W}, {F}, {F}), acts=False, tries=False)
    scene("4. The same. Mother asks what has come to her.",
          Person("Ana", {W}, {F}, {F}), acts=True, tries=False)
    scene("5. Nothing has come to her, so acts cannot settle it. Mother tries one thing and asks again.",
          Person("Ana", {W}, {W, F}, set()), acts=True, tries=True)
