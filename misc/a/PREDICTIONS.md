# Predictions, written 2026-12-04 before any transcript was fetched

## Measure

For each speaker, in guest speech only:

- hits per pole for each of the nine pairs, using `scripts/lexicon.py` as written
- share of pair 9 = pair 9 hits / hits across all nine pairs
- rate of pair 9 = pair 9 hits per 10,000 guest words
- the same two numbers for the positive pole of pair 9 alone
- a second variant of pair 9 that adds insight, surprise, mystery and deep, reported beside the main one

Added at Josh's request, still before any transcript was fetched. The main measure is the whole distribution, with pair 9 as one part of it:

- the share of each of the nine pairs among all nine-pair hits, per speaker
- the centre of mass of that distribution on the 1-to-9 order (mean pair number weighted by hits)
- the same for the first poles alone and the second poles alone

## Josh's prediction

Among recognised mathematicians, higher peer esteem goes with a larger share of pair 9.
Terence Tao uses pair 9 language a surprising amount compared with other mathematicians.

## Claude's prediction

Tao sits at the restrained end. His pair 9 rate is at or below the middle of the speakers in the same format.

## Alternative stated ahead of time

Pair 9 rises with how general the audience is, whatever the speaker's standing.

## What the pilot can and cannot show

It can show where Tao falls among a handful of speakers in one or two interview formats.
It cannot test the esteem claim. That needs many speakers and a measure of esteem set apart from public fame.

## Exploratory: entropy and disambiguation (added 2026-12-04, after the first pilot counts were seen)

Josh's idea: mathematicians may be ordered on two things, the entropy of their evaluative language across the pairs and how disambiguated it is. "Good" and "bad" are the most mixed and basic words.

Measures, written before computing:

- evaluative tokens = guest tokens whose word was marked evaluative at confidence 2 or 3 by the blind marker, or placed in the same pair by both blind sorters
- specific tokens = those whose word both sorters placed in the same pair
- disambiguation = specific tokens / evaluative tokens
- basic share = tokens of good, bad, better, best, worse, worst, great, nice / evaluative tokens
- evenness = entropy of the specific tokens across the nine pairs, divided by log 9, on 50 resampled tokens
- "deep" followed by learning, neural, network(s), mind is not counted

No prediction about who ranks where was written by either of us. This is a look at the shape, on the same small sample as before, and several measures have now been tried on it.

## Directed graph of moves between pairs (added 2026-12-04, written before computing)

Tokens: words both blind sorters placed in the same pair. A move is one such token followed by the next inside the same answer (consecutive paragraphs by one speaker are one answer). Moves are pooled over all guests for the theory tests.

Null: the order of each speaker's tokens is shuffled, keeping the speaker's totals per pair and the answer lengths.

Tests, with what counts as support:

1. Stickiness. Share of moves that stay in the same pair, against the null.
2. Order. Mean distance of moves that change pair, with distance taken on Josh's 1-to-9 order. Support: the order ranks in the best 5% of all 362,880 orderings of the nine pairs. Josh has since said nearness on the sensed order may be the wrong measure, so this is reported as a check and the orderings the data prefer are listed beside it. Repeated with pairs 8 and 9 merged.
3. Hub. For each pair, moves that change pair and touch it, against the null. Support for v5: pair 6 has the highest ratio and it is above 1.
4. Direction. Moves up the order against moves down; moves from second pole to first pole against the reverse.
5. Per speaker, for those with at least 100 moves: share of moves that change pair, against that speaker's null.

## Search for nine axes in an embedding space (added 2026-12-04, written before computing)

Josh's design: take a general embedding model, search over sets of nine word pairs, and find the set whose linear sums best explain the evaluative and state words.

- Words: every vocabulary word embedded bare and in two frames, averaged, then centred on the mean of the whole vocabulary.
- Targets: words marked evaluative (confidence 2 or 3) or placed in a pair by both sorters. Split at random into a search half and a held-out half.
- An axis is the difference between two word vectors. A set of nine axes is scored by the share of the targets' variance it reconstructs by least squares (R squared), reported on the held-out half.
- Compared: Josh's nine pairs by their names; Josh's nine pairs as centroids of the sorters' firm words; 500 random sets of nine pairs; the best set found by greedy search with swap refinement on the search half; nine single words found the same way; and the first nine principal components as the upper bound.
- Reference sets with their own random baselines: Osgood's three (good-bad, strong-weak, active-passive) and Plutchik's four pairs.

What counts as support for the nine: their held-out R squared is above the 95th percentile of random sets of nine pairs. What would count strongly: the searched set resembles them. What counts against: they sit inside the random range.

No prediction of the outcome was recorded by either of us.

## Information bottleneck with a masked language model (added 2026-12-04, written before computing)

- Slots: every guest occurrence of a target word (evaluative at confidence 2 or 3, or placed in a pair by both sorters), masked inside about 60 words of its own context.
- Y: the model's probabilities for the slot over the target words that are single tokens in the model, with the masked word itself removed, renormalised. The share of probability the model gives to Y at all is kept as the slot's "evaluativeness".
- Each word type W gets p(Y | W), the average over its slots. Occurrences are split odd/even: searches use the odd half, scores are on the even half.
- A labelling T of the words is scored by I(T; Y) in bits, as a share of I(W; Y).
- Compared, on the words both sorters placed with the same pair and pole and that have at least 4 slots: Josh's 18 labels (pair and pole); his 9 labels (pair only); favourable/unfavourable alone; 2,000 random relabellings with the same label sizes; the best labelling of the same size found by agglomerative merging on the odd half; and the curve over the number of labels.
- Exemplars: the 18 single words chosen greedily so that every slot has a highly ranked exemplar, compared with Josh's pole names.

