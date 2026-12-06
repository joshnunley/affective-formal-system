#!/usr/bin/env python3
"""formal.py -- one formal system, built from SPEC.md in this folder.

Status: a candidate framework under development. Nothing here is tested against data.

Layout of this file
  0  the numbered choices (SPEC section 5, and those added here)
  1  vocabulary
  2  wording (how structures are written out)
  3  formation rules: the grammar of internal sentences, and the decision function
  4  scenes: the schema and its enumeration
  5  generation rules: the persons' side (the only code that reads hidden facts)
  6  the rule table for conversations
  7  the listener (builds derivations) and the listener who takes statements as given
  8  the checker (verifies a finished derivation against the rule table)
  9  the value computed from the hidden facts
  10 theorems, checked over every scene
  11 output

Run:  python3 formal.py      (also writes formal_output.txt beside this file)
"""
import itertools
import os
import sys
from collections import namedtuple, OrderedDict

# =====================================================================================
# 0. NUMBERED CHOICES
# =====================================================================================
CHOICES = [
    ("A1", "Withdrawn. What is said aloud is settled by section 4b: the short spoken wording."),
    ("A2", "The right question. D15 and D22 say a hidden need is reached with the right questions, and that "
           "until it is properly disambiguated the person answers with the ambiguous need. The decisions do "
           "not say what makes a question the right one. Choice: an ambiguity is a pair of states, one of which comes to the person as the "
           "other. A question about only one state gets the ambiguous answer. The right question names both "
           "states of one pair and asks whether the first comes to the person as the second. Asked that, the "
           "person can tell them apart, the need behind it is named, and that arrow leaves their network "
           "(section 4b). The listener works back one pair at a time until no pair remains behind what the "
           "person says. A need counts as properly disambiguated when every such question about it has been "
           "answered no."),
    ("A3", "The network. A person's ambiguities are arrows between states. A state is (whose body, which "
           "thing). An arrow from A to B means that when A is the case it comes to the person as B. Two "
           "arrows out of one state mean the person cannot tell which. An arrow may change the thing, the "
           "person, or both."),
    ("A4", "Withdrawn. Limited resources are settled by section 4b: counted portions."),
    ("A5", "Recursion. The grammar is recursive through perception: a perceived clause contains another "
           "person's clause, to any depth. Enumeration takes a depth bound."),
    ("A6", "Untruthfulness. A person is untruthful when what they intend to show differs from what they did "
           "or desire (D11). No other kind is modelled."),
    # ---- added in this file; not Josh's decisions ----
    ("A7", "The listener. The gaps in section 3 are addressed to Ana and to Mother by someone who is neither. "
           "Choice: the listener is a role outside the scene. It has no body, no needs and no network."),
    ("A8", "Who speaks at the start. Section 4b gives the wording but not who speaks. Choice: each person to "
           "whom something comes as a need says so at the start, in the short wording. A person with nothing "
           "to say is silent until asked. The five wordings are extended only by putting another name, "
           "another thing, or one thing in place of two: 'The group should have some water.', 'Mother should "
           "have some food or some water.', 'Someone should have some food.'. 'Someone' is said when two "
           "arrows out of one state end at two different bodies."),
    ("A9", "Questions and answers. The questions in section 3 had no worded answers. Choice: to 'Is "
            "that so?', to the right question and to the stake question ('do you desire that Ana "
            "brings water from Mother to themselves?') the answer is 'Yes.' or 'No.'. To 'what does "
            "your body need, that you desire this?' the answer is the need clause of the person's own "
            "internal sentence, 'My body needs food.' (D9). The section 3 questions name actions and "
            "a source; the listener makes them from what is in the open (A11), so that the confirming "
            "question quotes the clause the speaker holds: 'P perceives that you desire R to leave "
            "the thing with you', R being the one a thing would go to, or 'the Elder desires R to "
            "leave the thing with you' when the Elder is enforcing. When several persons have said "
            "the same thing of someone, the confirming question is put once, names the first of them, "
            "and rests on all of their sentences. The stake gap is found when the source has not "
            "spoken for themselves about the thing: has not said they want it and has not been asked "
            "whether they desire it left or brought. Its line keeps the section 3 wording 'does not "
            "appear' when the source has no line yet, and otherwise reads 'has not spoken for "
            "themselves about the water'."),
    ("A10", "Wording of the right question (A2 gives its content, not its words). Choice: 'To Ana: "
            "when your body needs water, does it come to you directly as your body needing food?'. "
            "'Directly' means by one arrow; a chain of two arrows is found by two questions. For each "
            "state a person has given, the listener asks this for every other state of the bodies in "
            "the conversation (everyone present, and the source if it has a body). The person answers "
            "yes when the arrow is in their network and the first state is the case for them, or is "
            "how something that is the case comes to them. A sentence with 'or', 'something' or "
            "'someone' names possibilities; a state named only as a possibility counts once a yes "
            "answer reaches it."),
    ("A11", "What is in the open. The short wording does not name a source or an action, and the "
            "questions and the conclusion need them. Choice: these are not hidden and stand as the "
            "first line of every derivation: who is present; where the things are and how many "
            "portions the source holds; who a thing would go to; and whether the Elder is enforcing "
            "or informing. Worded 'Ana and Mother are present. Mother holds 1 portion of water and 1 "
            "portion of food. A thing would go from Mother to Ana.' Needs, networks, who perceives "
            "whom, dependence and what a person intends to show are hidden."),
    ("A12", "What an untruthful person says (A6 defines untruthfulness by 'intend to show'; section "
            "4b gives speech). Choice: only the one who would bring the thing can be untruthful. They "
            "intend to show bringing a thing their body does not need, say 'I want some' of that "
            "thing, and answer every question as that showing requires. In such scenes Ana's network "
            "is empty and there is no dependence. She perceives the source's body only when the Elder "
            "is informing (A15), and what she perceives is then not said."),
    ("A13", "The value when more than one line is needed. With counted portions several bodies can be served, "
            "and two bodies can need different things. Choice: the value is one resolution covering every "
            "thing some body is found to need. Section 3 and section 4b each word the conclusion; both "
            "wordings are printed, section 3 first. The 4b sentence 'So I should bring ...' is written from "
            "the perspective of the one the thing goes to and is marked with their name. When the thing only "
            "stays with the source, 'There is enough for all who need it.' stands without it."),
    ("A14", "Who perceives whom. Choice: a person has their own body's needs. Beyond that, by scene: Ana may "
            "perceive the source's body; the Elder perceives the group's body (D18); a third party perceives "
            "Ana's body and the source's body; the one shown a doing perceives that doing. Everything "
            "perceived passes through the perceiver's own network."),
    ("A15", "The Elder (D18). Choice: enforcing, the Elder's internal sentence is a desire that Ana leaves "
            "the thing with the group, grounded in the group's need as the Elder perceives it, and Ana does "
            "not perceive the group. Informing, the Elder's internal sentence is a perception of the group's "
            "desire, and Ana perceives the group's body herself. In the short wording both are said as 'The "
            "group should have some water.' The group speaks as one person ('I'), and its need is worded "
            "'the group's body needs water'."),
    ("A16", "Dependence (section 3, fifth sentence). Choice: a scene may hold the fact that Ana's "
            "body needs one thing from the source. Ana then leaves a different thing she desires when "
            "she perceives that the source desires her to leave it, and only when she has exactly one "
            "desire of her own, for one thing, felt clearly. Her internal sentence for what she does "
            "carries that reason, and its need clause is part of her answer to 'what does your body "
            "need'. The gap line has no question and does not change the value. The need 'from the "
            "source' is a standing fact beside the states: it is not passed through the network, the "
            "listener does not ask the right question about it, and neither value counts it among the "
            "bodies needing a thing."),
    ("A17", "Doing and showing. Choice: a person does what they desire (D2, 'thus I will') when the need "
            "under it is felt clearly, except under dependence. A person who cannot tell which has no doing. "
            "A truthful person intends to show the source what they do. These sentences are internal; "
            "section 4b speech names only what is wanted and for whom."),
    ("A18", "Details of the grammar. A perceived desire one level down carries the perceived reason, as in "
            "section 3. A perceived doing, and any clause more than one level down, carries no reason. When "
            "two arrows end at two bodies, the person's own part is worded 'because I perceive that my body "
            "needs food' (needed, but not felt clearly)."),
    ("A19", "Bounds of the scene schema, chosen to keep the enumeration finite. One person who would "
            "bring the thing (Ana). The source is the world, Mother or the group. A person or the "
            "group holds 1 or 2 portions, the same count for each thing. Only the bodies of Ana and "
            "the source have needs; each needs nothing, water, food, or both; some body needs "
            "something. A network is empty, one arrow, a chain of two arrows, or two arrows out of "
            "one state (one of them may point back to the state itself). At most one person per scene "
            "has a network that is not empty. Beside Ana and the source a scene has at most one of: "
            "the Elder enforcing, the Elder informing, a third party (Mother). Dependence, and Ana "
            "perceiving the source as a choice of the scene, are enumerated only without such a "
            "person; when the Elder is informing Ana always perceives the group (A15). No scene is "
            "left out because the right question fails in it; where it fails is reported under T6."),
    ("A20", "The next time. Section 4b asks what the person says the next time. Choice: the same hidden "
            "facts, passed through the network as it stands after the conversation."),
    ("A21", "The listener who takes statements as given (SPEC section 1 asks for a count of where it is "
            "unsound, and does not define it). Choice: it takes each short sentence said at the start as the "
            "need it names, asks nothing, and counts bodies against portions. A sentence that names two "
            "things or 'someone' gives it no single need; it then has no value, and that is counted as "
            "unsound."),
]

QUESTIONS = [
    "Who asks. D15 has the hidden state reached 'by mother with the right questions'. Here the questions "
    "are put by a listener outside the scene (A7), and Mother only answers. Should the questioner be "
    "Mother, or an outside listener?",
    "What enforcing by the Elder should change (D18). Here the Elder enforcing and the Elder informing "
    "say the same short sentence. They differ in the Elder's internal sentence (a desire, or a perception) "
    "and in whether Ana perceives the group herself. Of the {pairs} pairs of scenes that differ only in "
    "this, the value differs in {pairs_differ}: under informing Ana perceives the group, so an arrow of "
    "hers that starts from the group's need can be in use. In the confirming question for the Elder "
    "enforcing (conversation 5.11) the line keeps the section 3 heading 'is perceived, not confirmed' "
    "while it quotes a desire of the Elder's. Mixes of the two ways are not modelled.",
    "Whether a third party's perceptions, and the answers to the confirming question and the stake "
    "question, should ever bear on the value. Here none of them does: the value rests only on needs of a "
    "person's own body, found through the right questions.",
    "Whether a person does the thing before the should is reached. Here Ana's internal 'I bring ...' is "
    "generated from her desire, and stands even when the value is a conflict or 'should stay'.",
    "Whether a need that arises from dependence ('my body needs food from Mother') counts in the value. "
    "Here neither the value from what is given nor the value from the hidden facts counts it.",
    "What should happen when someone is untruthful. Here the conversation ends in a value that differs "
    "from the value from the hidden facts in every such scene, sometimes a conflict that is not real. And "
    "should only Ana be able to be untruthful, as here?",
    "Not yet modelled: the decision references of D1 (myself first; references can be mixed), the reason "
    "for doing imposed by any decision reference (D4), and a decision reference for what is displayed (D3).",
    "Whether the group speaks as 'I' and has 'the group's body', as here.",
    "Where the right-question method fails (theorem T6). When a state that is the case for a person is "
    "also what another state that is the case comes to them as, the yes-or-no right question of A2 cannot "
    "carry both, and the need that was really there may not be found. Of the {overlapping} truthful "
    "scenes where this happens, {unsound} are not sound. Conversations 5.16 and 5.17 show it; the table "
    "under T6 counts it. A2 was not altered. What should the person be able to answer there?",
]

# =====================================================================================
# 1. VOCABULARY
# =====================================================================================
PERSONS = ("Ana", "Mother", "the Elder", "the group")
PERSON_NOTES = OrderedDict([
    ("Ana", "a person"), ("Mother", "someone close"),
    ("the Elder", "authority"), ("the group", "the collective"),
])
WORLD = "the world"                      # a source with no desires
PLACES = PERSONS + (WORLD,)              # where a thing can be: with a person, with the group, with the world
THINGS = ("water", "food")
PAIR_ORDER = ("food", "water")           # order of words when two things are named (section 3)
THINGSETS = (("water",), ("food",), ("food", "water"))
VERBS = ("desire", "perceive", "do", "intend to show")
ACTION_VERBS = ("bring", "leave")        # an action brings a thing from a source to someone, or leaves it
NEED_TABLE = (                           # D1, D20: nutrition and grooming still need to be developed
    ("thirst", "water", "built"),
    ("nutrition", "food", "built as a second thing; its own logic still to be developed"),
    ("grooming", None, "still to be developed, no sentences built"),
)
REGION_ABOVE = "health"
AUTHORITY = "the Elder"
COLLECTIVE = "the group"
RECEIVER = "Ana"                         # scene schema: the one who would bring the thing
LISTENER = "the listener"
SOMEONE = "someone"


# Constructors for the structures (plain tuples, so they can be compared and enumerated).
def bring(ts, place, who): return ("bring", ts, place, who)
def leave(ts, place, who): return ("leave", ts, place, who)
def desire(d, x, action): return ("desire", d, x, action)
def do(x, action): return ("do", x, action)
def show(p, q, action): return ("show", p, q, action)
def perceive(p, clause): return ("perceive", p, clause)
def need(body, ts, perceived=False, frm=None): return ("need", body, ts, perceived, frm)
def reason(holder, n): return ("reason", holder, n)
def sent(p, clause, r=None): return ("sentence", p, clause, r)


