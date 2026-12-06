"""Pilot on the generated passages. Usage: python sit_pilot.py PROJECT_DIR
Readout for each passage: "<passage> In other words, they felt [MASK]."  (same slot for everyone)
Views = independent writers of the same situation. Dimensions are counted by agreement across writers
on situations the fit has not seen."""
import collections, os, re, sys
import numpy as np, torch
from transformers import AutoModelForMaskedLM, AutoTokenizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
P = sys.argv[1]; rng = np.random.default_rng(0)
grid = {}
for l in open(P + "/gen/grid.tsv", encoding="utf-8"):
    n, who, s = l.rstrip("\n").split("\t"); grid[int(n)] = (who, s)
W = {}
for w in "ABC":
    d = {}
    for l in open(P + f"/gen/writer_{w}.tsv", encoding="utf-8"):
        p = l.rstrip("\n").split("\t", 1)
        if len(p) == 2 and p[0].strip().isdigit() and len(p[1].split()) >= 20: d[int(p[0])] = p[1]
    W[w] = d
all3 = sorted(set(W["A"]) & set(W["B"]) & set(W["C"])); bc = sorted(set(W["B"]) & set(W["C"]))
print(f"situations with all three writers: {len(all3)}; with writers B and C: {len(bc)}")
NAME = "answerdotai/ModernBERT-base"; tok = AutoTokenizer.from_pretrained(NAME); DEV = "mps"
model = AutoModelForMaskedLM.from_pretrained(NAME).eval().to(DEV)
PRO = re.compile(r"\b(I|me|my|mine|myself|you|your|yours|yourself|yourselves|he|him|his|himself|she|her|hers|herself|we|us|our|ours|ourselves|they|them|their|theirs|themselves)\b", re.I)
def readout(texts, bs=16):
    texts = [PRO.sub(tok.mask_token, t) for t in texts]
    V, LP = [], []
    for s in range(0, len(texts), bs):
        x = tok([t + " In other words, they felt " + tok.mask_token + "." for t in texts[s:s + bs]], return_tensors="pt", padding=True, truncation=True, max_length=200).to(DEV)
        with torch.no_grad():
            h = model.model(**x).last_hidden_state; ism = x["input_ids"] == tok.mask_token_id
            idx = (ism.float() * torch.arange(ism.shape[1], device=DEV)).argmax(1)
            v = model.head(h[torch.arange(len(idx), device=DEV), idx]); lp = torch.log_softmax(model.decoder(v).float(), -1)
        V.append(v.float().cpu().numpy()); LP.append(lp.cpu().numpy().astype(np.float32))
    return np.vstack(V), np.vstack(LP)
X, LPs = {}, {}
for w in "ABC":
    ids = bc if w in "BC" else all3
    X[w], LPs[w] = readout([W[w][i] for i in ids]); X[w] = dict(zip(ids, X[w])); LPs[w] = dict(zip(ids, LPs[w]))
allLP = np.vstack([np.array(list(LPs[w].values())) for w in "ABC"])
FV = np.argsort(-allLP.mean(0))[:400]
FV = np.array([t for t in FV if tok.decode(int(t)).strip().isalpha() and len(tok.decode(int(t)).strip()) > 2 and tok.decode(int(t)).strip().islower()])[:300]
print("readout vocabulary (the 300 words the model most often puts after 'they felt'); first 60:", ", ".join(tok.decode(int(t)).strip() for t in FV[:60]))
for w in "ABC":
    X[w] = {i: LPs[w][i][FV] - LPs[w][i][FV].mean() for i in LPs[w]}
ex = all3[:3]
for i in ex:
    print(f"\n  situation: {grid[i][1]} [{grid[i][0]}]")
    for w in "ABC": print(f"    writer {w} readout: " + ", ".join(tok.decode(int(t)).strip() for t in np.argsort(-LPs[w][i])[:6]))

def prep(M, k):
    M = M - M.mean(0); U, S, Vt = np.linalg.svd(M, full_matrices=False); return U[:, :k] * np.sqrt(len(M))
def cca(A, B, reg=0.2):
    Ca = A.T @ A / len(A) + reg * np.eye(A.shape[1]); Cb = B.T @ B / len(B) + reg * np.eye(B.shape[1])
    Wa = np.linalg.inv(np.linalg.cholesky(Ca)).T; Wb = np.linalg.inv(np.linalg.cholesky(Cb)).T
    U, S, Vt = np.linalg.svd(Wa.T @ (A.T @ B / len(A)) @ Wb); return Wa @ U, Wb @ Vt.T
def curve(ids, a, b, k=40, R=30, reps=5):
    A = prep(np.array([X[a][i] for i in ids]), k); B = prep(np.array([X[b][i] for i in ids]), k); n = len(ids)
    out = np.zeros((reps, R)); nulls = []
    for rep in range(reps):
        folds = rng.permutation(n) % 10; UA = np.zeros((n, R)); UB = np.zeros((n, R))
        for f in range(10):
            tr, te = folds != f, folds == f
            Wa, Wb = cca(A[tr] - A[tr].mean(0), B[tr] - B[tr].mean(0))
            UA[te] = (A[te] - A[tr].mean(0)) @ Wa[:, :R]; UB[te] = (B[te] - B[tr].mean(0)) @ Wb[:, :R]
        for r in range(R):
            out[rep, r] = np.corrcoef(UA[:, r], UB[:, r])[0, 1]
            nulls += [np.corrcoef(UA[:, r], UB[rng.permutation(n), r])[0, 1] for _ in range(20)]
    return out.mean(0), out.std(0), float(np.quantile(nulls, 0.95))
