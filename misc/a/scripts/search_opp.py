"""Two follow-ups. Usage: python search_opp.py PROJECT_DIR KEY [n_evals]
1. Fair control: Josh's nine centroid axes against random regroupings of the same anchor words.
2. Search with no valence imposed: fitness = held-in R2 + lambda * opposition, where opposition is
   the mean of -cosine between the two words of each pair (vectors centred on the vocabulary mean).
"""
import collections
import json
import os
import re
import sys

import numpy as np

P, KEY = sys.argv[1], sys.argv[2]
N_EVALS = int(sys.argv[3]) if len(sys.argv) > 3 else 80000
rng = np.random.default_rng(1)
vocab = open(os.path.join(P, "wordlist/vocab.txt")).read().split()
z = np.load(os.path.join(P, f"out/emb/{KEY}_vocab.npz"), allow_pickle=True)
gw = list(z["words"])
idx = {w: i for i, w in enumerate(gw)}
E = z["vecs"].astype(np.float64)
E /= np.linalg.norm(E, axis=1, keepdims=True)
mu = E[[idx[w] for w in vocab if w in idx]].mean(0)
NAMED = [("pleasure", "pain"), ("cleanliness", "dirtiness"), ("satiety", "hunger"), ("excitement", "boredom"),
         ("love", "abandonment"), ("safety", "fear"), ("humor", "anger"), ("beauty", "disgust"), ("amazement", "horror")]


def vec(w):
    return E[idx[w]] - mu