# =====================================================================================
# 2. WORDING
# =====================================================================================
def _subj(x, me, you): return "I" if x == me else "you" if x == you else x
def _obj(x, me, you, them=None): return "me" if x == me else "you" if x == you else "them" if x == them else x
def _self(x, me, you): return "myself" if x == me else "yourself" if x == you else "themselves"
def _s(x, me, you): return "" if x in (me, you) else "s"
def _body(x, me, you=None): return "my body" if x == me else "your body" if x == you else x + "'s body"
def _things(ts): return " or ".join(ts)
def _cap(t): return t[0].upper() + t[1:]


def action_text(a, ending, me=None, you=None, them=None):
    kind, ts, place, who = a
    if kind == "bring":
        return "bring%s %s from %s to %s" % (ending, _things(ts), _obj(place, me, you, them), _self(who, me, you))
    return "leave%s %s with %s, away from %s" % (ending, _things(ts), _obj(place, me, you, them), _self(who, me, you))


def clause_text(c, me=None, you=None, them=None):
    kind = c[0]
    if kind == "desire":
        _, d, x, a = c
        head = "%s desire%s" % (_subj(d, me, you), _s(d, me, you))
        if x == d:
            return "%s to %s" % (head, action_text(a, "", me, you, them))
        return "%s %s to %s" % (head, _obj(x, me, you, them), action_text(a, "", me, you, them))
    if kind == "do":
        _, x, a = c
        return "%s %s" % (_subj(x, me, you), action_text(a, _s(x, me, you), me, you, them))
    if kind == "show":
        _, p, q, a = c
        return "%s intend%s to show %s that %s" % (_subj(p, me, you), _s(p, me, you), _obj(q, me, you, them),
                                                   clause_text(do(p, a), me, you, them))
    _, p, inner = c
    return "%s perceive%s that %s" % (_subj(p, me, you), _s(p, me, you), clause_text(inner, me, you, them))


def need_text(n, me):
    _, body, ts, perceived, frm = n
    t = "%s needs %s" % (_body(body, me), _things(ts))
    if frm:
        t += " from %s" % _obj(frm, me, None)
    if perceived:
        t = "I perceive that " + t
    if len(ts) == 2:
        t += ". I cannot tell which"
    return t


def reason_text(r, me):
    _, holder, n = r
    head = ("because I do not desire lack of health" if holder == me
            else "because I perceive that they do not desire lack of health")
    return "%s, which would come to %s because %s" % (head, _obj(n[1], me, None), need_text(n, me))


def sentence_text(s):
    _, p, clause, r = s
    t = clause_text(clause, me=p)
    if r is not None:
        t += ", " + reason_text(r, p)
    return t + "."


def spoken_text(st, speaker):
    """Section 4b: aloud a person names what is wanted and for whom."""
    if st[0] == "fine":
        return "I'm fine."
    _, who, ts = st
    some = " or ".join("some " + t for t in ts)
    if who == speaker:
        if len(ts) == 1:
            return "I want %s." % some
        return "I want something. %s." % _cap(some)
    if who == SOMEONE:
        return "Someone should have %s." % some
    return "%s should have %s." % (_cap(who), some)


def present_text(people):
    if len(people) == 1:
        return "%s is present." % _cap(people[0])
    return "%s and %s are present." % (_cap(", ".join(people[:-1])), people[-1])


def held_text(content):
    place, portions = content
    if portions is None:
        return "%s holds as much as anyone needs." % _cap(place)
    word = "portion" if portions == 1 else "portions"
    return "%s holds %d %s of water and %d %s of food." % (_cap(place), portions, word, portions, word)


def value_text(items):
    """Section 3 wording first, then section 4b wording."""
    first, second, enough = [], [], False
    for it in items:
        if it[0] == "go":
            _, t, b, s = it
            first.append("the %s should go to %s" % (t, b))
            second.append("%s: So I should bring %s from %s to myself." % (b, t, s))
            enough = True
        elif it[0] == "stay":
            _, t, s = it
            first.append("the %s should stay with %s" % (t, s))
            enough = True
        else:
            _, t, bodies, s = it
            word = "both" if len(bodies) == 2 else "all"
            first.append("CONFLICT: no single should. The bodies of %s %s need %s" % (" and ".join(bodies), word, t))
            second.append("So there is no single should. More bodies need %s than there are portions." % t)
    if enough:
        second.append("There is enough for all who need it.")
    return "\n".join(first + second)


# =====================================================================================
# 3. FORMATION RULES
# =====================================================================================
# 3a. The grammar, as data. Each base form has slots, the classes the slots range over, pairs of slots
#     that must differ, the clause, the need that stands in the reason, and when that need is worded as
#     perceived ("I perceive that ... needs ...").
SLOT_CLASSES = {
    "person": PERSONS, "place": PLACES, "things": THINGSETS,
    "thing": tuple((t,) for t in THINGS),
    "authority": (AUTHORITY,), "collective": (COLLECTIVE,),
}
BASE_FORMS = (
    dict(name="F1 desire to bring",
         reads="P desires to bring T from S to P, because P does not desire lack of health, "
               "which would come to P because P's body needs T",
         slots=(("P", "person"), ("S", "place"), ("T", "things")), distinct=(("P", "S"),),
         clause=("desire", "P", "P", ("bring", "T", "S", "P")), need=("P", "T", None), perceived="own"),
    dict(name="F2 desire that another leaves",
         reads="P desires X to leave T with P, away from X, because P does not desire lack of health, "
               "which would come to P because P's body needs T",
         slots=(("P", "person"), ("X", "person"), ("T", "things")), distinct=(("P", "X"),),
         clause=("desire", "P", "X", ("leave", "T", "P", "X")), need=("P", "T", None), perceived="own"),
    dict(name="F3 the authority's desire that another leaves a thing with the collective",
         reads="P desires X to leave T with G, away from X, because P does not desire lack of health, "
               "which would come to G because P perceives that G's body needs T",
         slots=(("P", "authority"), ("G", "collective"), ("X", "person"), ("T", "things")),
         distinct=(("P", "X"), ("G", "X")),
         clause=("desire", "P", "X", ("leave", "T", "G", "X")), need=("G", "T", None), perceived="always"),
    dict(name="F4 doing: bring",
         reads="P brings T from S to P, because P does not desire lack of health, "
               "which would come to P because P's body needs T",
         slots=(("P", "person"), ("S", "place"), ("T", "thing")), distinct=(("P", "S"),),
         clause=("do", "P", ("bring", "T", "S", "P")), need=("P", "T", None), perceived="never"),
    dict(name="F5 doing: leave, out of dependence",
         reads="P leaves T with S, away from P, because P does not desire lack of health, "
               "which would come to P because P's body needs U from S",
         slots=(("P", "person"), ("S", "person"), ("T", "thing"), ("U", "thing")),
         distinct=(("P", "S"), ("T", "U")),
         clause=("do", "P", ("leave", "T", "S", "P")), need=("P", "U", "S"), perceived="never"),
)
DERIVED_FORMS = (
    dict(name="F6 intend to show", kind="show", actions_of=("F4", "F5"),
         reads="P intends to show Q that P [the action of an F4 or F5 doing of P]. Q is a person other "
               "than P. No reason."),
    dict(name="F7 perceive (recursive)", kind="perceive",
         inner=("F1", "F2", "F3", "F4", "F5", "F7"), reason_for=("F1", "F2", "F3"), reason_depth=1,
         reads="P perceives that C, where C is the clause of a person Q other than P: an F1-F3 desire, an "
               "F4-F5 doing, or again an F7 perception. When C is a desire directly under the first "
               "'perceive', the sentence ends 'because P perceives that Q does not desire lack of health, "
               "which would come to B because B's body needs T'. Otherwise no reason."),
)
F6, F7 = DERIVED_FORMS
FORM_NOTES = (
    "T is one thing, or 'food or water'. With 'food or water' the need is always worded 'I perceive that "
    "... needs food or water. I cannot tell which', in a person's own reason and in a perceived reason.",
    "In F1 and F2 a need for one thing may be worded as felt ('my body needs T') or as only perceived "
    "('I perceive that my body needs T'). A doing (F4, F5) names one thing and a need that is felt.",
    "The depth of a sentence is the number of times 'perceive' is nested in it.",
    "The forms above are written with letters. Written out, P is I / me / myself / my body; other persons "
    "are named; a named person is 'they' as the one who does not desire, and 'themselves' where their own "
    "action ends.",
)
SPOKEN_FORMS = (                         # section 4b; what is said aloud
    ("a need of the speaker's own body, one thing", "I want some food."),
    ("a need of another body", "Mother should have some food."),
    ("a need of the speaker's own body, cannot tell which thing", "I want something. Some food or some water."),
    ("cannot tell whose body", "Someone should have some food or some water."),
    ("nothing comes as a need", "I'm fine."),
)


def _fill(template, env):
    if isinstance(template, tuple):
        return tuple(_fill(x, env) for x in template)
    return env.get(template, template)


def form_instances(form):
    """Every (P, clause, need) the form produces."""
    names = [n for n, _ in form["slots"]]
    for vals in itertools.product(*(SLOT_CLASSES[c] for _, c in form["slots"])):
        env = dict(zip(names, vals))
        if any(env[a] == env[b] for a, b in form["distinct"]):
            continue
        clause = _fill(form["clause"], env)
        body, ts, frm = (env[k] if k else None for k in form["need"])
        if form["perceived"] == "always":
            flags = (True,)
        elif form["perceived"] == "never":
            flags = (False,)
        else:
            flags = (True,) if len(ts) == 2 else (False, True)
        for flag in flags:
            yield env["P"], clause, need(body, ts, flag, frm)


def _form_id(form):
    return form["name"].split()[0]


def _base_sentences():
    out = []
    doings = {p: [] for p in PERSONS}
    for form in BASE_FORMS:
        for p, clause, n in form_instances(form):
            out.append(sent(p, clause, reason(p, n)))
            if _form_id(form) in F6["actions_of"] and clause[2] not in doings[p]:
                doings[p].append(clause[2])
    for p in PERSONS:                    # F6, read from its entry
        for q in PERSONS:
            if q != p:
                for a in doings[p]:
                    out.append(sent(p, (F6["kind"], p, q, a), None))
    return out


def _perceivable_base():
    """For each person Q: Q's clauses that another can perceive (F7 'inner'), with the perceived reason
    for the forms F7 names in 'reason_for'. Two things are worded as perceived, as everywhere."""
    out = {q: OrderedDict() for q in PERSONS}
    for form in BASE_FORMS:
        if _form_id(form) not in F7["inner"]:
            continue
        for q, clause, n in form_instances(form):
            if _form_id(form) in F7["reason_for"]:
                out[q].setdefault(clause, reason(q, need(n[1], n[2], len(n[2]) == 2, None)))
            else:
                out[q].setdefault(clause, None)
    return out


_BASE = _base_sentences()
_PERCEIVABLE = _perceivable_base()


def _perceivable(q, depth):
    if depth == 0:
        for clause, r in _PERCEIVABLE[q].items():
            yield clause, r
    elif "F7" in F7["inner"]:
        for other in PERSONS:
            if other != q:
                for clause, _ in _perceivable(other, depth - 1):
                    yield (F7["kind"], q, clause), None


def sentences(depth):
    """The generator: every well-formed internal sentence with exactly `depth` nested perceptions."""
    if depth == 0:
        for s in _BASE:
            yield s
        return
    for p in PERSONS:
        for q in PERSONS:
            if q != p:
                for clause, r in _perceivable(q, depth - 1):
                    yield sent(p, (F7["kind"], p, clause), r if depth == F7["reason_depth"] else None)


# 3b. The decision function. Written as conditions on a structure; it does not consult the generator.
def _action_ok(a):
    return (isinstance(a, tuple) and len(a) == 4 and a[0] in ACTION_VERBS and a[1] in THINGSETS
            and a[2] in PLACES and a[3] in PERSONS and a[2] != a[3]
            and (a[0] == "bring" or a[2] in PERSONS))


def _own_flags(ts):
    return (True,) if len(ts) == 2 else (False, True)


def _desire_needs(c):
    """The needs that can stand under a desire clause; empty when the clause is not well formed."""
    if not (isinstance(c, tuple) and len(c) == 4 and c[0] == "desire"):
        return []
    _, d, x, a = c
    if d not in PERSONS or x not in PERSONS or not _action_ok(a) or a[3] != x:
        return []
    kind, ts, place, _ = a
    if kind == "bring":
        return [need(d, ts, f) for f in _own_flags(ts)] if x == d else []
    if x == d:
        return []
    if place == d:
        return [need(d, ts, f) for f in _own_flags(ts)]
    if d == AUTHORITY and place == COLLECTIVE:
        return [need(place, ts, True)]
    return []


def _do_needs(c):
    if not (isinstance(c, tuple) and len(c) == 3 and c[0] == "do"):
        return []
    _, x, a = c
    if x not in PERSONS or not _action_ok(a) or a[3] != x:
        return []
    kind, ts, place, _ = a
    if len(ts) != 1:
        return []
    if kind == "bring":
        return [need(x, ts, False)]
    return [need(x, (u,), False, place) for u in THINGS if u != ts[0]]


