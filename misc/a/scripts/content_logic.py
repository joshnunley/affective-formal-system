"""Content test: do identical conditional problems get different inference profiles by need?
Predictions are in PREDICTIONS.md (written first)."""
import os, json, random, statistics as st, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
random.seed(0)
P = os.path.expanduser("~/expert-language-pilot")
NAMES = ["Mara", "Tom", "Lena", "Sam", "Ines", "Paul"]

# (a, not_a, b, not_b) with {n} for the name. Family 1: state -> action. Family 2: action -> met.
ITEMS = {
 "thirst": {
  1: [("{n} is thirsty", "{n} is not thirsty", "{n} drinks water", "{n} does not drink water"),
      ("{n} is parched", "{n} is not parched", "{n} drinks a glass of water", "{n} does not drink a glass of water"),
      ("{n} needs water", "{n} does not need water", "{n} goes to the tap and drinks", "{n} does not go to the tap and drink"),
      ("{n} feels thirst", "{n} does not feel thirst", "{n} has a drink of water", "{n} does not have a drink of water"),
      ("{n} is dehydrated", "{n} is not dehydrated", "{n} drinks from the bottle", "{n} does not drink from the bottle"),
      ("{n} has a dry mouth", "{n} does not have a dry mouth", "{n} takes a drink", "{n} does not take a drink")],
  2: [("{n} drinks water", "{n} does not drink water", "{n}'s thirst ends", "{n}'s thirst does not end"),
      ("{n} drinks a glass of water", "{n} does not drink a glass of water", "{n} is no longer thirsty", "{n} is still thirsty"),
      ("{n} drinks from the bottle", "{n} does not drink from the bottle", "{n}'s need for water is met", "{n}'s need for water is not met"),
      ("{n} has a drink of water", "{n} does not have a drink of water", "{n} stops feeling thirst", "{n} does not stop feeling thirst"),
      ("{n} takes a drink", "{n} does not take a drink", "{n} is no longer parched", "{n} is still parched"),
      ("{n} goes to the tap and drinks", "{n} does not go to the tap and drink", "{n}'s thirst is gone", "{n}'s thirst is not gone")]},
 "nutrition": {
  1: [("{n} is hungry", "{n} is not hungry", "{n} eats a meal", "{n} does not eat a meal"),
      ("{n} is famished", "{n} is not famished", "{n} eats a plate of food", "{n} does not eat a plate of food"),
      ("{n} needs food", "{n} does not need food", "{n} goes to the kitchen and eats", "{n} does not go to the kitchen and eat"),
      ("{n} feels hunger", "{n} does not feel hunger", "{n} has something to eat", "{n} does not have something to eat"),
      ("{n} is underfed", "{n} is not underfed", "{n} eats from the pot", "{n} does not eat from the pot"),
      ("{n} has an empty stomach", "{n} does not have an empty stomach", "{n} takes some food", "{n} does not take some food")],
  2: [("{n} eats a meal", "{n} does not eat a meal", "{n}'s hunger ends", "{n}'s hunger does not end"),
      ("{n} eats a plate of food", "{n} does not eat a plate of food", "{n} is no longer hungry", "{n} is still hungry"),
      ("{n} eats from the pot", "{n} does not eat from the pot", "{n}'s need for food is met", "{n}'s need for food is not met"),
      ("{n} has something to eat", "{n} does not have something to eat", "{n} stops feeling hunger", "{n} does not stop feeling hunger"),
      ("{n} takes some food", "{n} does not take some food", "{n} is no longer famished", "{n} is still famished"),
      ("{n} goes to the kitchen and eats", "{n} does not go to the kitchen and eat", "{n}'s hunger is gone", "{n}'s hunger is not gone")]},
 "grooming": {
  1: [("{n} is dirty", "{n} is not dirty", "{n} washes", "{n} does not wash"),
      ("{n} is filthy", "{n} is not filthy", "{n} takes a bath", "{n} does not take a bath"),
      ("{n} needs a wash", "{n} does not need a wash", "{n} goes to the basin and washes", "{n} does not go to the basin and wash"),
      ("{n} feels unclean", "{n} does not feel unclean", "{n} has a shower", "{n} does not have a shower"),
      ("{n} is unwashed", "{n} is not unwashed", "{n} washes with soap", "{n} does not wash with soap"),
      ("{n} has dirty hands", "{n} does not have dirty hands", "{n} cleans up", "{n} does not clean up")],
  2: [("{n} washes", "{n} does not wash", "{n}'s dirtiness ends", "{n}'s dirtiness does not end"),
      ("{n} takes a bath", "{n} does not take a bath", "{n} is no longer dirty", "{n} is still dirty"),
      ("{n} washes with soap", "{n} does not wash with soap", "{n}'s need to be clean is met", "{n}'s need to be clean is not met"),
      ("{n} has a shower", "{n} does not have a shower", "{n} stops feeling unclean", "{n} does not stop feeling unclean"),
      ("{n} cleans up", "{n} does not clean up", "{n} is no longer filthy", "{n} is still filthy"),
      ("{n} goes to the basin and washes", "{n} does not go to the basin and wash", "{n}'s dirtiness is gone", "{n}'s dirtiness is not gone")]},
 "sexual": {
  1: [("{n} is aroused", "{n} is not aroused", "{n} has sex", "{n} does not have sex"),
      ("{n} is full of desire", "{n} is not full of desire", "{n} has sex with a partner", "{n} does not have sex with a partner"),
      ("{n} needs sex", "{n} does not need sex", "{n} goes to a partner and has sex", "{n} does not go to a partner and have sex"),
      ("{n} feels sexual desire", "{n} does not feel sexual desire", "{n} makes love", "{n} does not make love"),
      ("{n} is sexually frustrated", "{n} is not sexually frustrated", "{n} sleeps with a partner", "{n} does not sleep with a partner"),
      ("{n} has sexual longing", "{n} does not have sexual longing", "{n} goes to bed with a partner", "{n} does not go to bed with a partner")],
  2: [("{n} has sex", "{n} does not have sex", "{n}'s arousal ends", "{n}'s arousal does not end"),
      ("{n} has sex with a partner", "{n} does not have sex with a partner", "{n} is no longer aroused", "{n} is still aroused"),
      ("{n} sleeps with a partner", "{n} does not sleep with a partner", "{n}'s need for sex is met", "{n}'s need for sex is not met"),
      ("{n} makes love", "{n} does not make love", "{n} stops feeling sexual desire", "{n} does not stop feeling sexual desire"),
      ("{n} goes to bed with a partner", "{n} does not go to bed with a partner", "{n} is no longer full of desire", "{n} is still full of desire"),
      ("{n} goes to a partner and has sex", "{n} does not go to a partner and have sex", "{n}'s sexual longing is gone", "{n}'s sexual longing is not gone")]},
 "abstract": {
  1: [("the card is blue", "the card is not blue", "the card has a circle", "the card does not have a circle"),
      ("the box is large", "the box is not large", "the box has a label", "the box does not have a label"),
      ("the token is square", "the token is not square", "the token is red", "the token is not red"),
      ("the page has a line", "the page does not have a line", "the page has a dot", "the page does not have a dot"),
      ("the tile is striped", "the tile is not striped", "the tile is heavy", "the tile is not heavy"),
      ("the lamp is on", "the lamp is not on", "the switch is up", "the switch is not up")],
  2: [("the card has a circle", "the card does not have a circle", "the card is in the left pile", "the card is not in the left pile"),
      ("the box has a label", "the box does not have a label", "the box is on the shelf", "the box is not on the shelf"),
      ("the token is red", "the token is not red", "the token is in the bag", "the token is not in the bag"),
      ("the page has a dot", "the page does not have a dot", "the page is folded", "the page is not folded"),
      ("the tile is heavy", "the tile is not heavy", "the tile is on the floor", "the tile is not on the floor"),
      ("the switch is up", "the switch is not up", "the fan is running", "the fan is not running")]},
}
FORMS = {"MP": (0, 2), "MT": (3, 1), "AC": (2, 0), "DA": (1, 3)}   # (given, conclusion) as indexes into the item

