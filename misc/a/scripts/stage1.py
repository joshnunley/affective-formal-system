"""Stage 1: coarse split of all adjectives; keep the categories that hold evaluative and state words.
Usage: python stage1.py PROJECT_DIR TAG K OUT_FILE"""
import collections, os, sys
import numpy as np
P, TAG, K, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
rng = np.random.default_rng(0)
z = np.load(os.path.join(P, f"out/mlm/slots_{TAG}.npz"), allow_pickle=True)
Q, mass, ywords = z["Q"].astype(np.float64), z["mass"].astype(np.float64), list(z["ywords"])
word = np.array(list(z["word"]))
yi = {w: i for i, w in enumerate(ywords)}
for s, w in enumerate(word):
    if w in yi: Q[s, yi[w]] = 0
keep = Q.sum(1) > 0
Q, mass, word = Q[keep], mass[keep], word[keep]
Q /= Q.sum(1, keepdims=True)
cnt = collections.Counter(word)
words = sorted(w for w, c in cnt.items() if c >= 20)
widx = {w: i for i, w in enumerate(words)}
sel = np.array([w in widx for w in word])
C = np.zeros((len(words), len(ywords)))
np.add.at(C, np.array([widx[w] for w in word[sel]]), Q[sel] * mass[sel, None])
base = C.sum(0) / C.sum()
Pw = (C + 0.5 * base) / (C.sum(1, keepdims=True) + 0.5)
logP = np.log2(Pw); wts = C.sum(1)
best, bl = np.inf, None
for _ in range(30):
    cent = Pw[rng.choice(len(Pw), K, replace=False)]; lab = None
    for _ in range(60):
        d = (Pw * logP).sum(1)[:, None] - Pw @ np.log2(cent).T
        new = d.argmin(1)
        if lab is not None and (new == lab).all(): break
        lab = new
        for k in range(K):
            m = lab == k
            cent[k] = (C[m].sum(0) + 0.5 * base) / (C[m].sum() + 0.5) if m.any() else Pw[rng.integers(len(Pw))]
    obj = float((wts * d[np.arange(len(lab)), lab]).sum())
    if obj < best: best, bl = obj, lab.copy()
ev = {}
for line in open(os.path.join(P, "wordlist/evaluative.tsv"), encoding="utf-8"):
    p = line.rstrip("\n").split("\t")
    if len(p) >= 3: ev[p[0]] = p[2].strip()
mathvocab = set(open(os.path.join(P, "wordlist/vocab.txt")).read().split())
print(f"{len(words)} adjectives with at least 20 slots; coarse split into {K}")
kept = []
for k in sorted(range(K), key=lambda k: -C[bl == k].sum()):
    m = np.where(bl == k)[0]; m = m[np.argsort(-C[m].sum(1))]
    known = [words[i] for i in m if words[i] in mathvocab]
    share = np.mean([ev.get(w) in ("2", "3") for w in known]) if known else 0
    flag = share >= 0.5
    if flag: kept += [words[i] for i in m]
    print(f"  [{'KEEP' if flag else 'drop'}] {len(m):>3} words, share marked evaluative by the blind marker {share:.2f}: " + " ".join(words[i] for i in m[:14]))
open(OUT, "w").write("\n".join(kept) + "\n")
print("kept", len(kept), "state and evaluation adjectives")
