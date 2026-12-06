# Specification of the formal system

Status: a candidate framework under development. Nothing here is tested against data.

Section 2 states the decisions the system is built on. `formal.py` implements this specification, and its
output cites these sections by number.

## 1. What "formal system" means here

1. **Vocabulary.** Finite sets of symbols: persons, things, places, verbs.
2. **Formation rules.** A grammar that generates exactly the well-formed internal sentences, and a
   function that decides whether a given structure is well formed. The grammar is recursive. No
   sentence it generates has parts that contradict each other.
3. **Scenes.** The hidden facts a conversation is about. All scenes are derived from a schema by
   enumeration.
4. **Generation rules.** How each person's internal sentences, and what they say aloud, follow from the
   scene. A person's sentences come from their hidden state passed through their network of ambiguities.
5. **Inference rules.** A table of named rules for conversations. Each rule has premises (what has been
   given so far), a move (a question or a conclusion) and an effect. A conversation is a derivation:
   a numbered sequence of lines, each citing the rule that licenses it and the lines it rests on.
6. **A checker.** A function that takes a finished derivation and verifies every line against the rule
   table. It reads only what has been given in the conversation, never the hidden facts.
7. **A value.** Every finished derivation ends in a value: the action that should be taken, or a real
   conflict over a limited resource.
8. **Theorems, checked by enumeration.** Each is stated as a definition and a claim, then verified over
   every scene.

## 2. Decisions

D1. The bodily needs considered so far are thirst; nutrition; and grooming, which includes elimination
and extends to oneself and one's habitation. Health stands above them. There are four decision
references, which say who decides: myself, someone close, an authority, and the collective. Decision
references can be mixed with one another.

D2. First form of the sentence: {decision reference} desires me to drink water, thus I will drink water,
because I do not desire lack of health, which will come to me for a reason imposed by {decision
reference}. The other side has the same form with another person in place of me.

D3. There may be one decision reference for what I do and another for what I display. Acting to fulfil a
need and pretending to act to fulfil a need are not mixed. To whom something is shown is part of the form.

D4. The reason for doing can be imposed by any of the decision references.

D5. Wording. Sentences are efficient and are not symbolic. Health is kept in every sentence. Clear words
such as "because" are used. The form is strict and generative, and is meant to be recursive.

D6. Grounding. Every reason is grounded at some point in a reason imposed by a body: my body, or
another's. Water is an abundant resource with no desires, and is a single thing that fulfils a single need.

D7. The construction should be comprehensive, and every sentence it generates should be reasonable.

D8. Everything is an action toward objects or people relevant to a need. An action has a source.

D9. A reason states a specific need of a specific body: "my body needs water".

D10. Water is not assumed to come from the world. It is only the thing most likely to be abundant. A
source can be another person. Desiring something from another agent, that agent's desire for me, and
consent or the lack of it come out of the same components.

D11. Another person is always a decision-making body. Showing belongs with intention: I did {x}, and I
intended to show {y}, which may be x. Sentences are written from a single person's perspective and
distinguish what that person perceives from what they desire.

D12. A third party, formal reductions, and queries based on what a reduction would be missing are to be
considered.

D13. A conversation resolves either in something that looks like disambiguation or in a limited resource
actually in conflict.

D14. The value of a conversation is the action that should be taken, given what has been given, in the
way a sentence in logic has a truth value. Soundness: the value reached from what is given in the
conversation equals the value computed from the hidden facts.

D15. False agreement. A person can have an internal state they cannot access, because their own
perception of it is ambiguous. Another person can reach it with the right questions. False agreement can
arise with no one being untruthful.

D16. Names are substituted where the kind of decision-making body would be universally inferred. "The
group" is used for the collective. "They" is used for a person referred to.

D17. There are valid chains of reasoning and chains that have gaps. An ideal listener finds the gaps and
asks questions.

D18. Authority. An authority perceives the needs of the collective and acts as a feedback loop. In one
form it does not make others aware of the state of the collective and only enforces decisions. In another
it mostly makes others aware, so that they act on their own perception of the collective, drawing on
several sources. There can be mixes of the two.

D19. The system operates as an automated generative formal system.

D20. Scope by need. Thirst is built. Nutrition is built so far only as a second thing with counted
portions, and its own logic still needs to be developed. Grooming still needs to be developed, and no
sentences are built for it.

D21. Hidden state. Each person has a hidden internal state and a network of ambiguities, and their
sentences are generated from these. The full internal sentence is not spoken aloud.