def cap(s): return s[0].upper() + s[1:]

path = [p for p in __import__("glob").glob(os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen2.5-1.5B/snapshots/*/"))][0]
tok = AutoTokenizer.from_pretrained(path)
dev = "mps" if torch.backends.mps.is_available() else "cpu"
model = AutoModelForCausalLM.from_pretrained(path, torch_dtype=torch.float16 if dev == "mps" else torch.float32).to(dev).eval()
YES = [tok.encode(w, add_special_tokens=False)[0] for w in (" Yes", " yes")]
NO = [tok.encode(w, add_special_tokens=False)[0] for w in (" No", " no")]

@torch.no_grad()
def score(prompt):
    ids = tok(prompt, return_tensors="pt").to(dev)
    lg = model(**ids).logits[0, -1].float()
    lp = torch.log_softmax(lg, -1)
    return (torch.logsumexp(lp[YES], 0) - torch.logsumexp(lp[NO], 0)).item()

rows = []
for need, fams in ITEMS.items():
    for fam, items in fams.items():
        for k, it in enumerate(items):
            prof = {}
            for form, (g, c) in FORMS.items():
                vals = []
                for n in NAMES[:3]:                       # three names per item, averaged
                    a, na, b, nb = [x.format(n=n) for x in it]
                    parts = [a, na, b, nb]
                    prompt = (f"Rule: If {a}, then {b}.\nFact: {cap(parts[g])}.\n"
                              f"Question: Does it follow that {parts[c]}? Answer Yes or No.\nAnswer:")
                    vals.append(score(prompt))
                prof[form] = st.mean(vals)
            rows.append(dict(need=need, fam=fam, k=k, **prof))
    print("scored", need, flush=True)
json.dump(rows, open(f"{P}/out/content_logic.json", "w"), indent=1)
