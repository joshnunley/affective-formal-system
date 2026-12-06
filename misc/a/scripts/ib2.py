"""Cross-validated scoring of labellings, after the independent review. Usage: python ib2.py PROJECT_DIR TAG
Held-out by interview. A labelling is scored by how many bits per slot its labels save in predicting the
model's filler distribution for unseen interviews, against using no labels. Slots are weighted by the
probability the model gives to evaluative fillers at all.
"""
import collections
import itertools
import os
import re
import sys

import numpy as np

P, TAG = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(0)
z = np.load(os.path.join(P, f"out/mlm/slots_{TAG}.npz"), allow_pickle=True)
Q, mass, ywords = z["Q"].astype(np.float64), z["mass"].astype(np.float64), list(z["ywords"])
word, episode = np.array(list(z["word"])), np.array(list(z["episode"]))
yi = {w: i for i, w in enumerate(ywords)}
for s, w in enumerate(word):
    if w in yi:
        Q[s, yi[w]] = 0
keep = Q.sum(1) > 0
Q, mass, word, episode = Q[keep], mass[keep], word[keep], episode[keep]
Q /= Q.sum(1, keepdims=True)
print(f"MODEL {TAG}: slots {len(word)} (dropped {int((~keep).sum())}), Y words {len(ywords)}, mean probability on Y {mass.mean():.2f}")

vocab = set(open(os.path.join(P, "wordlist/vocab.txt")).read().split())