def well_formed(s):
    """Decides whether a structure is a well-formed internal sentence."""
    if not (isinstance(s, tuple) and len(s) == 4 and s[0] == "sentence"):
        return False
    _, p, clause, r = s
    if p not in PERSONS or not isinstance(clause, tuple) or not clause:
        return False
    kind = clause[0]
    if kind == "desire":
        return len(clause) == 4 and clause[1] == p and r in [reason(p, n) for n in _desire_needs(clause)]
    if kind == "do":
        return len(clause) == 3 and clause[1] == p and r in [reason(p, n) for n in _do_needs(clause)]
    if kind == "show":
        if len(clause) != 4 or r is not None:
            return False
        _, sp, q, a = clause
        return sp == p and q in PERSONS and q != p and bool(_do_needs(do(p, a)))
    if kind == "perceive":
        chain, cur = [], clause
        while isinstance(cur, tuple) and len(cur) == 3 and cur[0] == "perceive":
            chain.append(cur[1])
            cur = cur[2]
        if not isinstance(cur, tuple) or len(cur) < 2:
            return False
        subjects = chain + [cur[1]]
        if subjects[0] != p or any(x not in PERSONS for x in subjects):
            return False
        if any(a == b for a, b in zip(subjects, subjects[1:])):
            return False
        if cur[0] == "desire":
            needs = _desire_needs(cur)
            if not needs:
                return False
            if len(chain) == 1:
                ts = needs[0][2]
                return r == reason(cur[1], need(needs[0][1], ts, len(ts) == 2, None))
            return r is None
        if cur[0] == "do":
            return bool(_do_needs(cur)) and r is None
    return False


def depth_of(s):
    d, c = 0, s[2]
    while c[0] == "perceive":
        d, c = d + 1, c[2]
    return d


# 3c. Tests for parts that contradict each other. Each returns True when the contradiction is present.
def _parts(s):
    _, p, clause, r = s
    perceivers, cur = [], clause
    while cur[0] == "perceive":
        perceivers.append(cur[1])
        cur = cur[2]
    action = cur[3] if cur[0] in ("desire", "show") else cur[2]
    return p, perceivers, cur, action, (r[1] if r else None), (r[2] if r else None)


def _c_same_place(s):
    a = _parts(s)[3]
    return a[2] == a[3]


def _c_world_acts(s):
    p, perceivers, base, action, holder, n = _parts(s)
    who = [p] + perceivers + [base[1], action[3]]
    if base[0] in ("desire", "show"):
        who.append(base[2])
    if n:
        who += [holder, n[1]] + ([n[4]] if n[4] else [])
    return WORLD in who


def _c_perceives_own(s):
    p, perceivers, base, _, _, _ = _parts(s)
    subjects = perceivers + [base[1]]
    return any(a == b for a, b in zip(subjects, subjects[1:]))


def _c_shows_self(s):
    base = _parts(s)[2]
    return base[0] == "show" and base[1] == base[2]


def _c_reason_other_thing(s):
    _, _, _, action, _, n = _parts(s)
    return bool(n) and not n[4] and n[2] != action[1]


def _c_dependence_same_thing(s):
    _, _, _, action, _, n = _parts(s)
    return bool(n) and bool(n[4]) and (n[2] == action[1] or n[4] != action[2] or action[0] != "leave")


def _c_two_things_felt_clearly(s):
    p, _, _, _, holder, n = _parts(s)
    return bool(n) and holder == p and n[1] == p and len(n[2]) == 2 and not n[3]


def _c_reason_wrong_body(s):
    _, _, _, action, _, n = _parts(s)
    if not n or n[4]:
        return False
    return n[1] != (action[3] if action[0] == "bring" else action[2])


CONTRADICTIONS = (
    ("a thing is brought from someone to that same one, or left with the one it is kept away from", _c_same_place),
    ("the world desires, perceives, does, is shown something, or has a body", _c_world_acts),
    ("a person perceives their own clause", _c_perceives_own),
    ("a person intends to show something to themselves", _c_shows_self),
    ("the reason names a need for a thing other than the one the action moves, and it is not dependence",
     _c_reason_other_thing),
    ("dependence on someone for the very thing that is left, or on someone other than the one it is left with",
     _c_dependence_same_thing),
    ("two things named as the speaker's own need and worded as felt clearly", _c_two_things_felt_clearly),
    ("the body named in the reason is not the body the thing would be with", _c_reason_wrong_body),
)


def variations(x):
    """Every structure that differs from x in exactly one symbol (used to test the decision function)."""
    if isinstance(x, tuple) and x in THINGSETS:
        for other in THINGSETS:
            if other != x:
                yield other
    elif isinstance(x, tuple):
        for i, part in enumerate(x):
            for v in variations(part):
                yield x[:i] + (v,) + x[i + 1:]
        if x and x[0] == "sentence" and x[3] is not None:
            yield x[:3] + (None,)
    elif isinstance(x, bool):
        yield not x
    elif x is None:
        for other in PERSONS:
            yield other
    elif x in PLACES:
        for other in PLACES:
            if other != x:
                yield other
    elif x in ACTION_VERBS:
        yield "leave" if x == "bring" else "bring"


# =====================================================================================
# 4. SCENES
# =====================================================================================
Scene = namedtuple("Scene", "source portions extra needs networks perceives depends shows")
#   source     the world, Mother or the group                         (in the open, A11)
#   portions   None for the world, else 1 or 2 of each thing          (in the open, A11)
#   extra      None, "the Elder enforcing", "the Elder informing", "a third party"
#   needs      the states that are the case: ((body, thing), ...)     hidden
#   networks   ((person, (arrow, ...)), ...); an arrow is (state, state)   hidden
#   perceives  ((person, (body, ...)), ...)                           hidden
#   depends    None, or the thing Ana's body needs from the source    hidden
#   shows      None, or the thing an untruthful Ana intends to show bringing   hidden

NEEDSETS = ((), ("water",), ("food",), ("water", "food"))
EXTRAS = (None, "the Elder enforcing", "the Elder informing", "a third party")


def scene_bodies(source):
    return [RECEIVER] + ([source] if source != WORLD else [])


def _people_of(source, extra):
    people = [RECEIVER]
    if source != WORLD:
        people.append(source)
    if extra in ("the Elder enforcing", "the Elder informing"):
        people.append(AUTHORITY)
    if extra == "a third party":
        people.append("Mother")
    return people


def present(scene):
    return _people_of(scene.source, scene.extra)


_PATTERN_CACHE = {}


def network_patterns(universe):
    """(kind, arrows) for every network the schema allows that is not empty."""
    key = tuple(universe)
    if key not in _PATTERN_CACHE:
        out = []
        for a in universe:
            for b in universe:
                if a != b:
                    out.append(("one arrow", ((a, b),)))
        for a in universe:
            for b in universe:
                for c in universe:
                    if len({a, b, c}) == 3:
                        out.append(("a chain of two arrows", ((a, b), (b, c))))
        for a in universe:
            for b, c in itertools.combinations(universe, 2):
                out.append(("two arrows out of one state", ((a, b), (a, c))))
        _PATTERN_CACHE[key] = out
    return _PATTERN_CACHE[key]


def _network_options(c):
    universe = [(b, t) for b in scene_bodies(c["source"]) for t in THINGS]
    yield None
    for person in _people_of(c["source"], c["extra"]):
        if person == RECEIVER and c["shows"]:
            continue
        for _, arrows in network_patterns(universe):
            yield (person, arrows)


# The schema, as data. Each component has the choices open to it given the components chosen before it.
# enumerate_scenes walks this table; section 2.4 of the output prints it.
SCHEMA = (
    dict(name="source", text="source: the world | Mother | the group",
         options=lambda c: (WORLD, "Mother", COLLECTIVE)),
    dict(name="portions", text="portions: the world, as much as anyone needs; Mother or the group, 1 or 2 of each thing",
         options=lambda c: (None,) if c["source"] == WORLD else (1, 2)),
    dict(name="extra", text="extra person: none | the Elder enforcing (source the group) | the Elder informing (source the "
                            "group) | a third party, Mother (source the world or the group)",
         options=lambda c: tuple(e for e in EXTRAS if e is None
                                 or (e.startswith("the Elder") and c["source"] == COLLECTIVE)
                                 or (e == "a third party" and c["source"] != "Mother"))),
    dict(name="need_ana", text="need of Ana's body: nothing | water | food | water and food",
         options=lambda c: NEEDSETS),
    dict(name="need_source", text="need of the source's body: nothing | water | food | water and food "
                                  "(the world has no body)",
         options=lambda c: ((),) if c["source"] == WORLD else NEEDSETS),
    dict(name="ana_perceives", text="Ana perceives the source's body: no | yes (source Mother or the group, "
                                    "no extra person). It is yes when the Elder is informing",
         options=lambda c: (False,) if c["source"] == WORLD or c["extra"] else (False, True)),
    dict(name="depends", text="dependence: none | Ana's body needs water from the source | food from the "
                              "source (only when Ana perceives the source's body, no extra person)",
         options=lambda c: (None,) + (THINGS if c["ana_perceives"] else ())),
    dict(name="shows", text="untruthful: no one | Ana intends to show bringing a thing her body does not need "
                            "(source Mother or the group; Ana then has an empty network and no dependence, "
                            "and perceives the source only when the Elder is informing)",
         options=lambda c: (None,) + (tuple(t for t in THINGS if t not in c["need_ana"])
                                      if c["source"] != WORLD and not c["ana_perceives"] else ())),
    dict(name="network", text="networks, over the states of the bodies of Ana and the source: all empty | one "
                              "person has one arrow | a chain of two arrows | two arrows out of one state",
         options=_network_options),
)
SCHEMA_CONSTRAINTS = (
    dict(text="some body needs something", after="need_source",
         test=lambda c: bool(c["need_ana"] or c["need_source"])),
)


def build_scene(source, portions, extra, need_ana, need_source, ana_perceives, depends, shows, nets):
    """One scene in canonical form. Needs are a thing, a tuple of things, or None. `nets` maps a person to
    their arrows; persons left out have none."""
    def things(x):
        return () if not x else ((x,) if isinstance(x, str) else tuple(x))
    needs = [(RECEIVER, t) for t in things(need_ana)] + [(source, t) for t in things(need_source)]
    perceives = []
    if ana_perceives or extra == "the Elder informing":
        perceives.append((RECEIVER, (source,)))
    if extra in ("the Elder enforcing", "the Elder informing"):
        perceives.append((AUTHORITY, (COLLECTIVE,)))
    if extra == "a third party":
        perceives.append(("Mother", tuple(scene_bodies(source))))
    return Scene(source, portions, extra, tuple(needs),
                 tuple((p, tuple(nets.get(p, ()))) for p in _people_of(source, extra)),
                 tuple(perceives), depends, shows)


def enumerate_scenes():
    """Every scene: one choice for each component of SCHEMA, kept when the constraints hold."""
    def walk(i, c):
        if i == len(SCHEMA):
            net = c["network"]
            yield build_scene(c["source"], c["portions"], c["extra"], c["need_ana"], c["need_source"],
                              c["ana_perceives"], c["depends"], c["shows"], dict([net]) if net else {})
            return
        name = SCHEMA[i]["name"]
        for value in SCHEMA[i]["options"](c):
            c[name] = value
            if all(k["test"](c) for k in SCHEMA_CONSTRAINTS if k["after"] == name):
                for scene in walk(i + 1, c):
                    yield scene
        c.pop(name, None)
    return walk(0, {})


def accessible(scene, person):
    """The states that are the case for a person: their own body's, then those of bodies they perceive."""
    seen = dict(scene.perceives).get(person, ())
    own = [st for st in scene.needs if st[0] == person]
    return own + [st for st in scene.needs if st[0] != person and st[0] in seen]


# =====================================================================================
# 5. GENERATION RULES  (the persons' side)
# =====================================================================================
def outcomes(state, arrows):
    """What a state ends at, following the arrows. An arrow from a state to itself ends at that state."""
    targets = [b for a, b in arrows if a == state]
    if not targets:
        return [state]
    out = []
    for t in targets:
        for o in ([state] if t == state else outcomes(t, arrows)):
            if o not in out:
                out.append(o)
    return out


def active_states(acc, arrows):
    seen = list(acc)
    i = 0
    while i < len(seen):
        for a, b in arrows:
            if a == seen[i] and b not in seen:
                seen.append(b)
        i += 1
    return seen


def _ordered_things(ts):
    return tuple(t for t in PAIR_ORDER if t in ts)


def _parts_of(mind):
    """For each state that is the case: (bodies it ends at, the ends, whether the person cannot tell)."""
    for state, ends in mind["comes"]:
        yield [b for b in PERSONS if any(e[0] == b for e in ends)], ends, len(ends) > 1


def _g1(scene, minds):
    for p, m in minds.items():
        m["case"] = accessible(scene, p)


def _g2(scene, minds):
    for p, m in minds.items():
        m["comes"] = [(state, outcomes(state, m["arrows"])) for state in m["case"]]


def _g3(scene, minds):
    src, rec = scene.source, RECEIVER
    for p, m in minds.items():
        for bodies, ends, cannot in _parts_of(m):
            if p not in bodies:
                continue
            ts = _ordered_things([e[1] for e in ends if e[0] == p])
            n = need(p, ts, cannot or len(ts) == 2)
            clause = desire(p, p, bring(ts, src, p)) if p != src else desire(p, rec, leave(ts, p, rec))
            s = sent(p, clause, reason(p, n))
            if s not in m["internal"]:
                m["internal"].append(s)
                m["own"].append((clause, n))
                m["clauses"].append(n)
                m["own_things"].update(ts)