Support for the nine: I(T; Y) above the 95th percentile of random relabellings (expected, since the sorters grouped by meaning) AND close to the best found labelling of the same size. Against: far below the best found labelling, or no gain from pair labels beyond favourable/unfavourable.

## Speakers

Chosen by format availability (same host, speaker-labelled transcript), before reading any transcript text.
The list of speakers is recorded in `SPEAKERS.md` at the moment it is fixed.

## CaSiNo negotiation dataset, written 2026-12-05 before any counting

Data: 1,030 written negotiations (Chawla et al. 2021). Two people divide 3 packages each of food, water
and firewood. Each has a private priority order (High, Medium, Low) with a reason for each, and rates
satisfaction afterwards. 396 dialogues carry strategy labels per utterance, including `elicit-pref`
(asking what the other needs) and `self-need` / `other-need` (stating a need with its reason).
Only the file structure and one dialogue had been looked at when this was written.

What this can and cannot test. Priorities here are known to the person who holds them. Nothing in the
data is a need hidden from its owner, so ambiguity networks and the right question are not tested.
What is tested is the frame: a hidden need, what is said, a "should" computed from each, and whether
asking for the need under a request moves the outcome toward the hidden "should".

Mapping, fixed in advance.
- Hidden need: each person's High item.
- No real conflict: the two High items differ. The hidden "should": each person gets all 3 of their High item.
- Real conflict: the two High items are the same. More is needed than there are packages.
- Match score, for no-conflict dialogues with a deal: (packages of own High item received, summed over both) / 6.
- False agreement: a deal in a no-conflict dialogue with match score 4/6 or lower.
- Satisfaction: the five-point rating as 1 to 5, averaged over the two people.
- Asking: at least one utterance labelled `elicit-pref` (labelled subset only).

Predictions.
- P1. In no-conflict dialogues, the match score is higher when someone asks.
- P2. In no-conflict dialogues, satisfaction rises with the match score.
- P3. Asking raises satisfaction and joint points more in no-conflict dialogues than in real-conflict ones.
  In a real conflict asking cannot produce a single should.
- P4. False agreement is less frequent when someone asks.
- P5. Real-conflict dialogues have lower satisfaction than no-conflict ones.

What would count against: no difference, or a difference in the other direction, on P1, P3 or P4.
P2 and P5 are close to what the task's point scheme already implies and are weak tests.
Known beforehand: the dataset's authors reported that cooperative strategies go with higher satisfaction.
P1 and P4 overlap with that. P3 is the prediction specific to this framework.

## Content test of "each need has its own logic", written 2026-12-05 before any scoring

Idea. Logically identical conditional problems are given content from thirst, nutrition, grooming and
the sexual need, plus an abstract control. A language model scores whether each inference follows.
If each need supports its own logic, the pattern of accepted inferences should differ by need.

Material. For each need, 12 rules "If A, then B" in two families of 6:
family 1, state to action ("If Mara is thirsty, then Mara drinks water");
family 2, action to met ("If Mara drinks water, then Mara's thirst ends").
For each rule, four inferences: modus ponens (A, so B), modus tollens (not B, so not A),
affirming the consequent (B, so A), denying the antecedent (not A, so not B).
Score: the model's preference for "Yes" over "No" to "Does it follow that ...?".
Model: a small pretrained model run locally (Qwen2.5-1.5B). No training.

Predictions.
- H1. The four-number profiles separate by need: a rule left out is assigned to its own need from the
  other rules' profiles more often than under shuffled labels.
- H2. Family 1, modus ponens ("has the need, so acts on it") is accepted in the order
  thirst > nutrition > grooming > sexual. Reason: acting on the need depends on more besides one's
  own state as one moves along.
- H3. Family 2, affirming the consequent ("the need is met, so that action happened") is accepted most
  for thirst. Reason: one thing meets it.

Limits known in advance.
- Separation by need could come from the words and not from a logic. Several wordings per need are
  used, but this cannot be ruled out with this design. H1 alone is therefore weak. H2 and H3 are
  directional and are the informative ones.
- The feature summaries behind H2 and H3 are Claude's reading of Josh's statements, not his wording.
- One small model. A result here is about text the model learned from, not directly about people.
What would count against: H1 at chance; H2 with no order or another order; H3 with thirst not highest.

## Negation test, written 2026-12-05 before any scoring

Josh's statement: in hunger logic "hungry" and "not hungry" can both be true, because there are
different kinds of hunger; in thirst logic this may not hold. He expects the same feature in grooming
and the sexual need, which add something further.
Test: for each need, the model is asked whether a state and its negation can hold together, in two
wordings. Same states and negations as family 1 of the content test. Same model.
Prediction: the preference for "Yes" is higher for nutrition, grooming and sexual than for thirst.
Thirst is near the abstract control.
Against: thirst not lowest of the four needs, or no difference.
Limit: the model reasons poorly and the score may follow how common such phrases are in text.
