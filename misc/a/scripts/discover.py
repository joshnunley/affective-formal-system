"""How many categories do the data support? No reference to any proposed list in the fitting.
Usage: python discover.py PROJECT_DIR TAG [variant]   variant: all | plain (drops -ly, -ing/-ed and noun-suffix words)
Words are clustered by the fillers a pretrained model predicts for their slots (KL k-means, 8 restarts).
Three curves over the number of categories K:
  A. held-out words: categories built on 4/5 of the words; each unseen word is assigned from half of its
     interviews and scored on the other half (bits saved per slot against no categories).
  B. held-out interviews: categories and their filler distributions from 4/5 of interviews, scored on the rest.
  C. stability: categories built separately on two disjoint halves of the interviews; adjusted Rand agreement.
"""
import collections
import os
import sys

import numpy as np
from sklearn.metrics import adjusted_rand_score

P, TAG = sys.argv[1], sys.argv[2]
VAR = sys.argv[3] if len(sys.argv) > 3 else "all"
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


def plain(w):
    return not w.endswith(("ly", "ing", "ed", "ness", "ment", "tion", "sion", "ity", "ism", "ance", "ence", "s"))


cnt = collections.Counter(word)
MIN = 20
SUBSET = set(open(sys.argv[4]).read().split()) if len(sys.argv) > 4 else None
words = sorted(w for w, c in cnt.items() if c >= MIN and (VAR == "all" or plain(w)) and (SUBSET is None or w in SUBSET))
widx = {w: i for i, w in enumerate(words)}
sel = np.array([w in widx for w in word])
Q, mass, word, episode = Q[sel], mass[sel], word[sel], episode[sel]
wi = np.array([widx[w] for w in word])
eps = sorted(set(episode))
ehalf = {e: k % 2 for k, e in enumerate(rng.permutation(eps))}
efold = {e: k % 5 for k, e in enumerate(rng.permutation(eps))}
h = np.array([ehalf[e] for e in episode])
f5 = np.array([efold[e] for e in episode])
NW, NY = len(words), len(ywords)
print(f"MODEL {TAG}, variant {VAR}: {NW} words with at least {MIN} slots, {len(word)} slots, {len(eps)} interviews, {NY} fillers")


def counts(mask):
    c = np.zeros((NW, NY))
    np.add.at(c, wi[mask], Q[mask] * mass[mask, None])
    return c


def norm(c, base, a=0.5):
    return (c + a * base[None, :]) / (c.sum(1, keepdims=True) + a)


def kmeans(C, K, base, restarts=8, iters=40):
    """KL k-means on word count rows C (weights = row sums). Returns labels."""
    wts = C.sum(1)
    Pw = norm(C, base)
    logP = np.log2(Pw)
    best, bl = np.inf, None
    for _ in range(restarts):
        cent = Pw[rng.choice(len(Pw), K, replace=False)]
        lab = None
        for _ in range(iters):
            # KL(p_w || cent_k) = sum p log p - sum p log cent
            d = (Pw * logP).sum(1)[:, None] - Pw @ np.log2(cent).T
            new = d.argmin(1)
            if lab is not None and (new == lab).all():
                break
            lab = new
            for k in range(K):
                m = lab == k
                if m.any():
                    cc = C[m].sum(0)
                    cent[k] = (cc + 0.5 * base) / (cc.sum() + 0.5)
                else:
                    cent[k] = Pw[rng.integers(len(Pw))]
        obj = float((wts * d[np.arange(len(lab)), lab]).sum())
        if obj < best:
            best, bl = obj, lab.copy()
    return bl


def centroids(C, lab, K, base):
    out = np.zeros((K, NY))
    for k in range(K):
        cc = C[lab == k].sum(0)
        out[k] = (cc + 0.5 * base) / (cc.sum() + 0.5)
    return out


