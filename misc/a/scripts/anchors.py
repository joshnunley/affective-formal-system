"""Anchor vectors for bodily states; classify each sentence of an interview by nearest anchor. Usage: python anchors.py"""
import glob, json, os, re, collections
import numpy as np, torch
from transformers import AutoModel, AutoTokenizer
P = os.path.expanduser("~/expert-language-pilot")
path = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--sentence-transformers--all-mpnet-base-v2/snapshots/*/"))[0]
tok = AutoTokenizer.from_pretrained(path); model = AutoModel.from_pretrained(path).eval().to("mps")
def emb(texts, bs=64):
    out = []
    for s in range(0, len(texts), bs):
        x = tok(texts[s:s + bs], return_tensors="pt", padding=True, truncation=True, max_length=96).to("mps")
        with torch.no_grad(): h = model(**x).last_hidden_state
        m = x["attention_mask"].unsqueeze(-1); out.append(torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=1).cpu().numpy())
    return np.vstack(out)
ANCH = {
 "sexual": ["I was aroused.", "We had sex.", "I wanted her body.", "He was turned on."],
 "elimination": ["I really needed to pee.", "I had to go to the toilet.", "I was bursting for the bathroom.", "It was a relief to finally go."],
 "food, how much": ["I was hungry.", "I was starving.", "I was full after the meal.", "I had eaten enough."],
 "energy": ["I felt faint and weak from not eating.", "I had no energy.", "I felt full of energy.", "I felt lively and strong."],
 "held": ["She held me in her arms.", "I was hugged.", "I was left all alone.", "They abandoned me."],
 "health": ["I was sick.", "I was injured and it hurt.", "I felt well again.", "My body was healthy."],
 "hearing": ["The noise was harsh and grating.", "The sound was sweet to hear.", "It was so loud it hurt my ears.", "The music sounded lovely."],
 "smell and taste": ["It smelled rotten.", "The smell made me feel sick.", "It smelled delicious.", "My mouth was watering."],
 "sight": ["It was too dark to see.", "I could see clearly in the light.", "The light was blinding.", "It was bright and clear."],
 "sleep": ["I was tired.", "I was exhausted and needed sleep.", "I felt rested.", "I was wide awake."],
}
NEUTRAL = ["The meeting is on Tuesday.", "The equation has two solutions.", "He works at a university.", "The paper was published last year.", "That is how the system works.", "There are several ways to do this.", "I think that is right.", "We talked about the project.", "The company was founded in 2010.", "It depends on the definition."]
names = list(ANCH); A = np.array([emb(v).mean(0) for v in ANCH.values()]); N = emb(NEUTRAL).mean(0)
A /= np.linalg.norm(A, axis=1, keepdims=True); N /= np.linalg.norm(N)
turns = json.load(open(P + "/out/turns_lexall.json")); eps = sorted(turns)[:40]
sents, meta = [], []
for e in eps:
    for name, text in turns[e]:
        if name == "Lex Fridman": continue
        for s in re.split(r"(?<=[.!?])\s+", text):
            if 5 <= len(s.split()) <= 40: sents.append(s); meta.append(e)
E = emb(sents); S = E @ A.T; sn = E @ N
score = S.max(1) - sn; lab = S.argmax(1)
thr = np.quantile(score, 0.97)
hit = score > thr
print(f"{len(sents)} guest sentences from {len(eps)} interviews; kept the 3% closest to an anchor relative to neutral ({hit.sum()} sentences)")
c = collections.Counter(lab[hit])
for k in np.argsort([-c[i] for i in range(len(names))]):
    idx = np.where(hit & (lab == k))[0]; idx = idx[np.argsort(-score[idx])]
    print(f"\n{names[k]}: {len(idx)} sentences")
    for i in idx[:4]: print("    " + sents[i][:150])
# sequence: moves between anchors within an interview
meta = np.array(meta); stay = tot = 0
for e in eps:
    seq = lab[hit & (meta == e)]
    stay += int((seq[1:] == seq[:-1]).sum()); tot += max(0, len(seq) - 1)
p = np.array([c[i] for i in range(len(names))]) / hit.sum()
print(f"\nnext flagged sentence has the same anchor {stay / tot:.2f} of the time; chance would be {float((p ** 2).sum()):.2f}")
