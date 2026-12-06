"""Search for nine axes whose linear sums best explain the state words.
Usage: python search_axes.py PROJECT_DIR MODEL_KEY
"""
import collections
import glob
import json
import os
import re
import sys

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

P, key = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(0)
words = open(os.path.join(P, "wordlist/vocab.txt")).read().split()
idx = {w: i for i, w in enumerate(words)}
E = np.load(os.path.join(P, f"out/emb/words_{key}.npy")).astype(np.float64)
mu = E.mean(0)

HUB = os.path.expanduser("~/.cache/huggingface/hub/")
PATHS = {"mpnet": "models--sentence-transformers--all-mpnet-base-v2", "bge": "models--BAAI--bge-large-en-v1.5"}
_m = {}


def embed_new(ws):
    if not _m:
        path = glob.glob(HUB + PATHS[key] + "/snapshots/*/")[0]
        _m["tok"] = AutoTokenizer.from_pretrained(path)
        _m["model"] = AutoModel.from_pretrained(path).eval()
    acc = 0
    for f in ["{}", "That is {}.", "I feel {}."]:
        x = _m["tok"]([f.format(w) for w in ws], return_tensors="pt", padding=True)
        with torch.no_grad():
            h = _m["model"](**x).last_hidden_state
        if key == "bge":
            e = h[:, 0]
        else:
            m = x["attention_mask"].unsqueeze(-1)
            e = (h * m).sum(1) / m.sum(1)
        acc = acc + torch.nn.functional.normalize(e, dim=1).numpy()
    return acc / 3


extra = {}


def vec(w):
    if w in idx:
        return E[idx[w]] - mu
    if w not in extra:
        extra[w] = embed_new([w])[0].astype(np.float64)
    return extra[w] - mu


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

# frequency over guest speech, for choosing candidate words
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
Xtr = np.array([vec(w) for w in train])
Xte = np.array([vec(w) for w in test])
print(f"model {key}: targets {len(targets)} (search half {len(train)}, held-out half {len(test)})")


def r2(axes, X):
    Q, _ = np.linalg.qr(np.array(axes).T)
    return float(((X @ Q) ** 2).sum() / (X ** 2).sum())


def pca_r2(k):
    _, _, vt = np.linalg.svd(Xtr, full_matrices=False)
    return r2(list(vt[:k]), Xte)


for k in (1, 3, 4, 9, 18, 50):
    print(f"  upper bound, first {k:>2} principal components of the search half, on held-out: {pca_r2(k):.3f}")

# ---- Josh's nine
NAMED = [("pleasure", "pain"), ("cleanliness", "dirtiness"), ("satiety", "hunger"), ("excitement", "boredom"),
         ("love", "abandonment"), ("safety", "fear"), ("humor", "anger"), ("beauty", "disgust"), ("amazement", "horror")]
named_axes = [vec(a) - vec(b) for a, b in NAMED]
# centroids of firm anchor words (same pair and pole from both sorters, both confidence >= 2)
poles = collections.defaultdict(list)
for w in agreed:
    if A[w][1] == B[w][1] and min(A[w][2], B[w][2]) >= 2:
        poles[(agreed[w], A[w][1])].append(w)
print("  anchor words per pole:", {f"{k[0]}{'+' if k[1] == '1' else '-'}": len(v) for k, v in sorted(poles.items())})
cent_axes = []
for i in range(1, 10):
    a = np.mean([vec(w) for w in poles[(i, "1")]], 0) if poles[(i, "1")] else vec(NAMED[i - 1][0])
    b = np.mean([vec(w) for w in poles[(i, "2")]], 0) if poles[(i, "2")] else vec(NAMED[i - 1][1])
    cent_axes.append(a - b)

# ---- candidates and random baseline
cand = [w for w in sorted(targets, key=lambda w: -freq[w]) if w in set(train)][:300]
C = np.array([vec(w) for w in cand])


def random_sets(k, n=500):
    out = []
    for _ in range(n):
        ii = rng.choice(len(cand), size=2 * k, replace=False)
        out.append(r2([C[ii[2 * j]] - C[ii[2 * j + 1]] for j in range(k)], Xte))
    return np.array(out)


rand9 = random_sets(9)


def report(label, axes, rand):
    v = r2(axes, Xte)
    print(f"  {label:<46} held-out R2 {v:.3f}   random sets of {len(axes)} pairs: mean {rand.mean():.3f}, 95th pct {np.quantile(rand, .95):.3f}, max {rand.max():.3f}   percentile of this set {100 * (rand < v).mean():.0f}")
    return v


print("\nJOSH'S NINE")
report("by pair names", named_axes, rand9)
report("by centroids of the sorters' anchor words", cent_axes, rand9)