Call = counts(np.ones(len(word), bool))
base_all = Call.sum(0) / Call.sum()
C0, C1 = counts(h == 0), counts(h == 1)
wfold = rng.integers(0, 5, NW)
KS = [2, 4, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 20, 28, 40, 64]
KS = [k for k in KS if k < NW // 3]
print(f"\n{'K':>3} {'A held-out words':>18} {'B held-out interviews':>22} {'C stability':>12}")
res = {}
for K in KS:
    # A. held-out words
    a_num = a_den = 0.0
    for fo in range(5):
        tr = wfold != fo
        lab = kmeans(Call[tr], K, base_all)
        cent = centroids(Call[tr], lab, K, base_all)
        lc = np.log2(cent)
        for i in np.where(~tr)[0]:
            if C0[i].sum() == 0 or C1[i].sum() == 0:
                continue
            for src, dst in ((C0[i], C1[i]), (C1[i], C0[i])):
                p = (src + 0.5 * base_all) / (src.sum() + 0.5)
                k = int((-(p[None, :] * lc).sum(1)).argmin())
                a_num += float((dst * (lc[k] - np.log2(base_all))).sum())
                a_den += dst.sum()
    A = a_num / a_den
    # B. held-out interviews
    b_num = b_den = 0.0
    for fo in range(5):
        ctr, cte = counts(f5 != fo), counts(f5 == fo)
        b = ctr.sum(0) / ctr.sum()
        lab = kmeans(ctr, K, b)
        cent = centroids(ctr, lab, K, b)
        b_num += float((cte * (np.log2(cent[lab]) - np.log2(b)[None, :])).sum())
        b_den += cte.sum()
    Bv = b_num / b_den
    # C. stability
    ok = (C0.sum(1) > 0) & (C1.sum(1) > 0)
    l0 = kmeans(C0[ok], K, base_all)
    l1 = kmeans(C1[ok], K, base_all)
    Cv = adjusted_rand_score(l0, l1)
    res[K] = (A, Bv, Cv)
    print(f"{K:>3} {A:>18.4f} {Bv:>22.4f} {Cv:>12.3f}", flush=True)

bestA = max(res, key=lambda k: res[k][0])
bestC = max(res, key=lambda k: res[k][2])
print(f"\nbest K by held-out words: {bestA};  most stable K: {bestC}")
direction = {}
for line in open(os.path.join(P, "wordlist/evaluative.tsv"), encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 2:
        direction[p[0]] = p[1].strip()
for K in sorted({bestA, 9, 10} if SUBSET is None else {6, 8, 9, 10, 12}):
    if K not in res:
        continue
    lab = kmeans(Call, K, base_all, restarts=20)
    print(f"\nCATEGORIES AT K = {K} (most frequent words; share of favourable among words marked + or -)")
    order = sorted(range(K), key=lambda k: -Call[lab == k].sum())
    for k in order:
        m = np.where(lab == k)[0]
        m = m[np.argsort(-Call[m].sum(1))]
        d = [direction.get(words[i]) for i in m]
        pos, neg = d.count("+"), d.count("-")
        fav = f"{pos / (pos + neg):.2f}" if pos + neg else "  - "
        print(f"  [{len(m):>3} words, favourable {fav}] " + " ".join(words[i] for i in m[:14]))
    np.save(os.path.join(P, f"out/mlm/discover_{TAG}_{VAR}_K{K}.npy"), np.array([words, lab.astype(str)], dtype=object))
    print(f"  NESTED SPLIT AND EXEMPLARS AT K = {K}: each category split in two by the same objective; exemplar = the word whose own profile loses the fewest bits standing in for its half")
    Pw = norm(Call, base_all)
    logPw = np.log2(Pw)
    wts = Call.sum(1)

    def medoid(idx):
        sub, lsub = Pw[idx], logPw[idx]
        ent = (sub * lsub).sum(1)
        cost = (wts[idx][:, None] * (ent[:, None] - sub @ lsub.T)).sum(0)   # column e: bits lost using e for all
        return words[idx[int(cost.argmin())]]

    def favshare(idx):
        d = [direction.get(words[i]) for i in idx]
        pos, neg = d.count("+"), d.count("-")
        return f"{pos / (pos + neg):.2f}" if pos + neg else "-"

    for k in order:
        m = np.where(lab == k)[0]
        if len(m) < 4:
            print(f"    (category of {len(m)} words not split) {medoid(m)}")
            continue
        sub = kmeans(Call[m], 2, base_all, restarts=20)
        a, b = m[sub == 0], m[sub == 1]
        if len(a) == 0 or len(b) == 0:
            print(f"    (no split found) {medoid(m)}")
            continue
        print(f"    {medoid(a):<16} ({len(a):>3} words, favourable {favshare(a)})   /   {medoid(b):<16} ({len(b):>3} words, favourable {favshare(b)})")
