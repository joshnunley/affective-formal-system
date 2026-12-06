"""Tag guest speech, mask every adjective occurrence, store the model's distribution over adjective fillers.
Usage: python adj_slots.py PROJECT_DIR TURNS_JSON TAG [model] [max_slots_per_lemma]
Targets are ALL adjectives the tagger finds (by lemma), not a pre-chosen word list.
Fillers Y are the adjective lemmas that are a single token for the model and occur at least 10 times.
"""
import collections
import json
import os
import random
import sys

import numpy as np
import spacy
import torch
from transformers import AutoModelForMaskedLM, AutoTokenizer

P, TURNS, TAG = sys.argv[1], sys.argv[2], sys.argv[3]
NAME = sys.argv[4] if len(sys.argv) > 4 else "answerdotai/ModernBERT-base"
CAP = int(sys.argv[5]) if len(sys.argv) > 5 else 150
MAXSLOTS = int(sys.argv[6]) if len(sys.argv) > 6 else 30000
import time
random.seed(0)
nlp = spacy.load("en_core_web_sm", disable=["ner"])
HOSTS = {"Lex Fridman", "STROGATZ", "LEVIN", "ANNOUNCER", "QUESTION", "QA"}
turns = json.load(open(os.path.join(P, TURNS)))

items = []  # (episode, speaker, text)
for ep, ts in turns.items():
    prev, buf = None, []
    for name, text in ts:
        if name in HOSTS:
            prev = name
            continue
        items.append((ep, name, text))
print("guest segments:", len(items), flush=True)

slots = []  # (episode, speaker, lemma, form, left, right, dep)
lemma_count = collections.Counter()
for (ep, name, text), doc in zip(items, nlp.pipe((t for _, _, t in items), batch_size=64)):
    for tok_ in doc:
        if tok_.pos_ == "ADJ" and tok_.text.isalpha() and len(tok_.text) > 2:
            lem = tok_.lemma_.lower()
            left = doc[max(0, tok_.i - 40):tok_.i].text_with_ws
            right = tok_.whitespace_ + doc[tok_.i + 1:tok_.i + 21].text_with_ws
            slots.append((ep, name, lem, tok_.text.lower(), left, right, tok_.dep_))
            lemma_count[lem] += 1
print("adjective occurrences:", len(slots), "distinct lemmas:", len(lemma_count), flush=True)

tok = AutoTokenizer.from_pretrained(NAME)
DEV = "mps" if torch.backends.mps.is_available() else "cpu"
model = AutoModelForMaskedLM.from_pretrained(NAME).eval().to(DEV)
ywords, yids = [], []
for w, c in sorted(lemma_count.items()):
    if c >= 10:
        ids = tok.encode(" " + w, add_special_tokens=False)
        if len(ids) == 1:
            ywords.append(w)
            yids.append(ids[0])
yids_t = torch.tensor(yids)
print("Y adjectives (single token, at least 10 occurrences):", len(ywords), flush=True)

# keep lemmas with at least 10 occurrences; cap very frequent lemmas
by = collections.defaultdict(list)
for s in slots:
    if lemma_count[s[2]] >= 10:
        by[s[2]].append(s)
keep = []
for lem, ss in by.items():
    if len(ss) > CAP:
        ss = random.sample(ss, CAP)
    keep.extend(ss)
if len(keep) > MAXSLOTS:
    # drop the rarest lemmas first so the kept lemmas keep enough occurrences
    order = sorted(by, key=lambda l: -len(by[l]))
    keep, n = [], 0
    for lem in order:
        ss = by[lem] if len(by[lem]) <= CAP else random.sample(by[lem], CAP)
        if n + len(ss) > MAXSLOTS:
            break
        keep.extend(ss); n += len(ss)
print("slots kept:", len(keep), "lemmas:", len({k[2] for k in keep}), flush=True)
T0 = time.time()

Q = np.zeros((len(keep), len(ywords)), dtype=np.float32)
mass = np.zeros(len(keep), dtype=np.float32)
BS = int(os.environ.get("BS", "24"))
for s in range(0, len(keep), BS):
    batch = keep[s:s + BS]
    x = tok([b[4] + tok.mask_token + b[5] for b in batch], return_tensors="pt", padding=True, truncation=True, max_length=110)
    with torch.no_grad():
        xd = {k: v.to(DEV) for k, v in x.items()}
        logits = model(**xd).logits
        ismask = xd["input_ids"] == tok.mask_token_id
        has = ismask.any(1)
        first = ismask.float().argmax(1)
        sel = logits[torch.arange(len(batch), device=DEV), first].float()
        pr = torch.softmax(sel, -1)[:, yids_t.to(DEV)].cpu().numpy()
        has = has.cpu().numpy()
    for r in range(len(batch)):
        if has[r]:
            Q[s + r] = pr[r]
            mass[s + r] = float(pr[r].sum())
    if s % 1920 == 0 and s:
        el = time.time() - T0
        print(f"  done {s}/{len(keep)} in {el:.0f}s, about {el * (len(keep) - s) / s:.0f}s left", flush=True)
os.makedirs(os.path.join(P, "out/mlm"), exist_ok=True)
np.savez_compressed(os.path.join(P, f"out/mlm/slots_{TAG}.npz"), Q=Q, mass=mass, ywords=np.array(ywords, dtype=object),
                    word=np.array([b[2] for b in keep], dtype=object), speaker=np.array([b[1] for b in keep], dtype=object),
                    episode=np.array([b[0] for b in keep], dtype=object), dep=np.array([b[6] for b in keep], dtype=object),
                    turn=np.zeros(len(keep)))
print("saved", Q.shape, "mean mass on adjective fillers", float(mass.mean()))