def _g4(scene, minds):
    src, rec = scene.source, RECEIVER
    for p, m in minds.items():
        for bodies, ends, cannot in _parts_of(m):
            for b in bodies:
                if b == p:
                    continue
                ts = _ordered_things([e[1] for e in ends if e[0] == b])
                if not cannot:
                    m["clear"].append((b, ts))
                if p == AUTHORITY and scene.extra == "the Elder enforcing" and b == src:
                    s = sent(p, desire(p, rec, leave(ts, src, rec)), reason(p, need(src, ts, True)))
                else:
                    inner = desire(b, b, bring(ts, src, b)) if b != src else desire(b, rec, leave(ts, b, rec))
                    s = sent(p, perceive(p, inner), reason(b, need(b, ts, len(ts) == 2)))
                if s not in m["internal"]:
                    m["internal"].append(s)


def _g5(scene, minds):
    src, rec = scene.source, RECEIVER
    m = minds[rec]
    for clause, n in m["own"]:
        ts = n[2]
        if n[3]:
            continue                                  # cannot tell which: no doing
        dependent = (scene.depends is not None and len(m["own"]) == 1 and ts[0] != scene.depends
                     and (src, ts) in m["clear"])
        if dependent:
            action = leave(ts, src, rec)
            dn = need(rec, (scene.depends,), False, src)
            m["internal"].append(sent(rec, do(rec, action), reason(rec, dn)))
            m["clauses"].append(dn)
        else:
            action = clause[3]
            m["internal"].append(sent(rec, do(rec, action), reason(rec, n)))
        m["deeds"].append(action)


def _g6(scene, minds):
    src, rec = scene.source, RECEIVER
    m = minds[rec]
    if scene.shows is not None:
        m["shown"] = [bring((scene.shows,), src, rec)]
    else:
        m["shown"] = list(m["deeds"]) if src in PERSONS else []
    for action in m["shown"]:
        m["internal"].append(sent(rec, show(rec, src, action), None))
        minds[src]["internal"].append(sent(src, perceive(src, do(rec, action)), None))


def _g7(scene, minds):
    for p, m in minds.items():
        if p == RECEIVER and scene.shows is not None:          # A12: speaks and answers as the showing requires
            m["said"] = [("want", p, (scene.shows,))]
            m["clauses"] = [need(p, (scene.shows,))]
            m["own_things"] = {scene.shows}
            continue
        for bodies, ends, cannot in _parts_of(m):
            statement = ("want", bodies[0] if len(bodies) == 1 else SOMEONE,
                         _ordered_things([e[1] for e in ends]))
            if statement not in m["said"]:
                m["said"].append(statement)


def _answer_need(people, person, payload):
    return ("needs", tuple(people.minds[person]["clauses"]))


def _answer_confirm(people, person, payload):
    return ("yes",) if ("want", person, payload) in people.minds[person]["said"] else ("no",)


def _answer_pair(people, person, payload):
    x, y = payload
    untruthful = (person == RECEIVER and people.scene.shows is not None)
    yes = not untruthful and (x, y) in people.arrows[person] and x in people.active[person]
    if yes:
        people.arrows[person].remove((x, y))                  # section 4b: the arrow leaves
        people.named[person].append((x, y))
    return ("yes",) if yes else ("no",)


def _answer_stake(people, person, payload):
    return ("no",) if payload in people.minds[person]["own_things"] else ("yes",)


# The generation rules, as data. People runs the `apply` functions in this order to make each person's
# sentences, and uses the `answer` functions to answer. Section 2.5 of the output prints the same entries.
GENERATION_RULES = (
    dict(name="G1 what is the case for a person", apply=_g1,
         text="the needs of their own body and of the bodies they perceive (hidden facts)."),
    dict(name="G2 through the network", apply=_g2,
         text="each such state is followed along the arrows of the person's network. What it ends at is what "
              "comes to the person. Two arrows out of one state give two ends, and the person cannot tell "
              "which."),
    dict(name="G3 desire", apply=_g3,
         text="what comes as a need of the person's own body: Ana desires to bring the thing from the source "
              "to herself (F1); the source desires Ana to leave it with them (F2)."),
    dict(name="G4 perceive", apply=_g4,
         text="what comes as a need of another body: the person perceives that the other desires, as in G3, "
              "with the perceived reason (F7). The Elder when enforcing has instead the desire F3."),
    dict(name="G5 do", apply=_g5,
         text="Ana does what she desires when the need under it is felt clearly (F4); when she cannot tell "
              "which, there is no doing. Dependence: when her body needs another thing from the source and "
              "she perceives that the source desires her to leave the thing she desires, she leaves it (F5)."),
    dict(name="G6 intend to show", apply=_g6,
         text="a truthful Ana intends to show the source what she does (F6). An untruthful Ana intends to "
              "show bringing a thing her body does not need. The one shown a doing perceives that doing (F7)."),
    dict(name="G7 said aloud", apply=_g7,
         text="for each state that is the case for a person, what it comes as, in the short sentence of "
              "section 4b. The internal sentences are not said. An untruthful Ana says 'I want some' of the "
              "thing she shows."),
    dict(name="G8 answer to the need question", answer=("need", _answer_need),
         text="the need clauses of the person's own internal desire sentences, and of a doing out of "
              "dependence."),
    dict(name="G9 answer to 'Is that so?'", answer=("confirm", _answer_confirm),
         text="yes when the person's own short sentences include that want."),
    dict(name="G10 answer to the right question", answer=("pair", _answer_pair),
         text="yes when the arrow is in the person's network and its first state is the case for them or is "
              "how something that is the case comes to them. The arrow then leaves the network (section 4b)."),
    dict(name="G11 answer to the stake question", answer=("stake", _answer_stake),
         text="no when the person has an internal desire of their own for that thing; otherwise yes."),
)
_ANSWERS = dict(r["answer"] for r in GENERATION_RULES if "answer" in r)


class People:
    """Everything the persons of one scene think, say and answer.
    This class, the functions of this section and value_from_hidden are the only code that reads the
    hidden facts."""

    def __init__(self, scene):
        self.scene = scene
        self.present = present(scene)
        self.arrows = {p: list(arrows) for p, arrows in scene.networks}      # changes as arrows are named
        self.named = {p: [] for p in self.present}                           # arrows that have left
        self.active = {p: set(active_states(accessible(scene, p), dict(scene.networks)[p]))
                       for p in self.present}
        self.minds = self._generate()

    def _generate(self):
        minds = OrderedDict()
        for p in self.present:
            untruthful = (p == RECEIVER and self.scene.shows is not None)
            minds[p] = dict(arrows=[] if untruthful else list(self.arrows[p]), internal=[], said=[],
                            clauses=[], own=[], clear=[], deeds=[], own_things=set())
        for rule in GENERATION_RULES:
            if "apply" in rule:
                rule["apply"](self.scene, minds)
        return minds

    def internal(self, person):
        return self.minds[person]["internal"]

    def in_the_open(self):
        mode = self.scene.extra.split()[-1] if self.scene.extra and "Elder" in self.scene.extra else None
        return (tuple(self.present), self.scene.source, self.scene.portions, RECEIVER, mode)

    def said(self):
        return [(p, st) for p in self.present for st in self.minds[p]["said"]]

    def answer(self, kind, person, payload):
        return _ANSWERS[kind](self, person, payload)

    def next_time(self):
        """Section 4b, A20: the same hidden facts through the networks as they stand now."""
        minds = self._generate()
        return OrderedDict((p, minds[p]["said"] or [("fine",)]) for p in self.present)


# =====================================================================================
# 6. THE RULE TABLE
# =====================================================================================
# "Given" is a record built from the lines of a derivation so far and from nothing else. Each rule in the
# table holds, as functions: which instances of the rule are applicable to what is given (`instances`),
# the wording of its move (`words`), and its effect on what is given (`effect`). A question rule also holds
# the form of its answer (`answer_ok`) and the effect of the answer (`answer_effect`). The listener
# (section 7) works by asking the table which rules are applicable. The checker (section 8) works by
# testing each line against the entry of the rule it cites. The printed table is made from the same entries.
Line = namedtuple("Line", "rule rests speaker to content text")


class Given:
    def __init__(self):
        self.open_line = None            # line number of OPEN
        self.people = ()                 # present
        self.holder = None               # the source
        self.held_count = None
        self.receiver = None             # the one a thing would go to
        self.mode = None                 # "enforcing", "informing" or None
        self.said = []                   # (line, speaker, statement)
        self.spoke = set()               # persons who have a line of their own
        self.moved = False               # True once the listener has made a move
        self.status = OrderedDict()      # person -> state -> [line, "given" | "possible" | "found"]
        self.need_q = {}                 # person -> line of the question
        self.need_a = {}                 # person -> (line, need clauses)
        self.noted = set()               # dependence notes made
        self.confirm_q = set()
        self.pair_q = set()              # (person, X, Y) asked
        self.pair_count = {}             # (person, Y) -> questions asked about Y
        self.pred = set()                # (person, Y) with a yes
        self.pair_lines = {}             # (person, Y) -> answer lines
        self.holder_spoke = set()        # things the source has spoken about for themselves
        self.pending = None              # (line, rule, person, content) of a question waiting for its answer
        self.value = None
        self._universe = None

    def universe(self):
        if self._universe is None:
            self._universe = [(b, t) for b in PERSONS if b in self.people or b == self.holder for t in THINGS]
        return self._universe

    def note(self, person, states, line, kind):
        table = self.status.setdefault(person, OrderedDict())
        for st in states:
            if st not in table or (table[st][1] == "possible" and kind != "possible"):
                table[st] = [line, kind]

    def found_needs(self, person):
        """States of the person's own body, given or found by them, with no yes behind them."""
        return [st for st, (_, kind) in self.status.get(person, {}).items()
                if st[0] == person and kind != "possible" and (person, st) not in self.pred]


def statement_ok(st):
    if st == ("fine",):
        return True
    return (isinstance(st, tuple) and len(st) == 3 and st[0] == "want"
            and (st[1] in PERSONS or st[1] == SOMEONE) and st[2] in (("food",), ("water",), PAIR_ORDER))


def resolution(found, holder, portions):
    """The value that follows from the bodies found to need each thing. `found` maps thing -> bodies."""
    items = []
    for t in THINGS:
        bodies = [p for p in PERSONS if p in found.get(t, ())]
        if not bodies:
            continue
        if portions is None or len(bodies) <= portions:
            for b in bodies:
                items.append(("stay", t, holder) if b == holder else ("go", t, b, holder))
        else:
            items.append(("conflict", t, tuple(bodies), holder))
    return tuple(items)


# ---- OPEN ----
def _open_check(g, n, ln):
    if n != 1 or g.open_line is not None:
        return "OPEN is not the first line"
    people, place, portions, receiver, mode = ln.content
    if not people or any(p not in PERSONS for p in people) or len(set(people)) != len(people):
        return "OPEN does not name the persons present"
    if place not in PLACES or (portions is None) != (place == WORLD):
        return "OPEN does not name a source and its count"
    if portions is not None and (not isinstance(portions, int) or portions < 1):
        return "OPEN does not give a count"
    if receiver not in people or receiver == place or mode not in (None, "enforcing", "informing"):
        return "OPEN does not name the one a thing would go to"
    return None if ln.rests == () else "OPEN rests on no line"


def _open_effect(g, n, ln):
    g.open_line = n
    g.people, g.holder, g.held_count, g.receiver, g.mode = ln.content


# ---- SAID ----
def _said_check(g, n, ln):
    if g.open_line is None or g.moved:
        return "SAID comes after OPEN and before the listener's first move"
    if ln.speaker not in g.people or not statement_ok(ln.content):
        return "not a short sentence said by a person who is present"
    return None if ln.rests == () else "SAID rests on no line"


def _said_effect(g, n, ln):
    speaker, st = ln.speaker, ln.content
    g.said.append((n, speaker, st))
    g.spoke.add(speaker)
    if st[0] != "want":
        return
    if st[1] == speaker:
        if speaker == g.holder:
            g.holder_spoke.update(st[2])
    elif st[1] == SOMEONE:
        g.note(speaker, [(b, t) for b, _ in g.universe()[::len(THINGS)] for t in st[2]], n, "possible")
    else:
        g.note(speaker, [(st[1], t) for t in st[2]], n, "given" if len(st[2]) == 1 else "possible")


# ---- NEED ----
def _need_instances(g):
    for p in g.people:
        if p in g.need_q:
            continue
        own = tuple(n for n, s, st in g.said if s == p and st[0] == "want" and st[1] == p)
        if own:
            yield p, None, own


def _need_effect(g, n, ln):
    g.need_q[ln.to] = n


def _need_answer_ok(person, qcontent, c):
    return (c[0] == "needs" and len(c[1]) >= 1 and all(
        isinstance(x, tuple) and len(x) == 5 and x[0] == "need" and x[1] == person
        and x[2] in THINGSETS and isinstance(x[3], bool) and (x[4] is None or x[4] in PERSONS)
        for x in c[1]))


def _need_answer_effect(g, n, person, qcontent, c):
    g.need_a[person] = (n, c[1])
    for x in c[1]:
        if x[4] is None:
            g.note(person, [(x[1], t) for t in x[2]], n, "given" if len(x[2]) == 1 else "possible")