print("\nHELD-OUT AGREEMENT BETWEEN WRITERS, by component (10-fold over situations, 5 repeats)")
res = {}
for a, b, ids in (("A", "B", all3), ("A", "C", all3), ("B", "C", all3), ("B", "C", bc)):
    m, s, thr = curve(ids, a, b); K = 0
    while K < len(m) and m[K] > thr: K += 1
    res[(a, b, len(ids))] = (m, K)
    print(f"  writers {a},{b}, {len(ids)} situations; null 95th pct {thr:.2f}; leading components above null: {K}; total above null: {int((m > thr).sum())}")
    print("     " + " ".join(f"{i + 1}:{v:.2f}" for i, v in enumerate(m[:24])))
# shared axes from B and C on the larger set
ids = bc; n = len(ids); KK = max(3, min(res[("B", "C", len(bc))][1], 14))
A = prep(np.array([X["B"][i] for i in ids]), 40); B = prep(np.array([X["C"][i] for i in ids]), 40)
Wa, Wb = cca(A - A.mean(0), B - B.mean(0)); S = ((A - A.mean(0)) @ Wa[:, :KK] + (B - B.mean(0)) @ Wb[:, :KK]) / 2
def varimax(L, it=300):
    Rm = np.eye(L.shape[1])
    for _ in range(it):
        Lr = L @ Rm; u, s, vt = np.linalg.svd(L.T @ (Lr ** 3 - Lr @ np.diag((Lr ** 2).sum(0)) / len(L))); Rm = u @ vt
    return L @ Rm
V = varimax(S); V = V / V.std(0)
LPm = np.array([(LPs["B"][i] + LPs["C"][i]) / 2 for i in ids]); base = LPm.mean(0)
good, bad = tok.encode(" good", add_special_tokens=False)[0], tok.encode(" bad", add_special_tokens=False)[0]
val = LPm[:, good] - LPm[:, bad]
keepv = FV
print(f"\nAXES ({KK} shared axes from writers B and C on {n} situations, rotated). For each end: the readout words that rise most, then two situations.")
for k in np.argsort(-np.abs([np.corrcoef(V[:, k], val)[0, 1] for k in range(KK)])):
    print(f" axis {k + 1}  (correlation with good-versus-bad readout {np.corrcoef(V[:, k], val)[0, 1]:+.2f})")
    for sign, name in ((1, "+"), (-1, "-")):
        o = np.argsort(-sign * V[:, k])[:25]
        d = LPm[o].mean(0) - base
        words = [tok.decode(int(t)).strip() for t in keepv[np.argsort(-d[keepv])[:10]]]
        print(f"    {name} words: " + ", ".join(words))
        print(f"      e.g. " + " | ".join(grid[ids[i]][1] for i in o[:2]))
who = np.array([grid[i][0] for i in ids])
for name, lab in (("individual vs group (I/you/he/she vs we/they)", np.isin(who, ["we", "they (a group)"]).astype(int)), ("self vs other (I/we vs you/he/she/they)", np.isin(who, ["I", "we"]).astype(int))):
    acc = cross_val_score(LogisticRegression(max_iter=2000), V, lab, cv=5).mean(); maj = max(lab.mean(), 1 - lab.mean())
    best = max(range(KK), key=lambda k: abs(np.corrcoef(V[:, k], lab)[0, 1]))
    print(f"\n{name}: predicted from the axes with accuracy {acc:.2f} (baseline {maj:.2f}); strongest single axis {best + 1}, correlation {np.corrcoef(V[:, best], lab)[0, 1]:+.2f}")
# specificity of words: how concentrated are the situations a word appears in
txt = {i: (W["B"][i] + " " + W["C"][i] + " " + W["A"].get(i, "")).lower() for i in ids}
Vn = V / np.linalg.norm(V, axis=1, keepdims=True); pos = {i: k for k, i in enumerate(ids)}
def conc(members):
    M = Vn[members]; s = M @ M.T; m = len(members); return (s.sum() - m) / (m * (m - 1))
print("\nSPECIFICITY: mean similarity between situations a word appears in (higher = used in fewer kinds of situation). Chance is about 0.")
cands = ["good","bad","beautiful","nice","great","hungry","tired","afraid","scared","dirty","clean","funny","lonely","bored","pain","hurt","cold","warm","love","proud","ashamed","angry","safe","quiet","delicious","rotten","smell","sleep","laugh","dead","sweet","strange","happy","sad","sorry","fear","relief","shame","joy","grief","hunger","disgust","wonder","glad","sick"]
rows = []
for w in cands:
    mem = [pos[i] for i in ids if re.search(r"\b" + w + r"\w{0,3}\b", txt[i])]
    if len(mem) >= 6: rows.append((conc(mem), w, len(mem)))
for c, w, m in sorted(rows, reverse=True): print(f"   {w:<10} {c:+.2f}  ({m} situations)")