def load(f):
    d = {}
    for line in open(os.path.join(P, f), encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if p[0] in vocab and len(p) >= 4 and p[1].isdigit():
            d[p[0]] = (int(p[1]), p[2].strip()[:1])
    return d


A, B = load("wordlist/sort_A.tsv"), load("wordlist/sort_B.tsv")
lab = {w: (A[w][0], A[w][1]) for w in A if w in B and A[w] == B[w] and A[w][1] in ("1", "2")}


def stem(w):
    for suf in ("ingly", "edly", "ness", "ment", "ing", "ies", "ed", "ly", "es", "s", "er", "est", "al", "ful", "y", "e"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[:-len(suf)]
    return w


def pos_class(w):
    if w.endswith("ly"):
        return "adv"
    if w.endswith(("ness", "ment", "tion", "sion", "ity", "ism", "ance", "ence")):
        return "noun"
    if w.endswith(("ing", "ed")):
        return "verbal"
    return "other"


sel = np.array([w in lab for w in word])
Ql, ml, wl, el = Q[sel], mass[sel], word[sel], episode[sel]
words = sorted(set(wl))
widx = {w: i for i, w in enumerate(words)}
wi = np.array([widx[w] for w in wl])
eps = sorted(set(el))
fold_of = {e: k % 5 for k, e in enumerate(rng.permutation(eps))}
fold = np.array([fold_of[e] for e in el])
print(f"labelled slots {len(wl)}, labelled words {len(words)}, interviews {len(eps)}, 5 folds by interview")

# per fold: weighted filler counts per word, train and test
NW, NY = len(words), len(ywords)
TR, TE = [], []
for k in range(5):
    tr = np.zeros((NW, NY))
    te = np.zeros((NW, NY))
    np.add.at(tr, wi[fold != k], Ql[fold != k] * ml[fold != k, None])
    np.add.at(te, wi[fold == k], Ql[fold == k] * ml[fold == k, None])
    TR.append(tr)
    TE.append(te)
TOTW = sum(te.sum() for te in TE)
ALPHA = 0.5  # weight of the no-label distribution mixed into each label's distribution


def score(labels):
    """bits saved per (mass-weighted) slot on held-out interviews, relative to no labels"""
    labels = np.asarray(labels)
    L = int(labels.max()) + 1
    M = np.zeros((L, NW))
    M[labels, np.arange(NW)] = 1
    tot = 0.0
    for tr, te in zip(TR, TE):
        base = tr.sum(0) + 1e-9
        base /= base.sum()
        ct, cte = M @ tr, M @ te
        n = ct.sum(1, keepdims=True)
        pt = (ct + ALPHA * base[None, :]) / (n + ALPHA)
        tot += float((cte * (np.log2(pt) - np.log2(base)[None, :])).sum())
    return tot / TOTW


pair = np.array([lab[w][0] for w in words])
pole = np.array([lab[w][1] == "2" for w in words]).astype(int)
j18 = (pair - 1) * 2 + pole
print("\nBITS SAVED PER SLOT ON UNSEEN INTERVIEWS (higher is better; 0 = labels add nothing)")
s2, s9, s18, sW = score(pole), score(pair - 1), score(j18), score(np.arange(NW))
print(f"  favourable/unfavourable only (2 labels): {s2:.4f}")
print(f"  nine pairs, pole ignored (9 labels):     {s9:.4f}")
print(f"  nine pairs with pole (18 labels):        {s18:.4f}")
print(f"  every word its own label (ceiling):      {sW:.4f}")

# stratified permutation: variants of one word move together, within rough part-of-speech class
blocks = collections.defaultdict(list)
for i, w in enumerate(words):
    blocks[stem(w)].append(i)
bl = list(blocks.values())
bclass = [pos_class(words[b[0]]) for b in bl]


def permuted(labels, stratified=True):
    out = np.array(labels).copy()
    groups = collections.defaultdict(list)
    for q, b in enumerate(bl):
        groups[bclass[q] if stratified else "all"].append(q)
    for g in groups.values():
        src = [labels[bl[q][0]] for q in g]
        dst = rng.permutation(len(g))
        for q, d in zip(g, dst):
            out[bl[q]] = src[d]
    return out


for name, labels, s in (("9 labels", pair - 1, s9), ("18 labels", j18, s18)):
    null = np.array([score(permuted(labels)) for _ in range(1000)])
    print(f"  {name}: relabelled at random within word class, variants kept together: mean {null.mean():.4f}, 95th {np.quantile(null, .95):.4f}, max {null.max():.4f}; real labelling at percentile {100 * (null < s).mean():.1f}")

# ---- re-pairing test: which unfavourable pole goes with which favourable pole
present = [i for i in range(1, 10) if ((pair == i) & (pole == 0)).any() and ((pair == i) & (pole == 1)).any()]
print(f"\nRE-PAIRING TEST over pairs with both poles present: {present}")
n = len(present)
S = np.zeros((n, n))
for a, i in enumerate(present):
    for b, j in enumerate(present):
        m = ((pair == i) & (pole == 0)) | ((pair == j) & (pole == 1))
        val = 0.0
        for tr, te in zip(TR, TE):
            base = tr.sum(0) + 1e-9
            base /= base.sum()
            ct, cte = tr[m].sum(0), te[m].sum(0)
            pt = (ct + ALPHA * base) / (ct.sum() + ALPHA)
            val += float((cte * (np.log2(pt) - np.log2(base))).sum())
        S[a, b] = val / TOTW
true = float(np.trace(S))
allv = np.array([sum(S[a, p[a]] for a in range(n)) for p in itertools.permutations(range(n))])
print(f"  Josh's matching: {true:.4f} bits; over all {len(allv)} matchings: mean {allv.mean():.4f}, best {allv.max():.4f}; matchings that beat Josh's: {int((allv > true + 1e-12).sum())} ({100 * (allv > true + 1e-12).mean():.3f}%)")
best = max(itertools.permutations(range(n)), key=lambda p: sum(S[a, p[a]] for a in range(n)))
NAMES = {1: "pleasure/pain", 2: "clean/dirty", 3: "satiety/hunger", 4: "excitement/boredom", 5: "love/abandonment", 6: "safety/fear", 7: "humour/anger", 8: "beauty/disgust", 9: "amazement/horror"}
print("  best matching found (first pole of -> second pole of):", ", ".join(f"{present[a]}->{present[best[a]]}" for a in range(n)))
print("  for each first pole, its own second pole's rank among the second poles (1 = best match):", ", ".join(f"{present[a]}:{int((S[a] > S[a, a]).sum()) + 1}" for a in range(n)))

print("\nWORDS PER LABEL WITH SLOTS:", {f"{i}{'+-'[p]}": int(((pair == i) & (pole == p)).sum()) for i in range(1, 10) for p in (0, 1)})