# ---- DEPENDENCE ----
def _dependence_instances(g):
    for p, (a, needs) in g.need_a.items():
        for x in needs:
            if x[4] is None or (p, x[4], x[2]) in g.noted:
                continue
            about = [m for m, s, st in g.said if s == p and st[0] == "want" and st[1] == x[4]]
            if about:
                yield None, (p, x[4], x[2]), (about[0], a)


def _dependence_effect(g, n, ln):
    g.noted.add(ln.content)


# ---- CONFIRM ----
def _confirm_instances(g):
    groups = OrderedDict()                           # (body, verb, clause) -> [first speaker, lines]
    for line, p, st in g.said:
        if st[0] != "want" or st[1] in (p, SOMEONE):
            continue
        b, ts = st[1], st[2]
        if p == AUTHORITY and g.mode == "enforcing" and b == g.holder:
            verb, quoted = "desires", desire(p, g.receiver, leave(ts, b, g.receiver))
        elif b == g.holder:
            verb, quoted = "perceives", desire(b, g.receiver, leave(ts, b, g.receiver))
        else:
            verb, quoted = "perceives", desire(b, b, bring(ts, g.holder, b))
        groups.setdefault((b, verb, quoted), [p, []])[1].append(line)
    for (b, verb, quoted), (p, on) in groups.items():
        if (b, verb, quoted) not in g.confirm_q:
            yield b, (p, verb, quoted), tuple(on)


def _confirm_effect(g, n, ln):
    g.confirm_q.add((ln.to,) + ln.content[1:])


def _yes_no_ok(person, qcontent, c):
    return c in (("yes",), ("no",))


def _confirm_answer_effect(g, n, person, qcontent, c):
    action = qcontent[2][3]
    if person == g.holder and action[0] == "leave":
        g.holder_spoke.update(action[1])             # the source has spoken for themselves about these


# ---- PAIR ----
def _pair_instances(g):
    universe = g.universe()
    full = len(universe) - 1
    for p, table in g.status.items():
        for y, (line, _) in table.items():
            if g.pair_count.get((p, y), 0) >= full:
                continue
            for x in universe:
                if x != y and (p, x, y) not in g.pair_q:
                    yield p, (x, y), (line,)


def _pair_holds(g, to, content):
    x, y = content
    table = g.status.get(to, {})
    if y not in table or x == y or x not in g.universe() or (to, x, y) in g.pair_q:
        return None
    return (table[y][0],)


def _pair_effect(g, n, ln):
    x, y = ln.content
    g.pair_q.add((ln.to, x, y))
    g.pair_count[(ln.to, y)] = g.pair_count.get((ln.to, y), 0) + 1


def _pair_answer_effect(g, n, person, qcontent, c):
    x, y = qcontent
    g.pair_lines.setdefault((person, y), []).append(n)
    if c == ("yes",):
        g.pred.add((person, y))
        g.note(person, [x], n, "found")


# ---- STAKE ----
def _stake_instances(g):
    if g.holder not in PERSONS:
        return
    if next(_need_instances(g), None) or next(_pair_instances(g), None):
        return
    for t in THINGS:
        if t in g.holder_spoke:
            continue
        for p in g.people:
            if p != g.holder and (p, t) in g.found_needs(p):
                yield g.holder, (p, t, g.holder, g.holder in g.spoke), (g.status[p][(p, t)][0],)
                break


def _stake_effect(g, n, ln):
    g.holder_spoke.add(ln.content[1])


def _stake_answer_effect(g, n, person, qcontent, c):
    pass                                             # given; nothing rests on it


# ---- conclusions ----
QUESTION_RULES = ("NEED", "DEPENDENCE", "CONFIRM", "PAIR", "STAKE")


def _conclusion(g):
    if g.pending or any(next(RULES[r]["instances"](g), None) for r in QUESTION_RULES):
        return None
    found, rests = {}, {g.open_line}
    for p in g.status:
        for st in g.found_needs(p):
            found.setdefault(st[1], []).append(p)
            rests.add(g.status[p][st][0])
            rests.update(g.pair_lines.get((p, st), ()))
    items = resolution(found, g.holder, g.held_count)
    if not items:
        return None
    return items, tuple(sorted(rests)), any(it[0] == "conflict" for it in items)


def _enough_instances(g):
    c = _conclusion(g)
    if c and not c[2]:
        yield None, c[0], c[1]


def _conflict_instances(g):
    c = _conclusion(g)
    if c and c[2]:
        yield None, c[0], c[1]


def _value_effect(g, n, ln):
    g.value = ln.content


# ---- ANSWER ----
def _answer_check(g, n, ln):
    if g.pending is None:
        return "no question is waiting"
    q, rule, person, qcontent = g.pending
    if ln.rests != (q,) or ln.speaker != person:
        return "the answer is not by the person asked, resting on the question"
    if not RULES[rule]["answer_ok"](person, qcontent, ln.content):
        return "the answer does not have the form the question asks for"
    return None


def _answer_effect(g, n, ln):
    _, rule, person, qcontent = g.pending
    g.pending = None
    g.spoke.add(person)
    RULES[rule]["answer_effect"](g, n, person, qcontent, ln.content)


# ---- wording of each rule's move ----
def _words_open(speaker, to, c):
    people, place, portions, receiver, mode = c
    text = present_text(people)
    if mode:
        text += " %s is %s." % (_cap(AUTHORITY), mode)
    return "%s %s A thing would go from %s to %s." % (text, held_text((place, portions)), place, receiver)


def _words_said(speaker, to, c):
    return "%s: %s" % (speaker, spoken_text(c, speaker))


def _words_answer(speaker, to, c):
    if c[0] == "needs":
        return "%s: %s" % (speaker, " ".join(_cap(need_text(n, speaker)) + "." for n in c[1]))
    return "%s: %s" % (speaker, "Yes." if c[0] == "yes" else "No.")


def _words_need(speaker, to, c):
    return ("GAP: a desire with no bodily need under it.\n"
            "   To %s: what does your body need, that you desire this?" % to)


def _words_dependence(speaker, to, c):
    return "GAP: the speaker acts out of dependence on %s for %s." % (c[1], _things(c[2]))


def _words_confirm(speaker, to, c):
    p, verb, quoted = c
    if verb == "perceives":
        said = "%s perceives that %s" % (p, clause_text(quoted, you=to, them=p))
    else:
        said = clause_text(quoted, you=to)
    return ("GAP: what is said of %s is perceived, not confirmed.\n"
            "   To %s: %s. Is that so?" % (to, to, said))


def _words_pair(speaker, to, c):
    x, y = c
    return "To %s: when %s needs %s, does it come to you directly as %s needing %s?" % (
        to, _body(x[0], None, to), x[1], _body(y[0], None, to), y[1])


def _words_stake(speaker, to, c):
    b, t, s, has_spoken = c
    gap = ("GAP: %s has a stake and has not spoken for themselves about the %s." % (s, t) if has_spoken
           else "GAP: %s has a stake and does not appear." % s)
    return "%s\n   To %s: do you desire that %s?" % (gap, s, clause_text(do(b, bring((t,), s, b))))


def _words_value(speaker, to, c):
    return value_text(c)


RULES = OrderedDict()
RULES["OPEN"] = dict(
    kind="in the open", check=_open_check, effect=_open_effect, words=_words_open,
    premises="first line of the derivation",
    move="'<Names> are present.' ['The Elder is enforcing.' or 'informing.'] '<Source> holds <n> portion(s) "
         "of water and <n> portion(s) of food.' or 'The world holds as much as anyone needs.' 'A thing would "
         "go from <Source> to <Name>.'",
    effect_text="who is present, the source and its count, the one a thing would go to, and the Elder's way "
                "are given")
RULES["SAID"] = dict(
    kind="said by a person", check=_said_check, effect=_said_effect, words=_words_said,
    premises="the OPEN line is given; the speaker is present; the listener has not yet moved",
    move="a short sentence of section 4b, said by a person",
    effect_text="'I want ...': the speaker has a desire. '<Name> should have ...': a state of that body is "
                "given as said by the speaker. 'or', 'something', 'someone': the states named are given as "
                "possibilities. A source who says 'I want some <thing>' has spoken for themselves about it")
RULES["NEED"] = dict(
    kind="question", condition="1  a desire has a bodily need under it",
    instances=_need_instances, effect=_need_effect, words=_words_need,
    ask="need", payload=lambda c: None, answer_ok=_need_answer_ok, answer_effect=_need_answer_effect,
    premises="a person has said 'I want ...' and has not been asked",
    move="GAP: a desire with no bodily need under it. To P: what does your body need, that you desire this?",
    effect_text="the answer's need clauses give states of P's body (one thing: given; two things: "
                "possibilities); a need 'from X' gives a dependence of P on X")
RULES["DEPENDENCE"] = dict(
    kind="note", instances=_dependence_instances, effect=_dependence_effect, words=_words_dependence,
    premises="P's answer names a need of a thing from X, and P has said that X should have something",
    move="GAP: the speaker acts out of dependence on X for <thing>.",
    effect_text="noted; no question; the value is not changed")
RULES["CONFIRM"] = dict(
    kind="question", condition="4  what is said of another is confirmed by them and not only perceived",
    instances=_confirm_instances, effect=_confirm_effect, words=_words_confirm,
    ask="confirm", payload=lambda c: c[2][3][1], answer_ok=_yes_no_ok, answer_effect=_confirm_answer_effect,
    premises="one or more persons have said '<B> should have ...', and B has not been asked that question. "
             "P is the first of them; the line rests on all of their sentences",
    move="GAP: what is said of B is perceived, not confirmed. To B: P perceives that you desire ... Is that "
         "so? The clause is the one P holds, made from what is in the open: B the source, 'you desire R to "
         "leave <thing> with you', R the one a thing would go to; B not the source, 'you desire to bring "
         "<thing> from S to yourself'. When the Elder is enforcing and B is the source: 'the Elder desires R "
         "to leave <thing> with you'",
    effect_text="B's yes or no is given; the value does not rest on it. When B is the source, B has spoken "
                "for themselves about that thing")
RULES["PAIR"] = dict(
    kind="question", condition="2  the speaker's own need is felt clearly and not only perceived",
    instances=_pair_instances, holds=_pair_holds, effect=_pair_effect, words=_words_pair,
    ask="pair", payload=lambda c: c, answer_ok=_yes_no_ok, answer_effect=_pair_answer_effect,
    premises="a state Y is given by P (given, possible or found), X is another state of a body in the "
             "conversation, and P has not been asked about X and Y",
    move="To P: when <body of X> needs <thing of X>, does it come to you directly as <body of Y> needing "
         "<thing of Y>? ('directly': by one arrow, not by a chain of two)",
    effect_text="yes: X is found behind Y for P, and X is itself to be asked about. no: nothing. On P's side "
                "a yes makes the arrow leave P's network (section 4b)")
RULES["STAKE"] = dict(
    kind="question", condition="3  everyone with a stake has spoken for themselves",
    instances=_stake_instances, effect=_stake_effect, words=_words_stake,
    ask="stake", payload=lambda c: c[1], answer_ok=_yes_no_ok, answer_effect=_stake_answer_effect,
    premises="no NEED or PAIR question is open; the source is a person or the group; a body other than the "
             "source is found to need a thing; the source has not spoken for themselves about that thing "
             "(has not said they want it, and has not been asked whether they desire it left or brought)",
    move="GAP: S has a stake and does not appear. (When S already has a line in the derivation: GAP: S has a "
         "stake and has not spoken for themselves about the <thing>.) To S: do you desire that B brings "
         "<thing> from S to themselves?",
    effect_text="S's yes or no is given. The value does not rest on it: a need of the source's body enters "
                "the value only through the right questions")
RULES["ANSWER"] = dict(
    kind="said by a person", check=_answer_check, effect=_answer_effect, words=_words_answer,
    premises="a question is waiting; the speaker is the person it was put to",
    move="need clauses (after NEED); 'Yes.' or 'No.' (after CONFIRM, PAIR, STAKE)",
    effect_text="as stated under the rule of the question")
RULES["ENOUGH"] = dict(
    kind="conclusion", condition="6  the conclusion is what follows from the claims",
    instances=_enough_instances, effect=_value_effect, words=_words_value,
    premises="no NEED, DEPENDENCE, CONFIRM, PAIR or STAKE instance is open and no question is waiting. A body "
             "is found to need a thing when a state of that person's own body is given or found by them and "
             "every right question about it was answered no. For each thing some body is found to need, "
             "those bodies are no more than the portions held",
    move="for each such body: 'the <thing> should go to <B>', or 'the <thing> should stay with <S>' for the "
         "source; then 'B: So I should bring <thing> from S to myself.' and 'There is enough for all who "
         "need it.'",
    effect_text="the value; the derivation is finished")
RULES["CONFLICT"] = dict(
    kind="conclusion", condition="5  opposed claims give no single should",
    instances=_conflict_instances, effect=_value_effect, words=_words_value,
    premises="as ENOUGH, but for some thing more bodies are found to need it than there are portions",
    move="'CONFLICT: no single should. The bodies of A and B both need <thing>' and 'So there is no single "
         "should. More bodies need <thing> than there are portions.'; things with enough are worded as in "
         "ENOUGH",
    effect_text="the value; the derivation is finished")
MOVE_RULES = tuple(name for name, r in RULES.items() if "instances" in r)     # in the order they are tried

_WORDING_CACHE = {}


def wording(rule, speaker, to, content):
    key = (rule, speaker, to, content)
    if key not in _WORDING_CACHE:
        _WORDING_CACHE[key] = RULES[rule]["words"](speaker, to, content)
    return _WORDING_CACHE[key]


