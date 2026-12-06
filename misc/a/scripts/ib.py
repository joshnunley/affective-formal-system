"""Information kept about slot predictions by different labellings of the words. Usage: python ib.py PROJECT_DIR"""
import collections
import os
import sys

import numpy as np
from sklearn.metrics import adjusted_rand_score

P = sys.argv[1]
rng = np.random.default_rng(0)
TAG = sys.argv[2] if len(sys.argv) > 2 else "bert-base-uncased"
z = np.load(os.path.join(P, f"out/mlm/slots_{TAG}.npz"), allow_pickle=True)
print("MODEL:", TAG)
Q, mass, ywords, word = z["Q"].astype(np.float64), z["mass"], list(z["ywords"]), list(z["word"])
yi = {w: i for i, w in enumerate(ywords)}
for s, w in enumerate(word):  # remove the masked word itself
    if w in yi:
        Q[s, yi[w]] = 0
Q = Q / np.maximum(Q.sum(1, keepdims=True), 1e-12)
EPS = 1e-6
vocab = set(open(os.path.join(P, "wordlist/vocab.txt")).read().split())


def load(f):
    d = {}
    for line in open(os.path.join(P, f), encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if p[0] in vocab and len(p) >= 4 and p[1].isdigit():
            d[p[0]] = (int(p[1]), p[2].strip()[:1])
    return d


A, B = load("wordlist/sort_A.tsv"), load("wordlist/sort_B.tsv")
lab = {w: (A[w][0], A[w][1]) for w in A if w in B and A[w] == B[w] and A[w][1] in "12"}
occ = collections.defaultdict(list)
for s, w in enumerate(word):
    occ[w].append(s)
print(f"slots {len(word)}, distinct words {len(occ)}, Y words {len(ywords)}, mean share of probability on Y {mass.mean():.2f}")


def profiles(ws):
    odd = np.array([Q[occ[w][0::2]].mean(0) for w in ws]) + EPS
    even = np.array([Q[occ[w][1::2]].mean(0) for w in ws]) + EPS
    odd /= odd.sum(1, keepdims=True)
    even /= even.sum(1, keepdims=True)
    pw = np.array([len(occ[w]) for w in ws], dtype=float)
    return odd, even, pw / pw.sum()


def info(labels, prof, pw):
    """I(T;Y) in bits for a hard labelling"""
    labels = np.asarray(labels)
    py = pw @ prof
    tot = 0.0
    for t in np.unique(labels):
        m = labels == t
        pt = pw[m].sum()
        pyt = (pw[m] @ prof[m]) / pt
        tot += pt * np.sum(pyt * np.log2(pyt / py))
    return tot


W = sorted(w for w in lab if len(occ[w]) >= 4)
odd, even, pw = profiles(W)
n = len(W)
full = info(np.arange(n), even, pw)
j18 = np.array([lab[w][0] * 2 + (lab[w][1] == "2") for w in W])
j9 = np.array([lab[w][0] for w in W])
val = np.array([lab[w][1] == "2" for w in W]).astype(int)
print(f"labelled words with at least 4 slots: {n}; words per pair: {dict(sorted(collections.Counter(j9.tolist()).items()))}")
print(f"I(W;Y) on the even half = {full:.3f} bits (each word its own label; the ceiling)")


def rep(name, labels):
    v = info(labels, even, pw)
    null = np.array([info(rng.permutation(labels), even, pw) for _ in range(2000)])
    print(f"  {name:<34} labels {len(np.unique(labels)):>2}  I = {v:.3f} bits ({100 * v / full:4.1f}% of ceiling)   random relabelling: mean {null.mean():.3f}, 95th {np.quantile(null, .95):.3f}, max {null.max():.3f}  z {(v - null.mean()) / null.std():+.1f}")
    return v


print("\nJOSH'S LABELLINGS, scored on the even half")
v2 = rep("favourable / unfavourable only", val)
v9 = rep("nine pairs, pole ignored", j9)
v18 = rep("nine pairs with pole (18 labels)", j18)

# ---- agglomerative information bottleneck on the odd half
def aib(prof, pw, ks):
    cl = [[i] for i in range(len(pw))]
    p = pw.copy()
    D = prof.copy()

    def cost_row(i, idxs):
        pi, pj = p[i], p[idxs]
        m = (pi * D[i][None, :] + pj[:, None] * D[idxs]) / (pi + pj)[:, None]
        kl_i = np.sum(D[i][None, :] * np.log2(D[i][None, :] / m), 1)
        kl_j = np.sum(D[idxs] * np.log2(D[idxs] / m), 1)
        return pi * kl_i + pj * kl_j

    alive = list(range(len(pw)))
    C = np.full((len(pw), len(pw)), np.inf)
    for a in range(len(pw)):
        others = np.arange(a + 1, len(pw))
        if len(others):
            C[a, others] = cost_row(a, others)
    out = {}
    while len(alive) > min(ks):
        sub = C[np.ix_(alive, alive)]
        a, b = np.unravel_index(sub.argmin(), sub.shape)
        i, j = alive[a], alive[b]
        D[i] = (p[i] * D[i] + p[j] * D[j]) / (p[i] + p[j])
        p[i] += p[j]
        cl[i] += cl[j]
        alive.remove(j)
        C[j, :] = np.inf
        C[:, j] = np.inf
        for o in alive:
            if o != i:
                c = cost_row(i, np.array([o]))[0]
                C[min(i, o), max(i, o)] = c
        if len(alive) in ks:
            labels = np.zeros(len(pw), dtype=int)
            for t, a_ in enumerate(alive):
                labels[cl[a_]] = t
            out[len(alive)] = labels
    return out


KS = [2, 3, 4, 6, 9, 12, 18, 24, 36, 60]
found = aib(odd, pw, set(KS))
print("\nBEST LABELLINGS FOUND on the odd half by agglomerative merging, scored on the even half")
for k in KS:
    if k in found:
        v = info(found[k], even, pw)
        print(f"  {k:>2} labels: I = {v:.3f} bits ({100 * v / full:4.1f}% of ceiling)")
print(f"\n  agreement of the found 18 labels with Josh's 18 (adjusted Rand, 0 = chance, 1 = identical): {adjusted_rand_score(j18, found[18]):.3f}")
print(f"  agreement of the found 9 labels with Josh's 9: {adjusted_rand_score(j9, found[9]):.3f}")
print(f"  agreement of the found 2 labels with favourable/unfavourable: {adjusted_rand_score(val, found[2]):.3f}")
print("\n  the found 9 labels (most frequent words in each; Josh's pair numbers for those words in brackets)")
for t in range(9):
    m = [i for i in range(n) if found[9][i] == t]
    m.sort(key=lambda i: -pw[i])
    comp = collections.Counter(j9[i] for i in m)
    print(f"   [{len(m):>3} words; pairs {dict(comp.most_common(3))}] " + " ".join(W[i] for i in m[:12]))

# ---- least mixed words per label, and where unplaced words fall
cent = {}
for t in np.unique(j18):
    m = j18 == t
    c = (pw[m] @ np.vstack([odd[m], even[m]]).reshape(2, m.sum(), -1).mean(0)) / pw[m].sum()
    cent[int(t)] = c
NAMES = {1: "pleasure", 2: "clean", 3: "satiety", 4: "excitement", 5: "love", 6: "safety", 7: "humour", 8: "beauty", 9: "amazement"}


def name(t):
    return f"{t // 2}{'-' if t % 2 else '+'} {NAMES[t // 2]}"


def kl_to(pv):
    return {t: float(np.sum(pv * np.log2(pv / c))) for t, c in cent.items()}


print("\nLEAST MIXED WORDS PER LABEL (closest to their label's average, by KL; at least 8 slots)")
allp = (odd + even) / 2
for t in sorted(cent):
    m = [i for i in range(n) if j18[i] == t and len(occ[W[i]]) >= 8]
    sc = []
    for i in m:
        k = kl_to(allp[i])
        own = k[t]
        other = min(v for tt, v in k.items() if tt != t)
        sc.append((own - other, W[i]))
    sc.sort()
    print(f"   {name(t):<16} " + " ".join(w for _, w in sc[:6]))

print("\nWHERE FREQUENT UNPLACED WORDS FALL (two nearest labels; and how spread the word is, 0 = one label, 1 = all equal)")
for w in ["good", "bad", "true", "important", "hard", "difficult", "great", "simple", "wrong", "useful", "natural", "easy", "smart", "proud", "exhausted"]:
    if w in occ and len(occ[w]) >= 4:
        pv = Q[occ[w]].mean(0) + EPS
        pv /= pv.sum()
        k = kl_to(pv)
        order = sorted(k, key=k.get)
        wts = np.array([2 ** (-k[t]) for t in order])
        wts /= wts.sum()
        ent = float(-(wts * np.log(wts)).sum() / np.log(len(wts)))
        print(f"   {w:<10} ({len(occ[w]):>3} slots)  {name(order[0])} ({k[order[0]]:.2f}), {name(order[1])} ({k[order[1]]:.2f})   spread {ent:.2f}")

print("\nSHARE OF PROBABILITY THE MODEL PUTS ON EVALUATIVE WORDS IN A WORD'S SLOTS (low = used technically)")
for w in ["amazing", "beautiful", "fun", "worried", "interesting", "blow", "odd", "surreal", "critical", "conspiracy", "pure", "clean", "deep", "secure", "risk"]:
    if w in occ:
        print(f"   {w:<12} {mass[occ[w]].mean():.3f}  ({len(occ[w])} slots)", end="")
print()

# ---- exemplars: 18 single words so that every slot has a highly ranked exemplar
allidx = np.arange(len(word))
tr, te = allidx[0::2], allidx[1::2]
L = np.log2(Q + 1e-9)


def cost(sel, rows):
    return float(-L[np.ix_(rows, sel)].max(1).mean())


sel = []
cur = np.full(len(tr), -np.inf)
for _ in range(18):
    gains = np.maximum(L[tr], cur[:, None]).mean(0)
    gains[sel] = -np.inf
    b = int(gains.argmax())
    sel.append(b)
    cur = np.maximum(cur, L[tr, b])
print("\nEXEMPLARS: 18 words chosen so every slot has a likely stand-in (found on half the slots)")
print("   " + " ".join(ywords[b] for b in sel))
jn = [yi[w] for w in ["pleasure", "pain", "hunger", "excitement", "boredom", "love", "safety", "fear", "humor", "anger", "beauty", "disgust", "horror", "skepticism", "clean", "dirty", "amazing"] if w in yi]
rc = np.array([cost(list(rng.choice(len(ywords), 18, replace=False)), te) for _ in range(500)])
print(f"   mean surprise of the best stand-in on the other half, in bits: found 18: {cost(sel, te):.2f};  Josh's pole names ({len(jn)} words): {cost(jn, te):.2f};  random 18 words: mean {rc.mean():.2f}, best 5% {np.quantile(rc, .05):.2f}")
