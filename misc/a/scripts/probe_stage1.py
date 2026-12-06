"""Stage 1 of the probe design. Usage: python probe_stage1.py PROJECT_DIR TURNS_JSON N_EPISODES
Every content-word occurrence is read out through one fixed slot appended to its context:
    "<context> In other words, they felt [MASK]."
run with the target present and with the target masked; the difference of the model's vector at the
probe slot is the word's contribution. Two views come from disjoint halves of the episodes.
Saves per-lemma view vectors to out/probe/stage1.npz for analysis.
"""
import collections
import json
import os
import random
import sys
import time

import numpy as np
import spacy
import torch
from transformers import AutoModelForMaskedLM, AutoTokenizer

P, TURNS, NEP = sys.argv[1], sys.argv[2], int(sys.argv[3])
random.seed(0)
T0 = time.time()
NAME = "answerdotai/ModernBERT-base"
PROBE = " In other words, they felt "
HOSTS = {"Lex Fridman"}
PRON = {"i", "you", "he", "she", "we", "they", "me", "him", "her", "us", "them", "people", "someone", "everyone", "anyone"}
REF_NOUNS = {"table", "car", "door", "water", "phone", "book", "road", "house", "computer", "chair", "room", "paper",
             "street", "building", "window", "box", "wall", "floor", "bridge", "machine", "city", "river", "camera", "plane"}
N_SCREEN_LEMMAS, N_SCREEN_OCC, N_KEEP, N_PER_VIEW = 1500, 12, 400, 30

nlp = spacy.load("en_core_web_sm", disable=["ner"])
turns = json.load(open(os.path.join(P, TURNS)))
eps = sorted(turns)
random.shuffle(eps)
eps = eps[:NEP]
view_of = {e: i % 2 for i, e in enumerate(eps)}

occ = collections.defaultdict(list)   # lemma -> [(view, left, right, pos, form)]
ref = []
texts, meta = [], []
for e in eps:
    for name, text in turns[e]:
        if name not in HOSTS and len(text.split()) >= 8:
            texts.append(text)
            meta.append(e)
for doc, e in zip(nlp.pipe(texts, batch_size=64), meta):
    sents = list(doc.sents)
    for si, s in enumerate(sents):
        if len(s) < 5 or not any(t.lower_ in PRON for t in s):
            continue
        start = sents[si - 1].start if si > 0 else s.start
        if s.end - start > 70:
            start = max(s.start, s.end - 70)
        for t in s:
            if not t.text.isalpha() or len(t.text) < 3:
                continue
            item = (view_of[e], doc[start:t.i].text_with_ws, t.whitespace_ + doc[t.i + 1:s.end].text, t.pos_, t.text)
            if t.pos_ in ("ADJ", "NOUN", "VERB", "ADV") and not t.is_stop:
                lem = t.lemma_.lower()
                (ref if lem in REF_NOUNS else occ[lem]).append(item)
            elif t.pos_ in ("DET", "ADP", "CCONJ", "SCONJ") and random.random() < 0.01:
                ref.append(item)
print(f"parsed {len(texts)} segments from {len(eps)} episodes in {time.time() - T0:.0f}s; content lemmas {len(occ)}; reference occurrences {len(ref)}", flush=True)

tok = AutoTokenizer.from_pretrained(NAME)
DEV = "mps" if torch.backends.mps.is_available() else "cpu"
model = AutoModelForMaskedLM.from_pretrained(NAME).eval().to(DEV)
MASK = tok.mask_token


def run(items, label, bs=24):
    D = np.zeros((len(items), model.config.hidden_size), dtype=np.float32)
    KL = np.zeros(len(items), dtype=np.float32)
    t1 = time.time()
    for s in range(0, len(items), bs):
        b = items[s:s + bs]
        outs = []
        for txt in ([it[1] + it[4] + it[2] + PROBE + MASK + "." for it in b],
                    [it[1] + MASK + it[2] + PROBE + MASK + "." for it in b]):
            x = tok(txt, return_tensors="pt", padding=True, truncation=True, max_length=160).to(DEV)
            with torch.no_grad():
                h = model.model(**x).last_hidden_state
                ism = x["input_ids"] == tok.mask_token_id
                idx = (ism.float() * torch.arange(ism.shape[1], device=DEV)).argmax(1)   # last mask = probe slot
                v = model.head(h[torch.arange(len(b), device=DEV), idx])
                lp = torch.log_softmax(model.decoder(v).float(), -1)
            outs.append((v.float(), lp))
        (vp, lpp), (vm, lpm) = outs
        D[s:s + len(b)] = (vp - vm).cpu().numpy()
        KL[s:s + len(b)] = (lpp.exp() * (lpp - lpm)).sum(1).cpu().numpy()
        if s and s % 4800 == 0:
            el = time.time() - t1
            print(f"  {label}: {s}/{len(items)} in {el:.0f}s, about {el * (len(items) - s) / s:.0f}s left", flush=True)
    return D, KL


# ---- screening
ok = [l for l in occ if sum(1 for o in occ[l] if o[0] == 0) >= N_PER_VIEW and sum(1 for o in occ[l] if o[0] == 1) >= N_PER_VIEW]
ok.sort(key=lambda l: -len(occ[l]))
screen_lemmas = ok[:N_SCREEN_LEMMAS]
print(f"lemmas with at least {N_PER_VIEW} occurrences in each view: {len(ok)}; screening {len(screen_lemmas)}", flush=True)
ref_s = random.sample(ref, min(2000, len(ref)))
_, kl_ref = run(ref_s, "reference")
thr = float(np.quantile(kl_ref, 0.95))
sitems, sl = [], []
for l in screen_lemmas:
    for o in random.sample(occ[l], N_SCREEN_OCC):
        sitems.append(o)
        sl.append(l)
_, kl_s = run(sitems, "screen")
med = collections.defaultdict(list)
for l, k in zip(sl, kl_s):
    med[l].append(k)
rate = {l: float(np.median(v)) for l, v in med.items()}
ref_med = float(np.median(kl_ref))
kept = sorted(screen_lemmas, key=lambda l: -rate[l])[:400]
print(f"median shift of reference words {ref_med:.3f}; kept the 400 lemmas with the largest median shift (smallest kept {rate[kept[-1]]:.3f})", flush=True)
print("  largest shifts:", " ".join(kept[:60]))
print("  smallest shifts among screened:", " ".join(sorted(rate, key=rate.get)[:30]))

# ---- main pass
items, il = [], []
for l in kept:
    for v in (0, 1):
        pool = [o for o in occ[l] if o[0] == v]
        for o in random.sample(pool, N_PER_VIEW):
            items.append(o)
            il.append(l)
D, KL = run(items, "main")
views = np.array([it[0] for it in items])
il = np.array(il)
XA = np.array([D[(il == l) & (views == 0)].mean(0) for l in kept])
XB = np.array([D[(il == l) & (views == 1)].mean(0) for l in kept])
pos = [collections.Counter(o[3] for o in occ[l]).most_common(1)[0][0] for l in kept]
os.makedirs(os.path.join(P, "out/probe"), exist_ok=True)
np.savez_compressed(os.path.join(P, "out/probe/stage1.npz"), XA=XA, XB=XB, lemmas=np.array(kept, dtype=object),
                    pos=np.array(pos, dtype=object), rate=np.array([rate[l] for l in kept]),
                    freq=np.array([len(occ[l]) for l in kept]))
print(f"saved views for {len(kept)} lemmas; total time {time.time() - T0:.0f}s")
