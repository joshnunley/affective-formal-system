# affective-formal-system

A candidate framework in which a person is a body with a few needs and a network of if-then implications.
The senses deliver what another person does. The network turns the body's needs and what is perceived into
desires, further perceptions, and acts. A small simulation runs two such people in a shared world.

Everything here is under development. Nothing has been tested against data. What the simulation shows
follows from how each person's network is written.

This is version 1, tagged `v1`. Extensions go into a later version, and version 1 stays as it is.

## Files

| File | Contents |
|---|---|
| [conditionals.py](conditionals.py) | The form: clauses, implications, a person's state, how a run is classified |
| [simulation.py](simulation.py) | Two people and a world, in steps. Thirteen example scenarios |
| [viewer.py](viewer.py) | A page for running the simulation with different choices and seeing each step |
| [conversational/](conversational/) | An earlier formal system for conversations about needs, with its specification and output |

All of it needs only the Python standard library.

## Running it

```bash
python3 viewer.py
```

Then open http://localhost:8765. Choose each person's network from named pieces, which needs come and go in
each body, and what each holds. The page shows the needs and acts at every step, the sentences behind any
step you select, and a summary. The wording can be switched between plain and formal.

```bash
python3 simulation.py
```

prints the thirteen scenarios.

```bash
python3 conditionals.py --cases
```

prints twenty-two people written by hand, each run from a starting state. Add `--plain` for the plain wording.

## The form

**Six needs,** each with the thing that belongs to it: thirst (water), hunger (food), cleanliness (a wash),
the sexual need (sex), health (care), physical touch (touch).

**Six senses:** seeing, hearing, smelling, tasting, feeling, narrative.

**Six kinds of action:** approaching and avoiding; giving and taking; turning toward and staying but turning
away; copulating; speaking; showing. A further act, displaying, concerns the object of a need.

**Clauses.**

| Clause | Example |
|---|---|
| A body's need | my body needs water |
| Having | I have water / I do not have water |
| A desire | I desire to fulfil my thirst by taking water from you |
| An act | I take water from you |
| An act not done | I do not give water to you |

**What the senses deliver.** Each sense perceives an act in its own way. Giving is seen and felt. Speaking is
heard, as the act, and reaches narrative, as what is told. Showing is seen, as the act, and reaches feeling,
as what is shown. Showing is of a desire or a need, in the way language is, and not of the object. So seeing,
hearing, smelling and tasting deliver acts ("I perceive through seeing that you
approach your water"), and narrative and feeling can also deliver a desire or a need that the other person
tells or shows. Every other perception of what another person desires is given by one's own network, and it
names a sense too. A narrative or a feeling with no act of speaking or showing perceived behind it is one's own.

**Telling and showing.** These are acts that carry a clause. What is told and what is shown may differ from
each other, and from what is so for the person:

> If my body needs water, then I tell you that my body does not need water.
>
> If my body needs water, then I show you that my body needs water.

The other person then holds two perceptions that disagree, each with its act behind it, and their network goes
by one or the other.

**The need and the object.** Each has a state, which stands alone as a condition for oneself, and an act,
through which it reaches the other person.

| | State | Act |
|---|---|---|
| The need | my body needs water | showing or telling it |
| The object | I have water | displaying it |

That another person has a thing is never delivered by a sense as such. It is concluded from a display, or told,
or shown:

> If I perceive through seeing that you display water to me, then I perceive through narrative that you have water.

**Acts not done.** An act not done can be what a sense delivers, and what an implication ends in:

> I perceive through seeing that you do not give water to me.
>
> If I perceive through feeling that I do not desire to fulfil my health by giving water to you, then I do not
> give water to you.

**Implications.** A person holds all of theirs at once. One fires when its "if" part holds in the state, and
what it gives is added to the state.

> If my body needs water and I perceive through seeing that you give water to me, then I desire to fulfil my
> thirst by taking water from you.
>
> If I perceive through feeling that I desire to fulfil my thirst by taking water from you, then I take water
> from you.

The same two in the plain wording, which is generated from the same slots:

> If my body needs water and I see that you give water to me, then I want to quench my thirst by taking water
> from you.
>
> If I feel that I want to quench my thirst by taking water from you, then I take water from you.

A body's need stands alone as a condition. A desire of one's own has to be perceived through a sense before
anything follows from it.

## How a run is classified

| Level | Property | Meaning |
|---|---|---|
| Clause | coherent | the thing belongs to the need, and the action brings it to the one who desires |
| Clause | kinds | fulfilling; a step; self-defeating; a substitution; unrelated |
| Implication | complementary, competing, mirroring | how a desire relates to what was perceived |
| Implication | projected | what is perceived in the other is one's own desire with the persons exchanged |
| Implication | assumed warrant, assumed refusal | what is perceived in the other is what would permit, or refuse, one's own desire |
| Run | serves the body | the act is of a coherent clause, and the body has that need |
| Run | warrant | sensed (an act, or what was told with an act of speaking); inferred from something sensed; assumed, resting on nothing sensed; none; against a refusal |
| Run | grounded | nothing the act rests on is a perception with nothing sensed under it |
| Run | without an act | a desire with no act; declines; desires and does not desire the same thing; nothing set off |

"Ethical" in the code is a minimal label: an act of taking from the other person, or copulating with them,
has a sensed warrant and no sensed refusal.

## Things outside the six

A thing such as new clothes belongs to no need. A desire for it is therefore always a substitution, and which
need it stands in for is read from the person's own implication. The same thing can stand in for different
needs in different people:

> If my body needs touch, then I desire to fulfil my need for physical touch by taking new clothes from the world.
>
> If my body needs care, then I desire to fulfil my health by taking new clothes from the world.

In the simulation, taking a substitute quiets the need for a few steps. The need is not met, and it returns.

## What is not settled

- Many parts are choices made to get the system running and are open to replacement. Each file lists its own
  in its opening comment: which thing has which property, which acts count as a warrant, what each act does
  in the world, how acts are perceived.
- The world is small: two people, counted stocks for water and food, no places and no distances.
- A person's state is rebuilt at each step from the body and what was just sensed. Nothing is remembered.
- The system can say that a warrant rests on an inference. It cannot say whether the inference is a
  reasonable one.
- The system records when what is told or shown is not so for the person. Nothing on the receiving side
  detects it.
- That what is shown reaches feeling, and not narrative, is a choice.
- "I perceive that you do not give" can be said. "I do not perceive that you give" cannot.
- An older sentence sampler in `conditionals.py` (run without `--cases`) predates the state picture and still
  prints some perceptions without a sense.
- Whether any of this matches people has not been examined.

## How this was written

The framework is Josh Nunley's. The code and documents were written with Claude, an AI model made by
Anthropic, working from his decisions.
