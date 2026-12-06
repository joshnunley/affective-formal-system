"""Stable cores: which adjectives end up together whatever the number of categories and whichever interviews are used.
Usage: python cores.py PROJECT_DIR TAG SUBSET_FILE
50 resamples of the interviews x K = 6..14. Slot weight = model probability on other adjectives (own lemma removed)."""
import collections, os, sys
import numpy as np
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from sklearn.metrics import adjusted_rand_score
P, TAG, SUB = sys.argv[1], sys.argv[2], sys.argv[3]
rng = np.random.default_rng(0)
z = np.load(os.path.join(P, f"out/mlm/slots_{TAG}.npz"), allow_pickle=True)
Q, mass, ywords = z["Q"].astype(np.float64), z["mass"].astype(np.float64), list(z["ywords"])
word, episode = np.array(list(z["word"])), np.array(list(z["episode"]))
yi = {w: i for i, w in enumerate(ywords)}
for s, w in enumerate(word):
    if w in yi:
        mass[s] -= Q[s, yi[w]]; Q[s, yi[w]] = 0
keep = Q.sum(1) > 0
Q, mass, word, episode = Q[keep], np.maximum(mass[keep], 0), word[keep], episode[keep]
Q /= Q.sum(1, keepdims=True)
subset = set(open(SUB).read().split())
cnt = collections.Counter(word)
words = sorted(w for w in subset if cnt[w] >= 20)
widx = {w: i for i, w in enumerate(words)}
sel = np.array([w in widx for w in word])
Q, mass, word, episode = Q[sel], mass[sel], word[sel], episode[sel]
wi = np.array([widx[w] for w in word]); eps = sorted(set(episode)); NW, NY = len(words), len(ywords)
per_ep = {}
for e in eps:
    m = episode == e
    c = np.zeros((NW, NY)); np.add.at(c, wi[m], Q[m] * mass[m, None]); per_ep[e] = c
def kmeans(C, K, restarts=4, iters=40):
    base = C.sum(0) / C.sum(); wts = C.sum(1)
    Pw = (C + 0.5 * base) / (C.sum(1, keepdims=True) + 0.5); logP = np.log2(Pw); ent = (Pw * logP).sum(1)
    best, bl = np.inf, None
    for _ in range(restarts):
        cent = Pw[rng.choice(NW, K, replace=False)]; lab = None
        for _ in range(iters):
            d = ent[:, None] - Pw @ np.log2(cent).T; new = d.argmin(1)
            if lab is not None and (new == lab).all(): break
            lab = new
            for k in range(K):
                m = lab == k
                cent[k] = (C[m].sum(0) + 0.5 * base) / (C[m].sum() + 0.5) if m.any() else Pw[rng.integers(NW)]
        obj = float((wts * d[np.arange(NW), lab]).sum())
        if obj < best: best, bl = obj, lab.copy()
    return bl
KS = list(range(6, 15)); R = 50
M = np.zeros((NW, NW)); n = 0
Call = sum(per_ep.values())
for r in range(R):
    samp = rng.choice(len(eps), len(eps), replace=True)
    C = sum(per_ep[eps[i]] for i in samp)
    for K in KS:
        lab = kmeans(C, K); M += lab[:, None] == lab[None, :]; n += 1
M /= n
# reference: agreement between two restarts on the SAME data, and between two resamples
same = np.mean([adjusted_rand_score(kmeans(Call, K, 1), kmeans(Call, K, 1)) for K in KS for _ in range(3)])
print(f"{NW} adjectives, {len(eps)} interviews, {n} clusterings (50 resamples x K = 6..14)")
print(f"agreement between two single restarts on the same data (ceiling for stability): adjusted Rand {same:.2f}")
D = 1 - M; np.fill_diagonal(D, 0)
Z = linkage(squareform(D, checks=False), method="complete")
for thr, name in ((0.2, "together in at least 80% of runs"), (0.4, "together in at least 60% of runs")):
    lab = fcluster(Z, t=thr, criterion="distance")
    groups = [np.where(lab == g)[0] for g in np.unique(lab)]
    groups = sorted([g for g in groups if len(g) >= 3], key=lambda g: -Call[g].sum())
    print(f"\nCORES: every pair {name}  ({sum(len(g) for g in groups)} of {NW} adjectives fall in {len(groups)} cores of 3 or more)")
    for g in groups:
        g = g[np.argsort(-Call[g].sum(1))]
        print(f"  [{len(g):>2}] " + " ".join(words[i] for i in g[:16]))
np.save(os.path.join(P, "out/mlm/cocluster.npy"), M); open(os.path.join(P, "out/mlm/cocluster_words.txt"), "w").write("\n".join(words))
