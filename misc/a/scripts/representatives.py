"""Fill the slot table by rule. Candidates are listed here in the open; the rule picks.
Rule: single plain word; not a special case of another candidate; literal for the slot; then the most frequent
in everyday English (Zipf scale from the wordfreq library). Age-of-acquisition norms could not be fetched."""
from wordfreq import zipf_frequency as zf
# X marks a candidate set aside before the frequency step, with the reason
C = {
"1 Sexual": {"person+": ["satisfied X general", "fulfilled X general", "sated"], "person-": ["aroused", "horny", "wanting X general", "frustrated X general", "lustful"],
             "thing+": ["sexy", "attractive", "hot X figurative", "desirable", "arousing"], "thing-": ["unattractive", "repulsive X belongs to disgust"],
             "name": ["desire", "lust", "arousal", "sex"], "means": ["partner", "lover", "mate"], "act": ["sex X noun", "kiss", "touch", "mate"]},
"2 Cleanliness": {"person+": ["clean", "fresh", "washed"], "person-": ["dirty", "filthy X strong form", "grimy", "disgusted", "unwashed"],
             "thing+": ["clean", "pure", "spotless X strong form", "tidy"], "thing-": ["dirty", "disgusting", "filthy X strong form", "gross", "messy", "foul"],
             "name": ["cleanliness", "dirt", "filth", "disgust", "purity"], "means": ["water", "soap", "bath"], "act": ["wash", "clean", "bathe", "scrub"]},
"3 Satiety": {"person+": ["full", "fed", "satisfied X general", "sated", "stuffed X strong form"], "person-": ["hungry", "starving X strong form", "peckish X mild form", "thirsty", "famished X strong form"],
             "thing+": ["delicious", "tasty", "filling", "nourishing", "yummy"], "thing-": ["bland", "inedible", "tasteless", "stale"],
             "name": ["hunger", "satiety", "appetite", "thirst"], "means": ["food", "meal", "drink"], "act": ["eat", "drink", "feed"]},
"4 Excitement": {"person+": ["excited", "thrilled X strong form", "interested", "eager", "curious"], "person-": ["bored", "restless", "listless", "uninterested"],
             "thing+": ["exciting", "interesting", "fun", "thrilling X strong form", "fascinating"], "thing-": ["boring", "dull", "tedious", "monotonous"],
             "name": ["excitement", "boredom", "interest", "fun"], "means": ["play", "game", "adventure", "novelty"], "act": ["play", "explore", "try"]},
"5 Love": {"person+": ["loved", "close", "connected", "cherished"], "person-": ["lonely", "abandoned", "alone", "rejected", "unloved"],
             "thing+": ["dear", "beloved", "lovable", "loving", "kind"], "thing-": ["cold", "distant", "unloving"],
             "name": ["love", "loneliness", "affection", "belonging"], "means": ["company", "friend", "family", "touch"], "act": ["hug", "hold", "love", "visit"]},
"6 Safety": {"person+": ["safe", "secure", "protected", "calm"], "person-": ["afraid", "scared", "frightened", "terrified X strong form", "worried X mild form", "anxious"],
             "thing+": ["safe", "harmless", "secure"], "thing-": ["dangerous", "scary", "frightening", "deadly X strong form", "risky X mild form", "threatening"],
             "name": ["safety", "fear", "danger", "security"], "means": ["shelter", "protection", "home", "refuge"], "act": ["hide", "protect", "escape", "flee", "run"]},
"7 Humour": {"person+": ["amused", "playful", "tickled"], "person-": ["unamused", "serious", "skeptical", "annoyed"],
             "thing+": ["funny", "hilarious X strong form", "amusing", "witty", "comical"], "thing-": ["ridiculous", "absurd", "unfunny", "silly", "lame"],
             "name": ["humour", "humor", "laughter", "ridicule", "fun"], "means": ["joke", "comedy", "game"], "act": ["laugh", "joke", "tease", "play"]},
"8 Beauty": {"person+": ["moved", "charmed", "enchanted", "admiring"], "person-": ["repelled", "unmoved"],
             "thing+": ["beautiful", "pretty", "lovely", "gorgeous X strong form", "elegant"], "thing-": ["ugly", "hideous X strong form", "plain", "unsightly"],
             "name": ["beauty", "ugliness", "elegance"], "means": ["art", "music", "nature"], "act": ["look", "admire", "gaze", "watch", "listen"]},
"9 Amazement": {"person+": ["amazed", "astonished", "awed", "impressed", "surprised"], "person-": ["horrified", "appalled", "shocked", "aghast"],
             "thing+": ["amazing", "incredible", "wonderful", "astonishing", "profound", "deep"], "thing-": ["horrible", "horrific", "terrible", "awful", "appalling"],
             "name": ["amazement", "awe", "wonder", "horror", "insight"], "means": ["discovery", "truth", "mystery"], "act": ["wonder", "discover", "learn", "understand"]},
"10 Sleep": {"person+": ["rested", "awake", "refreshed", "alert"], "person-": ["tired", "sleepy", "exhausted X strong form", "drowsy", "weary"],
             "thing+": ["restful", "relaxing", "quiet"], "thing-": ["tiring", "exhausting X strong form", "draining"],
             "name": ["sleep", "rest", "tiredness", "fatigue"], "means": ["bed", "rest", "night"], "act": ["sleep", "rest", "nap", "wake"]},
}
SL = ["person+", "person-", "thing+", "thing-", "name", "means", "act"]
print("| Pair | " + " | ".join(SL) + " |"); print("|---|" + "---|" * len(SL))
notes = []
for pair, slots in C.items():
    row = []
    for s in SL:
        cands = [(c.split(" X ")[0], c.split(" X ")[1] if " X " in c else None) for c in slots[s]]
        ok = sorted([(zf(w, "en"), w) for w, x in cands if x is None], reverse=True)
        if not ok:
            row.append("(none)"); continue
        best = ok[0]
        run = ok[1] if len(ok) > 1 else None
        cell = best[1]
        if run and best[0] - run[0] < 0.3:
            cell += f" ~ {run[1]}"; notes.append(f"{pair} {s}: {best[1]} {best[0]:.2f} vs {run[1]} {run[0]:.2f}")
        if best[0] < 3.5: cell += " (rare)"
        row.append(cell)
    print(f"| {pair} | " + " | ".join(row) + " |")
print("\nclose calls (within 0.3 on the Zipf scale):"); print("\n".join("  " + n for n in notes))
print("\nall candidate frequencies:")
for pair, slots in C.items():
    for s in SL:
        print(f"  {pair} {s}: " + ", ".join(f"{c.split(' X ')[0]} {zf(c.split(' X ')[0], 'en'):.1f}" + (" [set aside: " + c.split(' X ')[1] + "]" if " X " in c else "") for c in slots[s]))