# ---- greedy search with swap refinement over pairs of candidate words
ii, jj = np.triu_indices(len(cand), 1)
D = C[ii] - C[jj]


def gain_all(basis):
    """explained variance of the search half for each candidate axis added to the current basis"""
    if basis:
        Q, _ = np.linalg.qr(np.array(basis).T)
        Dr = D - (D @ Q) @ Q.T
        Xr = Xtr - (Xtr @ Q) @ Q.T
    else:
        Dr, Xr = D, Xtr
    G = Xr.T @ Xr
    num = np.einsum("ij,jk,ik->i", Dr, G, Dr)
    den = (Dr ** 2).sum(1)
    return np.where(den > 1e-9, num / np.maximum(den, 1e-9), 0.0)


def search(k):
    sel = []
    for _ in range(k):
        g = gain_all([D[s] for s in sel])
        g[sel] = -1
        sel.append(int(g.argmax()))
    for _ in range(2):  # swap refinement
        changed = False
        for pos in range(k):
            rest = sel[:pos] + sel[pos + 1:]
            g = gain_all([D[s] for s in rest])
            g[rest] = -1
            best = int(g.argmax())
            if best != sel[pos] and r2([D[s] for s in rest + [best]], Xtr) > r2([D[s] for s in sel], Xtr) + 1e-6:
                sel[pos] = best
                changed = True
        if not changed:
            break
    return sel


sel = search(9)
print("\nSEARCHED NINE PAIRS (found on the search half)")
for s in sel:
    print(f"   {cand[ii[s]]} - {cand[jj[s]]}")
report("searched nine pairs", [D[s] for s in sel], rand9)

# nine single words
def search_single(k):
    sel = []
    for _ in range(k):
        best, bv = None, -1
        Q = np.linalg.qr(C[sel].T)[0] if sel else None
        Cr = C - (C @ Q) @ Q.T if sel else C
        Xr = Xtr - (Xtr @ Q) @ Q.T if sel else Xtr
        G = Xr.T @ Xr
        g = np.einsum("ij,jk,ik->i", Cr, G, Cr) / np.maximum((Cr ** 2).sum(1), 1e-9)
        g[sel] = -1
        sel.append(int(g.argmax()))
    return sel


ss = search_single(9)
print("\nSEARCHED NINE SINGLE WORDS:", " ".join(cand[s] for s in ss), f"  held-out R2 {r2([C[s] for s in ss], Xte):.3f}")

# ---- reference sets
print("\nREFERENCE SETS")
osgood = [vec("good") - vec("bad"), vec("strong") - vec("weak"), vec("active") - vec("passive")]
report("Osgood three (good-bad, strong-weak, active-passive)", osgood, random_sets(3))
plut = [vec("joy") - vec("sadness"), vec("trust") - vec("disgust"), vec("fear") - vec("anger"), vec("surprise") - vec("anticipation")]
report("Plutchik four pairs", plut, random_sets(4))
report("good-bad alone", [vec("good") - vec("bad")], random_sets(1))

# ---- structure of Josh's axes
print("\nSTRUCTURE OF JOSH'S NINE (centroid version)")
Ax = np.array([a / np.linalg.norm(a) for a in cent_axes])
cos = Ax @ Ax.T
print("  cosine between axes (x100):")
for i in range(9):
    print("   " + " ".join(f"{100 * cos[i, j]:>4.0f}" for j in range(9)))
sv = np.linalg.svd(Ax, compute_uv=False) ** 2
print("  share of the nine axes' own variance on their first, second, third direction:", np.round(sv[:3] / sv.sum(), 2))
gb = vec("good") - vec("bad")
gb /= np.linalg.norm(gb)
print("  cosine of each axis with good-bad:", np.round(Ax @ gb, 2))
full = r2(cent_axes, Xte)
print("  loss in held-out R2 when one pair is dropped:", " ".join(f"{i + 1}:{full - r2(cent_axes[:i] + cent_axes[i + 1:], Xte):.3f}" for i in range(9)))

print("\nHOW SOME FREQUENT UNPLACED WORDS LOAD ON JOSH'S NINE (share of the word explained; largest axes)")
Q, _ = np.linalg.qr(Ax.T)
for w in ["good", "bad", "true", "important", "hard", "simple", "great", "wrong", "useful", "smart", "proud", "exhausted", "shallow"]:
    x = vec(w)
    coef, *_ = np.linalg.lstsq(Ax.T, x, rcond=None)
    share = float(((x @ Q) ** 2).sum() / (x ** 2).sum())
    top = np.argsort(-np.abs(coef))[:3]
    print(f"   {w:<10} {share:.2f}   " + ", ".join(f"pair {t + 1} {'first' if coef[t] > 0 else 'second'} pole" for t in top))
