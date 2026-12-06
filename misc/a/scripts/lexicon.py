"""Word lists for the nine pairs. Fixed on 2026-12-04 before any transcript was fetched.

Each entry is a regular expression matched against a whole lower-case word.
Adverb intensifiers (terribly, awfully, incredibly, amazingly, horribly) are left out on purpose.
Words with a routine technical sense in mathematics are left out
(satisfy/satisfies, isolated, alone, taste, pretty, interesting, deep).
"""

PAIRS = [
    ("1 sexual pleasure / pain", {
        "pos": [r"pleasur\w*", r"pleasing", r"delight\w*", r"enjoy\w*", r"sexy", r"sexual\w*",
                r"sensual\w*", r"desire[sd]?", r"lust\w*", r"erotic\w*"],
        "neg": [r"pain", r"pains", r"painful\w*", r"hurt\w*", r"ache[sd]?", r"aching", r"agony",
                r"agoniz\w*", r"suffer\w*", r"tortur\w*", r"excruciating"],
    }),
    ("2 cleanliness / dirtiness", {
        "pos": [r"clean", r"cleaner", r"cleanest", r"cleanly", r"cleanliness", r"neat", r"neater",
                r"neatly", r"tidy", r"tidier", r"pure", r"purer", r"purity", r"pristine", r"crisp"],
        "neg": [r"dirty", r"dirtier", r"dirt", r"mess", r"messy", r"messier", r"messiness", r"sloppy",
                r"filth\w*", r"muddy", r"murky", r"grubby", r"impure", r"contaminat\w*", r"polluted"],
    }),
    ("3 satiety / hunger", {
        "pos": [r"satisfied", r"satisfying", r"satisfaction", r"satiat\w*", r"satiety", r"nourish\w*",
                r"delicious", r"tasty", r"feast\w*"],
        "neg": [r"hungry", r"hunger\w*", r"starv\w*", r"appetite\w*", r"crav\w*", r"thirst\w*",
                r"famished"],
    }),
    ("4 excitement / boredom", {
        "pos": [r"excit\w*", r"thrill\w*", r"fun", r"exhilarat\w*", r"stimulating", r"fascinat\w*",
                r"captivat\w*", r"gripping", r"eager\w*"],
        "neg": [r"bored", r"boring", r"boredom", r"dull", r"duller", r"tedious", r"tedium",
                r"monoton\w*", r"dreary", r"mundane", r"uninteresting"],
    }),
    ("5 love / abandonment", {
        "pos": [r"love", r"loved", r"loves", r"loving", r"lover\w*", r"beloved", r"ador\w*", r"fond",
                r"fondness", r"affection\w*", r"cherish\w*", r"belong\w*", r"friendship\w*"],
        "neg": [r"abandon\w*", r"lonely", r"loneliness", r"lonelier", r"rejected", r"rejection\w*",
                r"neglected", r"forsaken", r"solitary", r"solitude", r"heartbr\w*"],
    }),
    ("6 safety / fear of death", {
        "pos": [r"safe", r"safer", r"safely", r"safety", r"secure", r"security", r"comfort",
                r"comfortable", r"comforting", r"reassur\w*", r"protected"],
        "neg": [r"fear\w*", r"afraid", r"scare[sd]?", r"scary", r"frighten\w*", r"terrif\w*",
                r"danger\w*", r"threat\w*", r"anxious", r"anxiet\w*", r"worry", r"worried", r"worries",
                r"worrying", r"dread", r"dreaded", r"panic\w*", r"risk\w*", r"nervous\w*", r"death\w*",
                r"die", r"dies", r"died", r"dying", r"deadly", r"fatal\w*"],
    }),
    ("7 humour / skepticism or anger", {
        "pos": [r"funny", r"funnier", r"humou?r\w*", r"joke[sd]?", r"joking", r"laugh\w*", r"amus\w*",
                r"hilarious", r"comic\w*", r"comedy", r"playful\w*", r"witty"],
        # the second pole is kept as two lists so the two words can be reported apart
        "neg_skeptic": [r"skeptic\w*", r"sceptic\w*", r"doubt\w*", r"suspicious", r"suspicion\w*",
                        r"dubious", r"cynic\w*", r"distrust\w*"],
        "neg_anger": [r"angry", r"anger\w*", r"annoy\w*", r"frustrat\w*", r"irritat\w*", r"furious",
                      r"outrag\w*", r"infuriat\w*", r"rage"],
    }),
    ("8 beauty / disgust", {
        "pos": [r"beaut\w*", r"elegant\w*", r"elegance", r"gorgeous", r"lovely", r"graceful\w*",
                r"aesthetic\w*", r"exquisite"],
        "neg": [r"disgust\w*", r"ugly", r"uglier", r"ugliness", r"gross", r"hideous", r"nasty",
                r"repuls\w*", r"revolting", r"sickening", r"vile", r"yuck\w*"],
    }),
    ("9 amazement / horrified", {
        "pos": [r"amaz(e|ed|es|ing|ement)", r"awe", r"awesome", r"astonish(ed|ing|ment|es)?",
                r"astound(ed|ing|s)?", r"wonderful", r"wonders", r"wonderment", r"marvel\w*",
                r"miracle[s]?", r"miraculous", r"magic\w*", r"incredible", r"unbelievable",
                r"stunn(ed|ing)", r"breathtaking", r"remarkable", r"extraordinary", r"spectacular",
                r"profound", r"sublime", r"mindblowing", r"jaw"],
        "neg": [r"horr\w*", r"terrible", r"awful", r"dreadful", r"appalling", r"monstrous",
                r"monster[s]?", r"nightmar\w*", r"catastroph\w*", r"ghastly", r"atrocious"],
    }),
]

# Reported beside pair 9 as a second variant, never mixed into the main count.
PAIR9_WIDE_POS = [r"insight\w*", r"surpris(e|ed|es|ing)", r"mysterious", r"myster(y|ies)", r"deep"]

# Reported for context only (suggested for pair 4 and set aside by Josh).
INTEREST = [r"interest(ed|ing)?"]