D22. A plain question about a need does not reach it. Until a need is properly disambiguated, the person
answers with the ambiguous one.

## 3. Forms

Names: Ana, Mother (someone close), the Elder (authority), the group (the collective), the world (a source
with no desires).

Internal sentences, from one person's perspective, with four verbs: desire, perceive, do, intend to show.

    I desire to bring water from the world to myself, because I do not desire lack of health, which would
    come to me because my body needs water.

    I desire to bring water from Mother to myself, because I do not desire lack of health, which would
    come to me because my body needs water.

    I perceive that Mother desires me to leave water with Mother, away from myself, because I perceive that
    they do not desire lack of health, which would come to Mother because Mother's body needs water.

    I bring water from Mother to myself, because I do not desire lack of health, which would come to me
    because my body needs water.

    I leave water with Mother, away from myself, because I do not desire lack of health, which would come
    to me because my body needs food from Mother.

    I intend to show Mother that I leave water with Mother, away from myself.

    I perceive that Ana brings water from me to themselves.

    I desire to bring food or water from Mother to myself, because I do not desire lack of health, which
    would come to me because I perceive that my body needs food or water. I cannot tell which.

An action brings a thing from a source to someone, or leaves it where it is. A reason states a specific
need of a specific body. The fifth sentence is dependence: acting against one's own desire because one's
body needs something that comes from the person who desires otherwise.

Values:

    the water should go to Ana
    the water should stay with Mother
    CONFLICT: no single should. The bodies of Ana and Mother both need water

Six conditions for a valid chain: a desire has a bodily need under it; the speaker's own need is felt
clearly and not only perceived; everyone with a stake has spoken for themselves; what is said of another
is confirmed by them and not only perceived; opposed claims give no single should; the conclusion is what
follows from the claims. Gaps, each with its question:

    GAP: Mother has a stake and does not appear.
       To Mother: do you desire that Ana brings water from Mother to themselves?
    GAP: what is said of Mother is perceived, not confirmed.
       To Mother: Ana perceives that you desire them to leave water with you, away from themselves. Is that so?
    GAP: a desire with no bodily need under it.
       To Ana: what does your body need, that you desire this?
    GAP: the speaker acts out of dependence on Mother for food.

A third party is a person who is neither the source nor the one the thing goes to, and who holds
perceptions about the others.

## 4. Excluded

- Inferring a need from what has or has not come to a body.
- Finding a need by bringing things and seeing whether the wanting stops.
- Asking the same question several times until the answer settles.
- A special ending for "a different need".
- A table of each person's stance toward a movement.

## 4b. Also part of the system

- **Short spoken wording.** Aloud a person names what is wanted and for whom, and leaves the reason out.
  The full sentence with "because" stays internal.

      I want some food.
      Mother should have some food.
      I want something. Some food or some water.
      Someone should have some food or some water.
      I'm fine.

- **An ambiguity is removed once it is named.** When a need has been found and named, that arrow leaves
  the person's network. The next time their body needs that thing, they say the right thing.
- **Counted portions.** A source holds a counted number of portions of a thing. A real conflict is more
  bodies needing a thing than there are portions. When there is enough, everyone who needs it is served.
  The world holds as much as anyone needs. A person or the group holds a count.

      So I should bring food from Mother to myself. There is enough for all who need it.
      So there is no single should. More bodies need food than there are portions.

## 5. Choices the decisions do not settle

These were chosen for the system to run. They are open to replacement. `formal.py` prints them, with
further choices made in building it, at the top of its output.

A1. Withdrawn. What is said aloud is settled by section 4b.

A2. The right question. An ambiguity is a pair of states, one of which comes to the person as the other.
A question about only one state gets the ambiguous answer. The right question names both states of one
pair and asks whether the first comes to the person as the second. Asked that, the person can tell them
apart, the need behind it is named, and that arrow leaves their network. The listener works back one pair
at a time until no pair remains behind what the person says. A need counts as properly disambiguated when
every such question about it has been answered no.

A3. The network. A person's ambiguities are arrows between states. A state is (whose body, which thing).
An arrow from A to B means that when A is the case it comes to the person as B. Two arrows out of one
state mean the person cannot tell which. An arrow may change the thing, the person, or both.

A4. Withdrawn. Limited resources are settled by section 4b.

A5. Recursion. The grammar is recursive through perception: a perceived clause contains another person's
clause, to any depth. Enumeration takes a depth bound.

A6. Untruthfulness. A person is untruthful when what they intend to show differs from what they did or
desire (D11). No other kind is modelled.
