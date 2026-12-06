"""Comprehensive search for words always used in the same kind of context.
For every ordinary word with at least 30 sentences in the 125 interviews: take up to 30 of its sentences, blank the
word out, embed the sentences, and measure how alike those contexts are (mean pairwise cosine). Higher = narrower use.
Also sorts words into state / quality / thing by sentence frame, so the narrowest state words can be listed."""
import collections, glob, json, os, random, re, time
import numpy as np, torch
from transformers import AutoModel, AutoModelForMaskedLM, AutoTokenizer
from wordfreq import zipf_frequency as zf
P = os.path.expanduser("~/expert-language-pilot"); random.seed(0); T0 = time.time()
turns = json.load(open(P + "/out/turns_lexall.json"))
STOP = set("the a an and or but if then so of in on at to for from by with about as is are was were be been being am do does did done have has had i you he she it we they me him her us them my your his its our their this that these those there here what which who when where why how not no yes can could would should will may might must just very really also too more most much many some any all each every both one two three other another such than into over under up down out off again only own same because while yeah okay like know think thing things get got go going say said see mean right well kind sort actually people lot way time something".split())
occ = collections.defaultdict(list); n_s = 0
for e, ts in turns.items():
    for name, text in ts:
        if name == "Lex Fridman": continue
        for s in re.split(r"(?<=[.!?])\s+", text):
            ws = re.findall(r"[A-Za-z']+", s)
            if not 8 <= len(ws) <= 40: continue
            n_s += 1
            for w in set(x.lower() for x in ws):
                if len(w) > 2 and w.isalpha() and w not in STOP and len(occ[w]) < 400: occ[w].append((s, e))
words = [w for w in occ if len(occ[w]) >= 30 and len({e for _, e in occ[w]}) >= 8 and zf(w, "en") >= 2.8]
print(f"{n_s} sentences; words with at least 30 sentences across at least 8 interviews: {len(words)}", flush=True)
path = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--sentence-transformers--all-mpnet-base-v2/snapshots/*/"))[0]
tok = AutoTokenizer.from_pretrained(path); model = AutoModel.from_pretrained(path).eval().to("mps")
def emb(texts, bs=96):
    out = []
    for s in range(0, len(texts), bs):
        x = tok(texts[s:s + bs], return_tensors="pt", padding=True, truncation=True, max_length=64).to("mps")
        with torch.no_grad(): h = model(**x).last_hidden_state
        m = x["attention_mask"].unsqueeze(-1); out.append(torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=1).cpu().numpy())
    return np.vstack(out)
K = 30; texts, owner = [], []
for i, w in enumerate(words):
    by = collections.defaultdict(list)
    for s, e in occ[w]: by[e].append(s)
    pick = []
    eps = list(by); random.shuffle(eps)
    while len(pick) < K and any(by[e] for e in eps):            # spread over interviews
        for e in eps:
            if by[e] and len(pick) < K: pick.append(by[e].pop())
    for s in pick:
        texts.append(re.sub(r"\b" + w + r"\b", "___", s, flags=re.I)); owner.append(i)
print(f"embedding {len(texts)} blanked sentences", flush=True)
E = []
for s in range(0, len(texts), 9600):
    E.append(emb(texts[s:s + 9600])); print(f"  {min(s + 9600, len(texts))}/{len(texts)} in {time.time() - T0:.0f}s", flush=True)
E = np.vstack(E); owner = np.array(owner)
mu = E.mean(0)
score = np.zeros(len(words))
for i in range(len(words)):
    M = E[owner == i] - mu; M /= np.linalg.norm(M, axis=1, keepdims=True); S = M @ M.T; m = len(M)
    score[i] = (S.sum() - m) / (m * (m - 1))
z = (score - score.mean()) / score.std()
np.savez(P + "/out/narrow.npz", words=np.array(words, dtype=object), score=score)
# frame class from the masked model
del model; mt = AutoTokenizer.from_pretrained("answerdotai/ModernBERT-base"); mm = AutoModelForMaskedLM.from_pretrained("answerdotai/ModernBERT-base").eval(); MK = mt.mask_token
FR = {"state": ["I feel " + MK + ".", "She felt " + MK + ".", "He is feeling very " + MK + " today."], "quality": ["That is so " + MK + ".", "The whole thing was very " + MK + ".", "It looked " + MK + " to me."],
      "thing": ["It is a " + MK + ".", "I saw the " + MK + ".", "They bought a new " + MK + "."], "group": ["The whole village was " + MK + ".", "Our people were " + MK + ".", "The tribe had been " + MK + "."]}
L = {}
for k, fs in FR.items():
    o = []
    for f in fs:
        x = mt(f, return_tensors="pt")
        with torch.no_grad(): lg = mm(**x).logits[0]
        o.append(torch.log_softmax(lg[(x["input_ids"][0] == mt.mask_token_id).nonzero()[0, 0]], -1).numpy())
    L[k] = np.mean(o, 0)
def frame(w):
    ids = mt.encode(" " + w, add_special_tokens=False)
    if len(ids) != 1: return None
    v = {k: L[k][ids[0]] - L[k].mean() for k in L}; return v
order = np.argsort(-score)
print("\nNARROWEST WORDS OVERALL:", " ".join(words[i] for i in order[:120]))
print("\nBROADEST WORDS:", " ".join(words[i] for i in order[::-1][:60]))
fr = {w: frame(w) for w in words}
st = [i for i in order if fr[words[i]] and fr[words[i]]["state"] - max(fr[words[i]]["thing"], fr[words[i]]["quality"]) > 1.5]
print("\nNARROWEST WORDS THAT FIT 'I feel ___' (state of a person):", " ".join(words[i] for i in st[:80]))
print("\nBROADEST STATE WORDS:", " ".join(words[i] for i in st[::-1][:40]))
gp = [i for i in order if fr[words[i]] and fr[words[i]]["group"] - max(fr[words[i]]["thing"], fr[words[i]]["state"], fr[words[i]]["quality"]) > 1.0]
print("\nNARROWEST WORDS THAT FIT 'The whole village was ___' better than the other frames:", " ".join(words[i] for i in gp[:80]))
wi = {w: i for i, w in enumerate(words)}
def show(label, ws):
    print(f"\n{label}: " + ", ".join(f"{w} {z[wi[w]]:+.1f}" if w in wi else f"{w} (too rare)" for w in ws))
show("OUR INDIVIDUAL WORDS (z-score of narrowness; 0 = average word)", ["hungry","full","tired","awake","rested","sick","hurt","well","dirty","clean","aroused","lonely","abandoned","held","bored","excited","afraid","safe","disgusted","nauseous","dark","bright","loud","quiet","thirsty","cold","warm","pain","pleasure"])
show("GENERAL WORDS", ["good","bad","beautiful","great","nice","terrible","love","hate","happy","sad","amazing","funny","interesting","important","true"])
show("COLLECTIVE CANDIDATES", ["war","peace","exile","feast","famine","funeral","wedding","marriage","oath","treason","sacred","holy","taboo","tribe","village","king","crown","election","vote","justice","revenge","punishment","prison","homeland","refugee","citizen","ritual","sacrifice","burial","ceremony","shame","honor","loyal","betrayed","traitor","guilty","innocent"])
