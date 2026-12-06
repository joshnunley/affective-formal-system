"""Mask every guest occurrence of a target word and store the model's distribution over single-token target words.
Usage: python mlm_slots.py PROJECT_DIR [model_name]
"""
import json
import os
import re
import sys

import numpy as np
import torch
from transformers import AutoModelForMaskedLM, AutoTokenizer

P = sys.argv[1]
NAME = sys.argv[2] if len(sys.argv) > 2 else "bert-base-uncased"
tok = AutoTokenizer.from_pretrained(NAME)
DEV = "mps" if torch.backends.mps.is_available() else "cpu"
model = AutoModelForMaskedLM.from_pretrained(NAME).eval().to(DEV)
torch.set_num_threads(6)

vocab = set(open(os.path.join(P, "wordlist/vocab.txt")).read().split())


def load(f):
    d = {}
    for line in open(os.path.join(P, f), encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if p[0] in vocab and len(p) >= 4 and p[1].isdigit():
            d[p[0]] = int(p[1])
    return d


A, B = load("wordlist/sort_A.tsv"), load("wordlist/sort_B.tsv")
targets = {w for w in A if w in B and A[w] == B[w]}
for line in open(os.path.join(P, "wordlist/evaluative.tsv"), encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if p[0] in vocab and len(p) >= 3 and p[2].strip() in ("2", "3"):
        targets.add(p[0])
EXTRA = ["pleasure", "pain", "cleanliness", "dirtiness", "satiety", "hunger", "excitement", "boredom", "love",
         "abandonment", "safety", "fear", "humor", "anger", "beauty", "disgust", "amazement", "horror", "skepticism"]
TAG = NAME.split("/")[-1]
SPACE = len(tok.encode(" good", add_special_tokens=False)) == 1 and tok.convert_ids_to_tokens(tok.encode(" good", add_special_tokens=False))[0] != "good"
ywords, yid_list = [], []
for w in sorted(targets | set(EXTRA)):
    ids = tok.encode((" " if SPACE else "") + w, add_special_tokens=False)
    if len(ids) == 1:
        ywords.append(w)
        yid_list.append(ids[0])
yids = torch.tensor(yid_list)
print(f"targets {len(targets)}; single-token Y words {len(ywords)}")

HOSTS = {"Lex Fridman", "STROGATZ", "LEVIN", "ANNOUNCER", "QUESTION", "QA"}
SPLIT = re.compile(r"(\W+)")
TURNS = sys.argv[3] if len(sys.argv) > 3 else "out/turns.json"
if len(sys.argv) > 4:
    TAG = TAG + "_" + sys.argv[4]
turns = json.load(open(os.path.join(P, TURNS)))
slots = []  # (episode, speaker, turn_index, word, left_text, right_text)
for ep, ts in turns.items():
    for ti, (name, text) in enumerate(ts):
        if name in HOSTS:
            continue
        parts = SPLIT.split(text.replace("’", "'"))
        for k, part in enumerate(parts):
            w = part.lower()
            if w in targets:
                left = "".join(parts[max(0, k - 80):k])
                right = "".join(parts[k + 1:k + 41])
                slots.append((ep, name, ti, w, left, right))
print("slots:", len(slots))

Q = np.zeros((len(slots), len(ywords)), dtype=np.float32)
mass = np.zeros(len(slots), dtype=np.float32)
BS = 32
for s in range(0, len(slots), BS):
    batch = slots[s:s + BS]
    texts = [b[4] + tok.mask_token + b[5] for b in batch]
    x = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=200)
    with torch.no_grad():
        logits = model(**{k: v.to(DEV) for k, v in x.items()}).logits.float().cpu()
    for r in range(len(batch)):
        pos = (x["input_ids"][r] == tok.mask_token_id).nonzero()
        if len(pos) == 0:
            continue
        pr = torch.softmax(logits[r, pos[0, 0]], -1)
        Q[s + r] = pr[yids].numpy()
        mass[s + r] = float(pr[yids].sum())
    if s % 1600 == 0:
        print("  done", s, flush=True)
os.makedirs(os.path.join(P, "out/mlm"), exist_ok=True)
np.savez_compressed(os.path.join(P, f"out/mlm/slots_{TAG}.npz"), Q=Q, mass=mass, ywords=np.array(ywords, dtype=object),
                    word=np.array([b[3] for b in slots], dtype=object), speaker=np.array([b[1] for b in slots], dtype=object),
                    episode=np.array([b[0] for b in slots], dtype=object), turn=np.array([b[2] for b in slots]))
print("saved", Q.shape, "mean evaluative mass", float(mass.mean()))
