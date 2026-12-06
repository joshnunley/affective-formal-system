"""Nine valence pairs (18 words) that best explain the other evaluative words, on standard GloVe vectors.
Usage: python search_glove.py PROJECT_DIR [n_evals]
An axis is (favourable word - unfavourable word). A set of nine axes is scored by the share of the
other evaluative words' variance it reconstructs by least squares, on a held-out half of the words.
"""
import collections
import gzip
import json
import os
import re
import sys

import numpy as np

P = sys.argv[1]
N_EVALS = int(sys.argv[2]) if len(sys.argv) > 2 else 300000
KEY = sys.argv[3] if len(sys.argv) > 3 else "glove"
rng = np.random.default_rng(0)
vocab = open(os.path.join(P, "wordlist/vocab.txt")).read().split()
NAMED = [("pleasure", "pain"), ("cleanliness", "dirtiness"), ("satiety", "hunger"), ("excitement", "boredom"),
         ("love", "abandonment"), ("safety", "fear"), ("humor", "anger"), ("beauty", "disgust"), ("amazement", "horror")]
EXTRA = {w for p in NAMED for w in p} | {"good", "bad", "strong", "weak", "active", "passive", "joy", "sadness",
                                          "trust", "anticipation", "surprise", "skepticism", "humour"}
cache = os.path.join(P, f"out/emb/{KEY}_vocab.npz")
if os.path.exists(cache):
    z = np.load(cache, allow_pickle=True)
    gw, gv = list(z["words"]), z["vecs"]
else:
    need = set(vocab) | EXTRA
    gw, gv = [], []
    with gzip.open(os.path.join(P, "data/glove/glove-wiki-gigaword-300.gz"), "rt", encoding="utf-8") as fh:
        first = fh.readline().split()
        if len(first) > 2:  # no header line
            if first[0] in need:
                gw.append(first[0]); gv.append(np.array(first[1:], dtype=np.float32))
        for line in fh:
            w, rest = line.split(" ", 1)
            if w in need:
                gw.append(w); gv.append(np.array(rest.split(), dtype=np.float32))
    gv = np.array(gv)
    np.savez(cache, words=np.array(gw, dtype=object), vecs=gv)