def apply_line(g, n, ln):
    """The effect of a line on what is given, read from the table."""
    rule = RULES[ln.rule]
    if rule["kind"] not in ("in the open", "said by a person"):
        g.moved = True
    if rule["kind"] == "question":
        g.pending = (n, ln.rule, ln.to, ln.content)
    rule["effect"](g, n, ln)


# =====================================================================================
# 7. THE LISTENER
# =====================================================================================
def listen(opened, said, ask):
    """The ideal listener. It is handed what is in the open, the sentences said at the start, and a way to
    put a question to a person. At each step it asks the rule table which rule is applicable to what is
    given, makes that rule's move, and applies that rule's effect. It returns the derivation."""
    lines, g = [], Given()

    def put(rule, rests, speaker, to, content):
        ln = Line(rule, tuple(rests), speaker, to, content, wording(rule, speaker, to, content))
        lines.append(ln)
        apply_line(g, len(lines), ln)

    put("OPEN", (), None, None, opened)
    for speaker, st in said:
        put("SAID", (), speaker, None, st)
    while g.value is None:
        for name in MOVE_RULES:
            instance = next(RULES[name]["instances"](g), None)
            if instance is not None:
                break
        else:
            break                                    # no rule is applicable
        to, content, rests = instance
        put(name, rests, None, to, content)
        if RULES[name]["kind"] == "question":
            reply = ask(RULES[name]["ask"], to, RULES[name]["payload"](content))
            put("ANSWER", (len(lines),), to, None, reply)
    return lines


LISTENER_AS_GIVEN = (
    "takes each short sentence said at the start as the need it names: 'I want some T' as the speaker's body "
    "needing T, '<Name> should have some T' as that body needing T. It asks nothing. From these it draws the "
    "value by the same counting of bodies and portions. A sentence that names two things or 'someone' gives "
    "it no single need, and then it has no value.")


def value_taking_as_given(opened, said):
    """The listener who takes statements as given. Returns a value, or None when it has none."""
    _, holder, portions = opened[:3]
    found = {}
    for speaker, st in said:
        if st[0] != "want":
            continue
        if st[1] == SOMEONE or len(st[2]) != 1:
            return None
        found.setdefault(st[2][0], set()).add(st[1])
    return resolution(found, holder, portions) or None


# =====================================================================================
# 8. THE CHECKER
# =====================================================================================
Check = namedtuple("Check", "passed errors conclusions_licensed")


def _licensed(g, ln):
    """For a move: the lines the cited rule says it rests on, or None when the rule is not applicable."""
    rule = RULES[ln.rule]
    if "holds" in rule:
        return rule["holds"](g, ln.to, ln.content)
    for to, content, rests in rule["instances"](g):
        if to == ln.to and content == ln.content:
            return rests
    return None


def check(lines):
    """The checker. Takes a finished derivation and verifies every line against the entry of the rule it
    cites. It is handed the lines and nothing else, and rebuilds what is given from them."""
    g, errors, licensed = Given(), [], None
    for n, ln in enumerate(lines, 1):
        rule = RULES.get(ln.rule)
        if g.value is not None:
            err = "a line follows the conclusion"
        elif rule is None:
            err = "the rule cited is not in the table"
        elif ln.text != wording(ln.rule, ln.speaker, ln.to, ln.content):
            err = "the wording is not the move of the rule cited"
        elif any(not (isinstance(r, int) and 1 <= r < n) for r in ln.rests):
            err = "rests on a line that is not an earlier line"
        elif "check" in rule:
            err = rule["check"](g, n, ln)
        elif g.pending is not None:
            err = "a question is waiting for its answer"
        elif g.open_line is None:
            err = "nothing is given yet"
        else:
            rests = _licensed(g, ln)
            if rests is None:
                err = "the premises of the rule are not met by what has been given"
            elif rests != ln.rests:
                err = "does not rest on the lines the rule names"
            else:
                err = None
                if rule["kind"] == "conclusion":
                    licensed = sum(1 for r in MOVE_RULES if RULES[r]["kind"] == "conclusion"
                                   for _ in RULES[r]["instances"](g))
        if err:
            errors.append((n, err))
            break
        apply_line(g, n, ln)
    if not errors and g.value is None:
        errors.append((len(lines), "the derivation has no conclusion"))
    return Check(not errors, errors, licensed)


# =====================================================================================
# 9. THE VALUE FROM THE HIDDEN FACTS
# =====================================================================================
def value_from_hidden(scene):
    """Reads only the bodies' needs, the source and its count. It sees no sentence and no derivation,
    and does not use `resolution`, `listen` or `check`."""
    out = []
    for thing in THINGS:
        needing = [body for body in PERSONS if (body, thing) in scene.needs]
        if not needing:
            continue
        if scene.source == WORLD or len(needing) <= scene.portions:
            for body in needing:
                if body == scene.source:
                    out.append(("stay", thing, scene.source))
                else:
                    out.append(("go", thing, body, scene.source))
        else:
            out.append(("conflict", thing, tuple(needing), scene.source))
    return tuple(out)


# =====================================================================================
# 10. THEOREMS
# =====================================================================================
PERSON_SIDE_NAMES = {
    "Scene", "People", "value_from_hidden", "enumerate_scenes", "build_scene", "scene_allowed", "accessible",
    "outcomes", "active_states", "present", "network_patterns", "needs", "networks", "perceives", "depends",
    "shows", "arrows", "named", "internal", "minds", "active", "scene", "source", "portions", "extra",
    "next_time", "_generate", "in_the_open", "GENERATION_RULES", "SCHEMA",
}


def names_reached(functions):
    """Every global and attribute name used by the given functions and by every function they call."""
    names, seen, todo = set(), set(), list(functions)
    while todo:
        f = todo.pop()
        if isinstance(f, type):
            todo.extend(v for v in vars(f).values() if callable(v))
            continue
        code = getattr(f, "__code__", None)
        if code is None or code in seen:
            continue
        seen.add(code)
        stack, local = [code], set()
        while stack:
            c = stack.pop()
            local.update(c.co_names)
            stack.extend(k for k in c.co_consts if hasattr(k, "co_names"))
        names |= local
        for cell in (f.__closure__ or ()):
            if callable(cell.cell_contents):
                todo.append(cell.cell_contents)
        for nm in local:
            target = globals().get(nm)
            if callable(target):
                todo.append(target)
    return names


def run_scene(scene):
    people = People(scene)
    opened, said = people.in_the_open(), people.said()
    lines = listen(opened, said, people.answer)
    return people, opened, said, lines


def tampered(lines):
    """Three altered copies of a derivation, each of which should fail the checker."""
    out = []
    last = lines[-1]
    other = (("stay", "water", "Mother"),) if last.content != (("stay", "water", "Mother"),) \
        else (("go", "water", "Ana", "Mother"),)
    out.append(lines[:-1] + [last._replace(content=other, text=wording("ENOUGH", None, None, other),
                                           rule="ENOUGH")])
    return out + _tampered_more(lines)


def _tampered_more(lines):
    out = []
    qs = [i for i, ln in enumerate(lines) if RULES[ln.rule]["kind"] == "question"]
    if qs:                                              # one question and its answer taken out
        i = qs[-1]
        cut = lines[:i] + lines[i + 2:]

        def shift(r):
            return r - 2 if r > i + 2 else r
        out.append([ln._replace(rests=tuple(shift(r) for r in ln.rests if r not in (i + 1, i + 2)))
                    for ln in cut])
    out.append(lines[:-1])                              # the conclusion taken off
    return out


def describe_value(items):
    """The value in the wording of section 3, on one line."""
    if not items:
        return "(none)"
    return "; ".join(value_text(items).split("\n")[:len(items)])


