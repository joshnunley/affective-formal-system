# affective-formal-system

A formal system for conversations about bodily needs. Each person has needs they may not have access
to. What they say is generated from those needs through a network of ambiguities. A listener finds the
gaps in the reasoning behind what is said and asks questions. Every conversation ends in a value: the
action that should be taken, or a real conflict over a limited resource.

This is a candidate framework under development. Nothing here has been tested against data.

## Files

| File | Contents |
|---|---|
| [SPEC.md](SPEC.md) | The specification: the decisions the system is built on, the sentence forms, and the choices still open |
| [formal.py](formal.py) | The system in one file. Python standard library only |
| [formal_output.txt](formal_output.txt) | Its output: the open choices and questions, the vocabulary and rules, generated sentences, worked conversations, and the theorem results |

## Running it

```bash
python3 formal.py
```

It takes about half a minute and rewrites `formal_output.txt`.

## The system in brief

- **Needs.** Thirst is built. Nutrition is built so far only as a second thing with counted portions,
  and its own logic still needs to be developed. Grooming still needs to be developed.
- **Sentences.** Written from one person's perspective, with four verbs: desire, perceive, do, intend
  to show. An action brings a thing from a source to someone, or leaves it. Every reason ends in a
  specific need of a specific body.

  > I desire to bring water from Mother to myself, because I do not desire lack of health, which would
  > come to me because my body needs water.

- **Hidden state.** A person's needs reach what they say through arrows between states: when one state
  is the case, it comes to the person as another. The full sentence stays internal. Aloud a person
  says only what is wanted and for whom.
- **Conversations.** A table of named rules. A conversation is a numbered derivation in which every
  line cites the rule that licenses it. A separate checker verifies each line and never reads the
  hidden facts.
- **Value.** The action that should be taken given what has been said, or a conflict when more bodies
  need a thing than there are portions.
- **Soundness.** The value reached from what was said equals the value computed from the hidden facts.
- **False agreement.** People who are all truthful agree on an action that the hidden facts do not
  support, because one of them cannot access their own need.

## Results over every scene

58,952 scenes are enumerated from the schema.

| Check | Result |
|---|---|
| Conversations that terminate in exactly one value | all |
| Derivations accepted by the checker | all; altered copies are rejected |
| Sound, when everyone is truthful | 40,108 of 45,372 |
| Sound, when no state that is the case is also what another comes as | 36,880 of 36,880 |
| Unsound for a listener who takes statements as given | 29,504 of 58,952 |
| False agreement with no one untruthful | 936 scenes |

The rule for what makes a question the right one is a choice that is still open, and it is where every
soundness failure occurs. The open choices and questions are listed at the top of the output.

## How this was written

The framework is Josh Nunley's. The specification, code and documents were written with Claude, an AI
model made by Anthropic, working from his decisions.