idx = {w: i for i, w in enumerate(gw)}
E = gv.astype(np.float64)
E /= np.linalg.norm(E, axis=1, keepdims=True)
mu = E[[idx[w] for w in vocab if w in idx]].mean(0)
print(f"{KEY} {E.shape[1]}d: {sum(w in idx for w in vocab)} of {len(vocab)} vocabulary words found; named words missing: {[w for w in EXTRA if w not in idx]}")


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
direction = {}
ev = set()
for line in open(os.path.join(P, "wordlist/evaluative.tsv"), encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if p[0] in idx and len(p) >= 3 and p[2].strip() in ("2", "3"):
        ev.add(p[0])
        direction[p[0]] = p[1].strip()
for w in agreed:
    if A[w][1] == B[w][1] and w not in direction:
        direction[w] = "+" if A[w][1] == "1" else "-"
targets = sorted(ev | set(agreed))

turns = json.load(open(os.path.join(P, "out/turns.json")))
HOSTS = {"Lex Fridman", "STROGATZ", "LEVIN", "ANNOUNCER", "QUESTION", "QA"}
freq = collections.Counter()
for ep, ts in turns.items():
    for name, text in ts:
        if name not in HOSTS:
            freq.update(re.findall(r"[a-z]+", text.lower()))

perm = rng.permutation(len(targets))
half = len(targets) // 2
train = [targets[i] for i in perm[:half]]
test = [targets[i] for i in perm[half:]]
print(f"targets {len(targets)}: search half {len(train)}, held-out half {len(test)}")

NPOOL = 200
pos = [w for w in sorted(train, key=lambda w: -freq[w]) if direction.get(w) == "+"][:NPOOL]
neg = [w for w in sorted(train, key=lambda w: -freq[w]) if direction.get(w) == "-"][:NPOOL]
Pm = np.array([vec(w) for w in pos])
Nm = np.array([vec(w) for w in neg])
print(f"candidate poles: {len(pos)} favourable x {len(neg)} unfavourable = {len(pos) * len(neg)} possible pairs")


def make(variant):
    """returns a function mapping a matrix of word vectors to the scoring space"""
    if variant == "full":
        return lambda X: X
    v = Pm.mean(0) - Nm.mean(0)
    v /= np.linalg.norm(v)
    return lambda X: X - np.outer(X @ v, v)


def run(variant):
    T = make(variant)
    print("\n" + "=" * 100)
    print("VARIANT:", "all structure" if variant == "full" else "general favourable-unfavourable direction removed first")

    def gram(ws, exclude=()):
        X = T(np.array([vec(w) for w in ws if w not in exclude]))
        return X.T @ X

    Gtr, Gte = gram(train), gram(test)

    def score(axes, G):
        Q, _ = np.linalg.qr(T(np.array(axes)).T)
        return float(np.trace(Q.T @ G @ Q) / np.trace(G))

    for k in (1, 3, 9, 18):
        w, v = np.linalg.eigh(Gtr)
        print(f"  upper bound: first {k:>2} principal components -> held-out R2 {score(list(v[:, -k:].T), Gte):.3f}")

    def axes_of(sel):
        return [Pm[i] - Nm[j] for i, j in sel]

    rand = np.array([score(axes_of(list(zip(rng.choice(len(pos), 9, replace=False), rng.choice(len(neg), 9, replace=False)))), Gte) for _ in range(3000)])
    print(f"  random sets of nine valence pairs: mean {rand.mean():.3f}  95th pct {np.quantile(rand, .95):.3f}  99.9th {np.quantile(rand, .999):.3f}  max {rand.max():.3f}")

    def pct(v):
        return 100 * (rand < v).mean()

    named = [vec(a) - vec(b) for a, b in NAMED if a in idx and b in idx]
    poles = collections.defaultdict(list)
    for w in agreed:
        if A[w][1] == B[w][1] and min(A[w][2], B[w][2]) >= 2:
            poles[(agreed[w], A[w][1])].append(w)
    cent = []
    for i in range(1, 10):
        a = np.mean([vec(w) for w in poles[(i, "1")]], 0) if poles[(i, "1")] else vec(NAMED[i - 1][0])
        b = np.mean([vec(w) for w in poles[(i, "2")]], 0) if poles[(i, "2")] else vec(NAMED[i - 1][1])
        cent.append(a - b)
    s_named, s_cent = score(named, Gte), score(cent, Gte)
    print(f"  JOSH'S NINE by pair names ({len(named)} axes found): held-out R2 {s_named:.3f}  (percentile among random sets {pct(s_named):.1f})")
    print(f"  JOSH'S NINE by centroids of anchor words:  held-out R2 {s_cent:.3f}  (percentile among random sets {pct(s_cent):.1f})")

    # ---- search: greedy start, then evolutionary refinement on the search half
    def greedy():
        sel = []
        for _ in range(9):
            best, bv = None, -1
            base = axes_of(sel)
            if base:
                Q, _ = np.linalg.qr(T(np.array(base)).T)
                Gr = Gtr - Gtr @ Q @ Q.T - Q @ Q.T @ Gtr + Q @ (Q.T @ Gtr @ Q) @ Q.T
                Pr, Nr = T(Pm) - T(Pm) @ Q @ Q.T, T(Nm) - T(Nm) @ Q @ Q.T
            else:
                Gr, Pr, Nr = Gtr, T(Pm), T(Nm)
            PG, NG = Pr @ Gr, Nr @ Gr
            num = (PG * Pr).sum(1)[:, None] + (NG * Nr).sum(1)[None, :] - 2 * PG @ Nr.T
            den = (Pr ** 2).sum(1)[:, None] + (Nr ** 2).sum(1)[None, :] - 2 * Pr @ Nr.T
            g = num / np.maximum(den, 1e-9)
            used_p = {i for i, _ in sel}
            used_n = {j for _, j in sel}
            g[list(used_p), :] = -1
            g[:, list(used_n)] = -1
            i, j = np.unravel_index(g.argmax(), g.shape)
            sel.append((int(i), int(j)))
        return sel

    best = greedy()
    best_s = score(axes_of(best), Gtr)
    g_s = best_s
    evals = 0
    pop = [(best_s, best)]
    for _ in range(11):  # random starts as well
        s = list(zip(rng.choice(len(pos), 9, replace=False).tolist(), rng.choice(len(neg), 9, replace=False).tolist()))
        pop.append((score(axes_of(s), Gtr), s))
    while evals < N_EVALS:
        sc, s = pop[rng.integers(len(pop))]
        s = list(s)
        k = rng.integers(9)
        i, j = s[k]
        if rng.random() < 0.5:
            i = int(rng.integers(len(pos)))
            if any(i == a for a, _ in s):
                continue
        else:
            j = int(rng.integers(len(neg)))
            if any(j == b for _, b in s):
                continue
        s[k] = (i, j)
        v = score(axes_of(s), Gtr)
        evals += 1
        worst = min(range(len(pop)), key=lambda q: pop[q][0])
        if v > pop[worst][0]:
            pop[worst] = (v, s)
    pop.sort(key=lambda t: -t[0])
    best_s, best = pop[0]
    s_found = score(axes_of(best), Gte)
    print(f"  SEARCHED NINE (greedy start {g_s:.3f} on the search half, after {evals} evaluations {best_s:.3f}): held-out R2 {s_found:.3f}  (percentile {pct(s_found):.1f})")
    for i, j in best:
        print(f"       {pos[i]:<14} / {neg[j]}")

    # ---- how much does the searched set resemble Josh's
    def overlap(a, b):
        Qa, _ = np.linalg.qr(T(np.array(a)).T)
        Qb, _ = np.linalg.qr(T(np.array(b)).T)
        return float((np.linalg.svd(Qa.T @ Qb, compute_uv=False) ** 2).mean())

    ro = [overlap(axes_of(list(zip(rng.choice(len(pos), 9, replace=False), rng.choice(len(neg), 9, replace=False)))), cent) for _ in range(1000)]
    print(f"  overlap of the searched nine's space with Josh's nine (0 to 1): {overlap(axes_of(best), cent):.3f}; random sets with Josh's nine: mean {np.mean(ro):.3f}, 95th pct {np.quantile(ro, .95):.3f}")
    Sa = T(np.array(axes_of(best)))
    Sa /= np.linalg.norm(Sa, axis=1, keepdims=True)
    Ca = T(np.array(cent))
    Ca /= np.linalg.norm(Ca, axis=1, keepdims=True)
    cs = Sa @ Ca.T
    print("  each searched pair's closest of Josh's pairs (cosine):")
    for q, (i, j) in enumerate(best):
        k = int(np.abs(cs[q]).argmax())
        print(f"       {pos[i]:<14} / {neg[j]:<14} -> pair {k + 1} ({NAMED[k][0]}/{NAMED[k][1]})  {cs[q, k]:+.2f}")
    full = score(cent, Gte)
    print("  loss in held-out R2 when one of Josh's pairs is dropped:", " ".join(f"{i + 1}:{full - score(cent[:i] + cent[i + 1:], Gte):.3f}" for i in range(9)))


run("full")
run("no_valence")