def load(f):
    d = {}
    for line in open(os.path.join(P, f), encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if p[0] in idx and len(p) >= 4 and p[1].isdigit():
            d[p[0]] = (int(p[1]), p[2].strip()[:1], int(p[3]) if p[3].strip().isdigit() else 0)
    return d


A = load("wordlist/sort_A.tsv")
B = load("wordlist/sort_B.tsv")
agreed = {w: A[w][0] for w in A if w in B and A[w][0] == B[w][0]}
ev = set()
for line in open(os.path.join(P, "wordlist/evaluative.tsv"), encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if p[0] in idx and len(p) >= 3 and p[2].strip() in ("2", "3"):
        ev.add(p[0])
targets = sorted(ev | set(agreed))
turns = json.load(open(os.path.join(P, "out/turns.json")))
HOSTS = {"Lex Fridman", "STROGATZ", "LEVIN", "ANNOUNCER", "QUESTION", "QA"}
freq = collections.Counter()
for ep, ts in turns.items():
    for name, text in ts:
        if name not in HOSTS:
            freq.update(re.findall(r"[a-z]+", text.lower()))

print(f"=== {KEY} ({E.shape[1]} dimensions) ===")

# ---------- 1. fair control
anchors = [(w, agreed[w], A[w][1]) for w in agreed if A[w][1] == B[w][1] and min(A[w][2], B[w][2]) >= 2 and A[w][1] in "12"]
aw = {w for w, _, _ in anchors}
others = [w for w in targets if w not in aw]
X = np.array([vec(w) for w in others])
G = X.T @ X
trG = np.trace(G)


def score(axes, G_=None, tr=None):
    Q, _ = np.linalg.qr(np.array(axes).T)
    return float(np.trace(Q.T @ (G if G_ is None else G_) @ Q) / (trG if tr is None else tr))


def centroid_axes(labels):
    axes = []
    for i in range(1, 10):
        a = [vec(w) for (w, _, pole), lab in zip(anchors, labels) if lab == i and pole == "1"]
        b = [vec(w) for (w, _, pole), lab in zip(anchors, labels) if lab == i and pole == "2"]
        if not a or not b:
            return None
        axes.append(np.mean(a, 0) - np.mean(b, 0))
    return axes


true_labels = [p for _, p, _ in anchors]
josh = score(centroid_axes(true_labels))
pos_i = [k for k, a in enumerate(anchors) if a[2] == "1"]
neg_i = [k for k, a in enumerate(anchors) if a[2] == "2"]
null = []
while len(null) < 2000:
    lab = list(true_labels)
    pp = rng.permutation(pos_i)
    nn = rng.permutation(neg_i)
    for src, dst in zip(pos_i, pp):
        lab[dst] = true_labels[src]
    for src, dst in zip(neg_i, nn):
        lab[dst] = true_labels[src]
    ax = centroid_axes(lab)
    if ax is not None:
        null.append(score(ax))
null = np.array(null)
print(f"1. FAIR CONTROL  {len(anchors)} anchor words, scored on the {len(others)} other target words")
print(f"   Josh's grouping: R2 {josh:.4f}")
print(f"   same words regrouped at random, keeping pole and group sizes: mean {null.mean():.4f}  95th pct {np.quantile(null, .95):.4f}  max {null.max():.4f}")
print(f"   percentile of Josh's grouping: {100 * (null < josh).mean():.1f}")

# ---------- opposition of Josh's own pairs
print("\n   opposition of Josh's pairs (cosine between the two poles; negative means opposite)")
row = []
for i in range(1, 10):
    a = np.mean([vec(w) for w, p, pole in anchors if p == i and pole == "1"] or [vec(NAMED[i - 1][0])], 0)
    b = np.mean([vec(w) for w, p, pole in anchors if p == i and pole == "2"] or [vec(NAMED[i - 1][1])], 0)
    cn = float(vec(NAMED[i - 1][0]) @ vec(NAMED[i - 1][1]) / np.linalg.norm(vec(NAMED[i - 1][0])) / np.linalg.norm(vec(NAMED[i - 1][1])))
    row.append(f"{i}: names {cn:+.2f}, anchors {float(a @ b / np.linalg.norm(a) / np.linalg.norm(b)):+.2f}")
print("   " + " | ".join(row))
ti = rng.choice(len(targets), (4000, 2))
rc = [float(vec(targets[a]) @ vec(targets[b]) / np.linalg.norm(vec(targets[a])) / np.linalg.norm(vec(targets[b]))) for a, b in ti if a != b]
print(f"   for reference, two random target words: mean cosine {np.mean(rc):+.2f}, 5th pct {np.quantile(rc, .05):+.2f}")

# ---------- 2. search with an opposition term
perm = rng.permutation(len(targets))
half = len(targets) // 2
train = [targets[i] for i in perm[:half]]
test = [targets[i] for i in perm[half:]]
cand = sorted(train, key=lambda w: -freq[w])[:400]
C = np.array([vec(w) for w in cand])
Cn = C / np.linalg.norm(C, axis=1, keepdims=True)
COS = Cn @ Cn.T
Xtr = np.array([vec(w) for w in train])
Xte = np.array([vec(w) for w in test])
Gtr, Gte = Xtr.T @ Xtr, Xte.T @ Xte
ttr, tte = np.trace(Gtr), np.trace(Gte)


def fit(sel, lam):
    r = score([C[i] - C[j] for i, j in sel], Gtr, ttr)
    opp = -np.mean([COS[i, j] for i, j in sel])
    return r + lam * opp, r, opp


for lam in (0.0, 0.1, 0.3):
    pop = []
    for _ in range(16):
        ii = rng.choice(len(cand), 18, replace=False).tolist()
        s = [(ii[2 * k], ii[2 * k + 1]) for k in range(9)]
        pop.append((fit(s, lam)[0], s))
    evals = 0
    while evals < N_EVALS:
        _, s = pop[rng.integers(len(pop))]
        s = list(s)
        k = int(rng.integers(9))
        i, j = s[k]
        new = int(rng.integers(len(cand)))
        if any(new in pr for pr in s):
            continue
        s[k] = (new, j) if rng.random() < 0.5 else (i, new)
        v = fit(s, lam)[0]
        evals += 1
        worst = min(range(len(pop)), key=lambda q: pop[q][0])
        if v > pop[worst][0]:
            pop[worst] = (v, s)
    pop.sort(key=lambda t: -t[0])
    best = pop[0][1]
    _, r, opp = fit(best, lam)
    rte = score([C[i] - C[j] for i, j in best], Gte, tte)
    print(f"\n2. SEARCH, no valence imposed, opposition weight {lam}: search-half R2 {r:.3f}, held-out R2 {rte:.3f}, mean cosine within pairs {-opp:+.2f}")
    print("   " + "   ".join(f"{cand[i]}/{cand[j]}" for i, j in best))