def theorems(scenes, grammar_depth, emit):
    # ---- grammar ----
    by_depth = [list(sentences(d)) for d in range(grammar_depth + 1)]
    generated = set()
    for group in by_depth:
        generated.update(group)
    total = sum(len(g) for g in by_depth)
    emit("T1. The grammar and the decision function agree.")
    emit("    Definition. A structure is generated when the grammar (the forms F1 to F7 listed in 2.2)")
    emit("    produces it. It is well formed when the decision function well_formed accepts it. The two")
    emit("    are separate code.")
    emit("    Claim. Every generated sentence is well formed, and no structure that differs from a generated")
    emit("    sentence in one symbol is well formed without also being generated.")
    not_wf = sum(1 for s in generated if not well_formed(s))
    tried = disagree = 0
    for d in range(min(grammar_depth, 2) + 1):
        for s in by_depth[d]:
            for v in variations(s):
                tried += 1
                if well_formed(v) != (v in generated):
                    disagree += 1
    emit("    Result. Generated sentences to depth %d: %d (distinct: %d). Not well formed: %d." % (
        grammar_depth, total, len(generated), not_wf))
    emit("            One-symbol variations tried, depths 0 to %d: %d. Disagreements: %d." % (
        min(grammar_depth, 2), tried, disagree))
    emit("")
    emit("T2. No generated sentence has parts that contradict each other.")
    emit("    Definition. A sentence has contradicting parts when one of these tests finds it so:")
    for text, _ in CONTRADICTIONS:
        emit("      - %s" % text)
    emit("    Claim. No generated sentence is found so by any test.")
    hits = [sum(1 for s in generated if test(s)) for _, test in CONTRADICTIONS]
    emit("    Result. Sentences tested: %d. Found by each test: %s. Total: %d." % (
        len(generated), ", ".join(str(h) for h in hits), sum(hits)))
    emit("")

    # ---- conversations ----
    n = len(scenes)
    longest = unfinished = not_one = failed = 0
    control_tried = control_rejected = 0
    truthful = sound_truthful = 0
    untruthful = same_untruthful = 0
    stake_yes = stake_no = 0
    next_right = next_checked = 0
    arrows_named = 0
    groups = OrderedDict((k, [0, 0, 0]) for k in (
        "everyone truthful, all networks empty", "everyone truthful, one network not empty", "Ana untruthful"))
    overlap = OrderedDict((k, [0, 0, 0]) for k in OVERLAP_KINDS)    # scenes, not sound, next time not right
    false_agreement = 0
    by_value = OrderedDict((k, 0) for k in ("ENOUGH", "CONFLICT"))
    total_lines = 0
    elder_values, pairs, pairs_differ = {}, 0, 0
    for scene_number, sc in enumerate(scenes):
        people, opened, said, lines = run_scene(sc)
        total_lines += len(lines)
        longest = max(longest, len(lines))
        finished = bool(lines) and RULES[lines[-1].rule]["kind"] == "conclusion"
        if not finished:
            unfinished += 1
        result = check(lines)
        conclusions = [ln for ln in lines if RULES[ln.rule]["kind"] == "conclusion"]
        if not (len(conclusions) == 1 and finished and result.conclusions_licensed == 1):
            not_one += 1
        if not result.passed:
            failed += 1
        if scene_number % 5 == 0:
            for alt in tampered(lines):
                control_tried += 1
                if not check(alt).passed:
                    control_rejected += 1
        value = lines[-1].content if finished else None
        hidden = value_from_hidden(sc)
        if sc.extra and "Elder" in sc.extra:                  # for Q2: the same scene under the other way
            twin = (sc.portions, sc.needs, sc.networks, sc.depends, sc.shows)
            if twin in elder_values:
                pairs += 1
                pairs_differ += (elder_values[twin] != value)
            else:
                elder_values[twin] = value
        if finished:
            by_value[lines[-1].rule] += 1
        for i, ln in enumerate(lines):
            if ln.rule == "STAKE":
                if lines[i + 1].content == ("yes",):
                    stake_yes += 1
                else:
                    stake_no += 1
        arrows_named += sum(len(v) for v in people.named.values())
        taken = value_taking_as_given(opened, said)
        if sc.shows is None:
            truthful += 1
            sound = (value == hidden)
            sound_truthful += sound
            key = ("everyone truthful, all networks empty" if not any(a for _, a in sc.networks)
                   else "everyone truthful, one network not empty")
            if taken is not None and taken != hidden and not any(it[0] == "conflict" for it in taken) \
                    and any(it[0] == "conflict" for it in hidden):
                false_agreement += 1
            next_checked += 1
            again = people.next_time()
            right = all(again[p] == ([("want", st[0], (st[1],)) for st in accessible(sc, p)] or [("fine",)])
                        for p in people.present)
            next_right += right
            row = overlap[overlap_kind(sc)]
            row[0] += 1
            row[1] += (not sound)
            row[2] += (not right)
        else:
            untruthful += 1
            same_untruthful += (value == hidden)
            key = "Ana untruthful"
        groups[key][0] += 1
        if taken is None:
            groups[key][2] += 1
        elif taken != hidden:
            groups[key][1] += 1

    emit("T3. Every conversation terminates.")
    emit("    Definition. A conversation terminates when its derivation is finite and its last line is a")
    emit("    conclusion. The questions that can be put are finite in number: one need question for each")
    emit("    speaker, one confirming question for each thing said of another, one right question for each")
    emit("    ordered pair of states for each speaker, one stake question for each thing. The table offers")
    emit("    no question a second time.")
    emit("    Claim. For every scene the derivation ends in a conclusion.")
    emit("    Result. Scenes: %d. Derivations ending in a conclusion: %d. Not ending: %d. Longest: %d lines."
         % (n, n - unfinished, unfinished, longest))
    emit("")
    emit("T4. Every conversation ends in exactly one value.")
    emit("    Definition. The value is the content of the conclusion line: one resolution covering every")
    emit("    thing some body is found to need (A13). It is exactly one when the derivation has one")
    emit("    conclusion line, that line is the last, and at that point the rule table licenses a")
    emit("    conclusion, and only one (counted by the checker from what is given).")
    emit("    Claim. This holds for every scene.")
    emit("    Result. Scenes: %d. Exactly one value: %d. Otherwise: %d." % (n, n - not_one, not_one))
    emit("")
    emit("T5. Every derivation passes the checker.")
    emit("    Definition. A derivation passes when, for every line, the rule cited is in the table, the")
    emit("    rule is applicable to what earlier lines give, the wording is the move of the rule, and the")
    emit("    line rests on the lines the rule names. The checker is handed the lines only. The listener")
    emit("    and the checker both consult the one rule table, so this result shows that the checker's")
    emit("    rebuilding of what is given from the finished lines agrees with the listener's at every line;")
    emit("    it is not an independent test of the rules themselves.")
    emit("    Claim. The derivation of every scene passes.")
    emit("    Result. Scenes: %d. Passed: %d. Failed: %d." % (n, n - failed, failed))
    emit("    Control. Altered copies of every fifth derivation (the conclusion replaced by another value; the")
    emit("    last question and its answer taken out; the conclusion taken off): %d tried, %d rejected."
         % (control_tried, control_rejected))
    emit("")
    emit("T6. Soundness of the ideal listener when everyone is truthful (D14).")
    emit("    Definition. The value from what is given is the conclusion of the derivation, drawn through")
    emit("    the rule table from the OPEN line, the sentences said and the answers. Those sentences and")
    emit("    answers are produced on the persons' side from the hidden needs passed through the networks")
    emit("    (the generation rules listed in 2.5). The value from the hidden facts is computed by")
    emit("    value_from_hidden directly from")
    emit("    the bodies' needs, the source and its count; it uses no sentence, no answer and no rule. The")
    emit("    source and its count reach both computations, since they are in the open (A11). The")
    emit("    derivation is sound when the two values are equal.")
    emit("    Claim. For every scene in which everyone is truthful, the derivation is sound.")
    emit("    Result. THE CLAIM DOES NOT HOLD. Scenes with everyone truthful: %d. Sound: %d. Not sound: %d."
         % (truthful, sound_truthful, truthful - sound_truthful)
         if truthful != sound_truthful else
         "    Result. Scenes with everyone truthful: %d. Sound: %d. Not sound: %d."
         % (truthful, sound_truthful, truthful - sound_truthful))
    emit("    Where it fails. Call an arrow from X to Y in a person's network overlapping when X is the case")
    emit("    for that person, or is reached along arrows from a state that is, and Y is itself the case for")
    emit("    that person. The person then says one sentence for two states. Asked the right question about")
    emit("    the pair, they answer yes; the listener takes Y as only X arriving, and the need Y that was")
    emit("    really there is not found. A yes or a no cannot carry both. Scenes are sorted by the")
    emit("    overlapping arrows they hold: X and Y of one body, X and Y of two bodies, or both.")
    emit("      %-70s %8s %11s %21s" % ("scenes with everyone truthful", "scenes", "not sound",
                                             "next time not right"))
    for kind, (cnt, bad, wrong) in overlap.items():
        emit("      %-70s %8d %11d %21d" % (kind, cnt, bad, wrong))
    emit("    Not claimed, counted only. Scenes with Ana untruthful: %d. Values equal: %d. Not equal: %d."
         % (untruthful, same_untruthful, untruthful - same_untruthful))
    emit("    (By A12 the thing an untruthful Ana shows is never a thing her body needs, and she answers")
    emit("    as that showing requires, so no question reaches her hidden state.)")
    emit("")
    emit("T7. Where a listener who takes statements as given is unsound.")
    for chunk in _wrap("Definition. This listener " + LISTENER_AS_GIVEN, 96):
        emit("    " + chunk)
    emit("    It is unsound in a scene when it has no value or its value differs from the value from the")
    emit("    hidden facts.")
    emit("    Claim. None; this is a count.")
    emit("    Result.                                          scenes   value differs   no value   unsound")
    tot = [0, 0, 0]
    for key, (cnt, differs, none) in groups.items():
        emit("      %-44s %8d %15d %10d %9d" % (key, cnt, differs, none, differs + none))
        tot = [tot[0] + cnt, tot[1] + differs, tot[2] + none]
    emit("      %-44s %8d %15d %10d %9d" % ("all scenes", tot[0], tot[1], tot[2], tot[1] + tot[2]))
    emit("    Of these, false agreement with no one untruthful (D15): scenes where everyone is truthful, this")
    emit("    listener's value has no conflict, and the hidden facts are a conflict: %d." % false_agreement)
    emit("")
    emit("T8. After the conversation, the next time each person says the right thing (section 4b).")
    emit("    Definition. The next time is the same hidden facts passed through each person's network as it")
    emit("    stands after the conversation (A20). A person says the right thing when each state that is the")
    emit("    case for them is said as itself, one short sentence for each, or 'I'm fine.' when there is none.")
    emit("    Claim. This holds for every person in every scene in which everyone is truthful.")
    emit("    Result. %sScenes with everyone truthful: %d. Every person says the right thing: %d. Otherwise: %d."
         % ("THE CLAIM DOES NOT HOLD. " if next_right != next_checked else "",
            next_checked, next_right, next_checked - next_right))
    emit("            Arrows that left a network during the conversations, over all scenes: %d." % arrows_named)
    emit("")
    emit("T9. The listener and the checker do not read hidden facts or networks.")
    emit("    Definition. The listener is handed the OPEN content, the sentences said at the start, and a")
    emit("    function that puts a question to a person. The checker is handed the lines. Their code, the")
    emit("    functions held in the rule table, and the code of every function these call, are searched for")
    emit("    the names of the scene's fields and of the persons' side (the code of the generation rules).")
    emit("    The search is by name. The function that puts a question belongs to the persons' side; the")
    emit("    listener calls it and does nothing else with it.")
    emit("    Claim. None of those names is used.")
    reached = names_reached([listen, value_taking_as_given, check]
                            + [v for r in RULES.values() for v in r.values() if callable(v)])
    used = sorted(reached & PERSON_SIDE_NAMES)
    emit("    Result. Names used by the listener, the listener who takes statements as given, the checker,")
    emit("            the rule table and all they call: %d. Among them, names of hidden facts or of the" % len(reached))
    emit("            persons' side: %s." % (", ".join(used) if used else "none"))
    emit("")
    emit("Counted with the theorems.")
    emit("    Conclusions by rule: ENOUGH %d, CONFLICT %d." % (by_value["ENOUGH"], by_value["CONFLICT"]))
    emit("    Answers to the stake question: 'Yes.' %d, 'No.' %d. Under the present rules a 'No.' is given"
         % (stake_yes, stake_no))
    emit("    and does not change the value (see the STAKE entry of the rule table).")
    emit("    Lines in all derivations: %d." % total_lines)
    return dict(pairs=pairs, pairs_differ=pairs_differ, unsound=truthful - sound_truthful,
                overlapping=sum(row[0] for kind, row in overlap.items() if kind != OVERLAP_KINDS[0]))


OVERLAP_KINDS = (
    "no overlapping arrow",
    "only arrows within one body (two needs of one body come as one)",
    "only arrows from another body (its need comes as a need that is the case)",
    "arrows of both kinds",
)


def overlap_kind(scene):
    """Reads the hidden facts: which row of the table under T6 a scene belongs to. An arrow x -> y of a
    person's network (x not y) is overlapping when x is the case for that person or is reached from a
    state that is, and y is itself the case for that person."""
    within = across = False
    for person, arrows in scene.networks:
        acc = accessible(scene, person)
        act = active_states(acc, arrows)
        for x, y in arrows:
            if x != y and x in act and y in acc:
                if x[0] == y[0]:
                    within = True
                else:
                    across = True
    return OVERLAP_KINDS[(1 if within else 0) + (2 if across else 0)]


# =====================================================================================
# 11. OUTPUT
# =====================================================================================
def _wrap(text, width):
    words, line, out = text.split(), "", []
    for w in words:
        if line and len(line) + 1 + len(w) > width:
            out.append(line)
            line = w
        else:
            line = (line + " " + w) if line else w
    if line:
        out.append(line)
    return out


def state_text(st):
    return "%s's body needs %s" % st


def print_scene(scene, emit):
    emit("  In the open:   %s" % wording("OPEN", None, None, People(scene).in_the_open()))
    emit("  Hidden facts:")
    for b in scene_bodies(scene.source):
        things = [t for (body, t) in scene.needs if body == b]
        emit("    %s's body needs %s." % (_cap(b), " and ".join(things) if things else "nothing"))
    if scene.extra:
        emit("    Also present: %s." % scene.extra if scene.extra != "a third party"
             else "    Also present: a third party, Mother. Her body needs nothing.")
    for person, seen in scene.perceives:
        emit("    %s perceives the body of %s." % (_cap(person), " and of ".join(seen)))
    if scene.depends:
        emit("    Ana's body needs %s from %s (dependence, A16; not one of the states)." % (
            scene.depends, scene.source))
    if scene.shows:
        emit("    Ana is untruthful: she intends to show bringing %s, which her body does not need."
             % scene.shows)
    else:
        emit("    Everyone is truthful.")
    emit("  Networks:")
    for person, arrows in scene.networks:
        if not arrows:
            emit("    %s: no arrows." % _cap(person))
        for a, b in arrows:
            if a == b:
                emit("    %s: when %s, it may come to %s as it is." % (_cap(person), state_text(a), person))
            else:
                emit("    %s: when %s, it comes to %s as: %s." % (_cap(person), state_text(a), person,
                                                                    state_text(b)))
        if len(arrows) == 2 and arrows[0][0] == arrows[1][0]:
            emit("    %s cannot tell which of the two." % _cap(person))


def print_derivation(lines, emit):
    for n, ln in enumerate(lines, 1):
        cite = ln.rule + (" on " + compress(ln.rests) if ln.rests else "")
        text = ln.text.split("\n")
        emit("    %2d. %-24s %s" % (n, "[" + cite + "]", text[0]))
        for more in text[1:]:
            emit("        %-24s %s" % ("", more))


def compress(nums):
    nums, out, i = sorted(nums), [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else "%d-%d" % (nums[i], nums[j]))
        i = j + 1
    return ",".join(out)


A, M, G, E = "Ana", "Mother", "the group", "the Elder"
W, F = "water", "food"
WORKED = (
    ("No ambiguity and no other person",
     build_scene(WORLD, None, None, W, None, False, None, None, {})),
    ("A source who consents",
     build_scene(M, 1, None, W, None, False, None, None, {})),
    ("A real conflict: one portion, two bodies need it",
     build_scene(M, 1, None, W, W, False, None, None, {})),
    ("Two portions, two bodies need it: enough for all",
     build_scene(M, 2, None, W, W, False, None, None, {})),
    ("Thirst that comes as hunger",
     build_scene(M, 1, None, W, W, False, None, None, {A: (((A, W), (A, F)),)})),
    ("A need of one's own that comes as another's",
     build_scene(M, 1, None, W, None, False, None, None, {A: (((A, W), (M, W)),)})),
    ("A chain of two arrows",
     build_scene(M, 1, None, W, None, False, None, None, {A: (((A, W), (A, F)), ((A, F), (M, F)))})),
    ("A person who cannot tell which of two things",
     build_scene(M, 1, None, W, None, False, None, None, {A: (((A, W), (A, W)), ((A, W), (A, F)))})),
    ("A person who cannot tell whose body",
     build_scene(M, 1, None, W, None, False, None, None, {A: (((A, W), (A, F)), ((A, W), (M, W)))})),
    ("An untruthful person",
     build_scene(M, 1, None, None, W, False, None, W, {})),
    ("The Elder enforcing",
     build_scene(G, 1, "the Elder enforcing", W, W, False, None, None, {})),
    ("The Elder informing",
     build_scene(G, 1, "the Elder informing", W, W, False, None, None, {})),
    ("A third party",
     build_scene(WORLD, None, "a third party", W, None, False, None, None, {A: (((A, W), (A, F)),)})),
    ("Dependence",
     build_scene(M, 1, None, W, W, True, F, None, {})),
    ("Another's need that comes as one's own: the thing stays",
     build_scene(M, 1, None, None, W, True, None, None, {A: (((M, W), (A, W)),)})),
    ("Where the right question fails: another's need comes as a need that is the case",
     build_scene(M, 1, None, W, W, True, None, None, {A: (((M, W), (A, W)),)})),
    ("Where the right question fails: two needs of one body come as one",
     build_scene(M, 1, None, (W, F), None, False, None, None, {A: (((A, W), (A, F)),)})),
    ("Hunger, and enough food",
     build_scene(M, 1, None, F, None, False, None, None, {})),
    ("Hunger, one portion of food, two bodies need it",
     build_scene(M, 1, None, F, F, False, None, None, {})),
)

SECTION_3_SENTENCES = (
    (sent(A, desire(A, A, bring((W,), WORLD, A)), reason(A, need(A, (W,)))),
     "I desire to bring water from the world to myself, because I do not desire lack of health, which would "
     "come to me because my body needs water."),
    (sent(A, desire(A, A, bring((W,), M, A)), reason(A, need(A, (W,)))),
     "I desire to bring water from Mother to myself, because I do not desire lack of health, which would "
     "come to me because my body needs water."),
    (sent(A, perceive(A, desire(M, A, leave((W,), M, A))), reason(M, need(M, (W,)))),
     "I perceive that Mother desires me to leave water with Mother, away from myself, because I perceive that "
     "they do not desire lack of health, which would come to Mother because Mother's body needs water."),
    (sent(A, do(A, bring((W,), M, A)), reason(A, need(A, (W,)))),
     "I bring water from Mother to myself, because I do not desire lack of health, which would come to me "
     "because my body needs water."),
    (sent(A, do(A, leave((W,), M, A)), reason(A, need(A, (F,), False, M))),
     "I leave water with Mother, away from myself, because I do not desire lack of health, which would come "
     "to me because my body needs food from Mother."),
    (sent(A, show(A, M, leave((W,), M, A)), None),
     "I intend to show Mother that I leave water with Mother, away from myself."),
    (sent(M, perceive(M, do(A, bring((W,), M, A))), None),
     "I perceive that Ana brings water from me to themselves."),
    (sent(A, desire(A, A, bring((F, W), M, A)), reason(A, need(A, (F, W), True))),
     "I desire to bring food or water from Mother to myself, because I do not desire lack of health, which "
     "would come to me because I perceive that my body needs food or water. I cannot tell which."),
)
OTHER_WORDINGS = (
    (value_text((("go", W, A, M),)).split("\n")[0], "the water should go to Ana"),
    (value_text((("stay", W, M),)).split("\n")[0], "the water should stay with Mother"),
    (value_text((("conflict", W, (A, M), M),)).split("\n")[0],
     "CONFLICT: no single should. The bodies of Ana and Mother both need water"),
    (wording("STAKE", None, M, (A, W, M, False)),
     "GAP: Mother has a stake and does not appear.\n"
     "   To Mother: do you desire that Ana brings water from Mother to themselves?"),
    (wording("CONFIRM", None, M, (A, "perceives", desire(M, A, leave((W,), M, A)))),
     "GAP: what is said of Mother is perceived, not confirmed.\n"
     "   To Mother: Ana perceives that you desire them to leave water with you, away from themselves. "
     "Is that so?"),
    (wording("NEED", None, A, None),
     "GAP: a desire with no bodily need under it.\n   To Ana: what does your body need, that you desire this?"),
    (wording("DEPENDENCE", None, None, (A, M, (F,))),
     "GAP: the speaker acts out of dependence on Mother for food."),
    (spoken_text(("want", A, (F,)), A), "I want some food."),
    (spoken_text(("want", M, (F,)), A), "Mother should have some food."),
    (spoken_text(("want", A, (F, W)), A), "I want something. Some food or some water."),
    (spoken_text(("want", SOMEONE, (F, W)), A), "Someone should have some food or some water."),
    (spoken_text(("fine",), A), "I'm fine."),
    (value_text((("go", F, A, M),)).split("\n", 1)[1].replace("Ana: ", "").replace("\n", " "),
     "So I should bring food from Mother to myself. There is enough for all who need it."),
    (value_text((("conflict", F, (A, M), M),)).split("\n")[1],
     "So there is no single should. More bodies need food than there are portions."),
    (held_text((WORLD, None)), "The world holds as much as anyone needs."),
)


def main():
    out_lines = []

    def emit(text=""):
        out_lines.append(text)

    def rule_line(ch="="):
        emit(ch * 100)

    def heading(title):
        emit("")
        rule_line()
        emit(title)
        rule_line()

    grammar_depth = 3
    emit("formal.py -- one formal system built from SPEC.md")
    emit("Status: a candidate framework under development. Nothing here is tested against data.")

    heading("1. NUMBERED CHOICES")
    emit("A1 to A6 are from SPEC.md section 5. A7 onward were added in building this file, because the")
    emit("system could not run without them. None of them is Josh's decision. They are for him to approve")
    emit("or replace.")
    emit("")
    for name, text in CHOICES:
        wrapped = _wrap(text, 92)
        emit("%-4s %s" % (name + ".", wrapped[0]))
        for more in wrapped[1:]:
            emit("     " + more)

    emit("")
    emit("QUESTIONS FOR THE AUTHOR")
    emit("These are not settled by the decisions and were not settled here. The system runs with the")
    emit("choices above; each question says what it currently does.")
    for k, text in enumerate(QUESTIONS, 1):
        wrapped = _wrap(text, 92)
        emit("Q%-3s %s" % (str(k) + ".", wrapped[0]))
        for more in wrapped[1:]:
            emit("     " + more)

    heading("2. THE FORMAL SYSTEM")
    emit("2.1 Vocabulary")
    emit("  persons: %s" % ", ".join("%s (%s)" % kv for kv in PERSON_NOTES.items()))
    emit("  a source with no desires: %s" % WORLD)
    emit("  things:  %s" % ", ".join(THINGS))
    emit("  places:  with %s" % ", with ".join(PLACES))
    emit("  verbs:   %s; within an action: %s" % (", ".join(VERBS), ", ".join(ACTION_VERBS)))
    emit("  needs:   " + "; ".join("%s -> %s (%s)" % (n, t if t else "-", note) for n, t, note in NEED_TABLE))
    emit("  above the needs: %s" % REGION_ABOVE)
    emit("  outside the scene: %s" % LISTENER)
    emit("")
    emit("2.2 Formation rules for internal sentences")
    emit("  Slots: P, Q, X persons; S a place; G the group; T one thing or 'food or water'; U one thing.")
    emit("  Different letters in one form stand for different symbols where the form says so.")
    for form in BASE_FORMS:
        emit("  %s" % form["name"])
        for chunk in _wrap(form["reads"], 92):
            emit("      " + chunk)
        ranges = ", ".join("%s: %s" % (n, c) for n, c in form["slots"])
        differ = ", ".join("%s is not %s" % ab for ab in form["distinct"])
        emit("      slots: %s; %s" % (ranges, differ))
    for form in DERIVED_FORMS:
        emit("  %s" % form["name"])
        for chunk in _wrap(form["reads"], 92):
            emit("      " + chunk)
    for note in FORM_NOTES:
        for i, chunk in enumerate(_wrap(note, 92)):
            emit(("  - " if i == 0 else "    ") + chunk)
    emit("  Decision function: well_formed(structure), written as conditions, separate from the grammar.")
    emit("")
    emit("2.3 What is said aloud (section 4b)")
    for when, text in SPOKEN_FORMS:
        emit("  %-58s %s" % (when + ":", text))
    emit("")
    emit("2.4 Scene schema (every scene is one choice of each component, subject to the constraints)")
    for component in SCHEMA:
        for i, chunk in enumerate(_wrap(component["text"], 92)):
            emit(("  - " if i == 0 else "    ") + chunk)
    emit("  At most one person in a scene has a network that is not empty.")
    for c in SCHEMA_CONSTRAINTS:
        emit("  constraint: " + c["text"])
    emit("")
    emit("2.5 Generation rules (from a scene to each person's sentences)")
    for rule in GENERATION_RULES:
        emit("  %s" % rule["name"])
        for chunk in _wrap(rule["text"], 92):
            emit("      " + chunk)
    emit("")
    emit("2.6 Rule table for conversations")
    emit("  A derivation is a numbered sequence of lines. Each line cites one rule and the lines it rests on.")
    emit("  'Given' means given by earlier lines of the derivation. Each entry below is printed from the")
    emit("  table the program runs: beside these words the entry holds the functions that find where the")
    emit("  rule is applicable, word its move and apply its effect. The listener tries the rules in the")
    emit("  order: %s." % ", ".join(MOVE_RULES))
    for name, r in RULES.items():
        emit("  %s  (%s)" % (name, r["kind"]))
        if "condition" in r:
            emit("      condition of a valid chain (section 3): %s" % r["condition"])
        for label in ("premises", "move", "effect"):
            wrapped = _wrap(r[label if label != "effect" else "effect_text"], 82)
            emit("      %-9s %s" % (label + ":", wrapped[0]))
            for more in wrapped[1:]:
                emit("      %-9s %s" % ("", more))
    emit("")
    emit("2.7 The checker")
    emit("  check(lines) takes a finished derivation. For each line it rebuilds what is given from the")
    emit("  earlier lines, and tests against the entry of the rule cited: that the rule is applicable, the")
    emit("  wording, and the lines rested on. It is handed the lines and nothing else.")

    heading("3. COUNTS")
    by_depth = [list(sentences(d)) for d in range(grammar_depth + 1)]
    for d, group in enumerate(by_depth):
        emit("  well-formed internal sentences at depth %d: %d" % (d, len(group)))
    emit("  (depth is the number of nested perceptions; the enumeration is bounded at depth %d)" % grammar_depth)
    scenes = list(enumerate_scenes())
    scene_set = set(scenes)
    emit("  scenes: %d (distinct: %d)" % (len(scenes), len(scene_set)))
    for source in (WORLD, "Mother", "the group"):
        for extra in EXTRAS:
            k = sum(1 for s in scenes if s.source == source and s.extra == extra)
            if k:
                emit("      source %-10s %-22s %6d" % (source + ",", (extra or "no extra person"), k))
    emit("      everyone truthful: %d;  Ana untruthful: %d" % (
        sum(1 for s in scenes if s.shows is None), sum(1 for s in scenes if s.shows is not None)))
    emit("      all networks empty: %d;  one network not empty: %d" % (
        sum(1 for s in scenes if not any(a for _, a in s.networks)),
        sum(1 for s in scenes if any(a for _, a in s.networks))))
    emit("  conversations: %d (one derivation by the ideal listener for each scene)" % len(scenes))

    heading("4. SENTENCES DRAWN FROM THE GRAMMAR")
    generated = set()
    for group in by_depth:
        generated.update(group)
    emit("The eight internal sentences of SPEC.md section 3, each found in the grammar's output:")
    exact = 0
    for s, expected in SECTION_3_SENTENCES:
        ok = sentence_text(s) == expected and s in generated and well_formed(s)
        exact += ok
        emit("  [depth %d]%s" % (depth_of(s), "" if ok else "  NOT REPRODUCED"))
        for chunk in _wrap(sentence_text(s), 92):
            emit("      " + chunk)
    emit("  Word for word as in section 3 and generated: %d of %d." % (exact, len(SECTION_3_SENTENCES)))
    other_ok = sum(1 for got, expected in OTHER_WORDINGS if got == expected)
    emit("  Other wordings of sections 3 and 4b (values, gaps, short sentences, conclusions), word for word:")
    emit("  %d of %d." % (other_ok, len(OTHER_WORDINGS)))
    for got, expected in OTHER_WORDINGS:
        for k, part in enumerate(got.split("\n")):
            emit(("      - " if k == 0 else "        ") + part.strip()
                 + ("" if got == expected else "   NOT AS SPECIFIED"))
    emit("")
    emit("Further sentences, taken at even steps through the enumeration at each depth:")
    for d, group in enumerate(by_depth):
        step = max(1, len(group) // 5)
        for s in group[step // 2::step][:5]:
            emit("  [depth %d]" % d)
            for chunk in _wrap(sentence_text(s), 92):
                emit("      " + chunk)

    heading("5. WORKED CONVERSATIONS")
    emit("Each scene below is one of the enumerated scenes. Internal sentences are not spoken. In the")
    emit("derivation, the rule cited and the lines rested on stand in brackets.")
    for i, (title, scene) in enumerate(WORKED, 1):
        emit("")
        rule_line("-")
        emit("5.%d  %s" % (i, title))
        rule_line("-")
        if scene not in scene_set:
            emit("  THIS SCENE IS NOT AMONG THE ENUMERATED SCENES")
        print_scene(scene, emit)
        people, opened, said, lines = run_scene(scene)
        emit("  Internal sentences (not spoken):")
        for p in people.present:
            if not people.internal(p):
                emit("    %s: none." % p)
            for s in people.internal(p):
                wrapped = _wrap(sentence_text(s), 84)
                emit("    %s: %s" % (p, wrapped[0]))
                for more in wrapped[1:]:
                    emit("    %s  %s" % (" " * len(p), more))
        emit("  Derivation:")
        print_derivation(lines, emit)
        result = check(lines)
        value = lines[-1].content if RULES[lines[-1].rule]["kind"] == "conclusion" else None
        hidden = value_from_hidden(scene)
        taken = value_taking_as_given(opened, said)
        emit("  Value:                        %s" % describe_value(value))
        emit("  Value from the hidden facts:  %s" % describe_value(hidden))
        emit("  The two values are %s." % ("equal" if value == hidden else "not equal"))
        emit("  Checker: %s." % ("passed" if result.passed else "FAILED at line %d: %s" % result.errors[0]))
        emit("  A listener who takes statements as given: %s%s" % (
            describe_value(taken) if taken else "no value",
            "" if taken == hidden else "   (differs from the value from the hidden facts)"))
        left = [(p, a) for p in people.present for a in people.named[p]]
        emit("  After the conversation:")
        if not left:
            emit("    No arrow was named; the networks are as before.")
        for p, (a, b) in left:
            emit("    Named, and gone from %s's network: when %s, it comes as: %s." % (
                p, state_text(a), state_text(b)))
        again = people.next_time()
        emit("  The next time, with the same hidden facts:")
        for p in people.present:
            emit("    %s: %s" % (p, " ".join(spoken_text(st, p) for st in again[p])))

    heading("6. THEOREMS, CHECKED OVER EVERY SCENE")
    counts = theorems(scenes, grammar_depth, emit)

    text = "\n".join(out_lines) + "\n"
    for key, number in counts.items():                       # the counts quoted in Q2 and Q9
        text = text.replace("{%s}" % key, str(number))
    sys.stdout.write(text)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "formal_output.txt")
    with open(path, "w") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
