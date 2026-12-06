"""Cross-view analysis of the probe vectors. Usage: python probe_analyze.py PROJECT_DIR"""
import os, sys, collections
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
P = sys.argv[1]
rng = np.random.default_rng(0)
z = np.load(os.path.join(P, "out/probe/stage1.npz"), allow_pickle=True)
XA, XB, lem, pos, freq = z["XA"].astype(float), z["XB"].astype(float), list(z["lemmas"]), np.array(list(z["pos"])), z["freq"]
n = len(lem)
print(f"{n} lemmas; word classes {dict(collections.Counter(pos))}")
def prep(X, k=80):
    X = X - X.mean(0)
    U, S, Vt = np.linalg.svd(X, full_matrices=False)
    return U[:, :k] * np.sqrt(len(X)), S
A, SA = prep(XA); B, SB = prep(XB)   # whitened scores, top 80 directions
R = 40
def cca(Atr, Btr, reg=0.1):
    # Atr, Btr roughly white; ridge-regularised CCA through SVD of the cross-covariance
    Ca = Atr.T @ Atr / len(Atr) + reg * np.eye(Atr.shape[1]); Cb = Btr.T @ Btr / len(Btr) + reg * np.eye(Btr.shape[1])
    Wa = np.linalg.inv(np.linalg.cholesky(Ca)).T; Wb = np.linalg.inv(np.linalg.cholesky(Cb)).T
    U, S, Vt = np.linalg.svd(Wa.T @ (Atr.T @ Btr / len(Atr)) @ Wb)
    return Wa @ U, Wb @ Vt.T
folds = rng.permutation(n) % 10
held = np.zeros((10, R)); null = []
UA = np.zeros((n, R)); UB = np.zeros((n, R))
for f in range(10):
    tr, te = folds != f, folds == f
    ma, mb = A[tr].mean(0), B[tr].mean(0)
    Wa, Wb = cca(A[tr] - ma, B[tr] - mb)
    ua, ub = (A[te] - ma) @ Wa[:, :R], (B[te] - mb) @ Wb[:, :R]
    UA[te], UB[te] = ua, ub
for r in range(R):
    held[:, r] = np.corrcoef(UA[:, r], UB[:, r])[0, 1]
    for _ in range(200):
        null.append(np.corrcoef(UA[:, r], UB[rng.permutation(n), r])[0, 1])
hc = held[0]; thr = float(np.quantile(null, 0.95))
print(f"\nheld-out cross-view correlation by component (pooled over 10 folds of word types); null 95th percentile {thr:.3f}")
print("  " + " ".join(f"{i + 1}:{c:.2f}" for i, c in enumerate(hc)))
K = 0
while K < R and hc[K] > thr: K += 1
above = int((hc > thr).sum())
print(f"  leading components above the null: {K}; components above the null anywhere in the first {R}: {above}")
# held-out prediction curve: predict B scores of held-out words from A through rank-r map
cum = []
for r in range(1, R + 1):
    pred_gain = np.sum(hc[:r] ** 2 * (hc[:r] > 0))
    cum.append(pred_gain)
# proper curve: reduced-rank regression error on held-out words
err = np.zeros(R)
for f in range(10):
    tr, te = folds != f, folds == f
    ma, mb = A[tr].mean(0), B[tr].mean(0)
    Atr, Btr = A[tr] - ma, B[tr] - mb
    Bhat_full = Atr @ np.linalg.solve(Atr.T @ Atr + 0.1 * len(Atr) * np.eye(Atr.shape[1]), Atr.T @ Btr)
    U, S, Vt = np.linalg.svd(Bhat_full, full_matrices=False)
    coef = np.linalg.solve(Atr.T @ Atr + 0.1 * len(Atr) * np.eye(Atr.shape[1]), Atr.T @ Btr)
    for r in range(1, R + 1):
        Pr = Vt[:r].T @ Vt[:r]
        err[r - 1] += np.sum(((B[te] - mb) - (A[te] - ma) @ coef @ Pr) ** 2)
base = sum(np.sum((B[folds == f] - B[folds != f].mean(0)) ** 2) for f in range(10))
r2 = 1 - err / base
best = int(r2.argmax()) + 1
print(f"\nheld-out prediction of one view from the other, by rank (share of variance): best rank {best}")
print("  " + " ".join(f"{i + 1}:{v:.3f}" for i, v in enumerate(r2)))
Kuse = max(K, 3)
# final fit on all words
Wa, Wb = cca(A - A.mean(0), B - B.mean(0))
S = ((A - A.mean(0)) @ Wa[:, :Kuse] + (B - B.mean(0)) @ Wb[:, :Kuse]) / 2
def varimax(L, it=200):
    Rm = np.eye(L.shape[1])
    for _ in range(it):
        Lr = L @ Rm
        u, s, vt = np.linalg.svd(L.T @ (Lr ** 3 - Lr @ np.diag((Lr ** 2).sum(0)) / len(L)))
        Rm = u @ vt
    return L @ Rm
V = varimax(S)
# word class decodable?
maj = collections.Counter(pos).most_common(1)[0][1] / n
acc = cross_val_score(LogisticRegression(max_iter=2000), V, pos, cv=5).mean()
accraw = cross_val_score(LogisticRegression(max_iter=2000), A[:, :Kuse], pos, cv=5).mean()
print(f"\nword class from the {Kuse} shared axes: accuracy {acc:.2f} (majority class {maj:.2f}); from the first {Kuse} raw directions of one view: {accraw:.2f}")
print(f"correlation of each axis with log frequency: " + " ".join(f"{np.corrcoef(V[:, k], np.log(freq))[0, 1]:+.2f}" for k in range(Kuse)))
print(f"\nAXES after rotation ({Kuse} axes): words at each end")
for k in np.argsort(-V.var(0)):
    o = np.argsort(V[:, k])
    print(f"  axis {k + 1}:  + " + " ".join(lem[i] for i in o[::-1][:10]))
    print(f"           - " + " ".join(lem[i] for i in o[:10]))
PAIRS = [("happy","sad"),("good","bad"),("love","hate"),("easy","hard"),("safe","dangerous"),("strong","weak"),("beautiful","ugly"),("win","lose"),("right","wrong"),("interesting","boring"),("hope","fear"),("success","failure"),("friend","enemy"),("peace","war"),("life","death"),("rich","poor"),("smart","stupid"),("truth","lie"),("trust","doubt"),("excited","afraid"),("proud","ashamed"),("calm","angry"),("positive","negative"),("best","worst"),("pleasure","pain"),("clean","dirty"),("hungry","full")]
li = {w: i for i, w in enumerate(lem)}
found = [(a, b) for a, b in PAIRS if a in li and b in li]
same = opp = 0; rows = []
Vn = V / V.std(0)
for a, b in found:
    va, vb = Vn[li[a]], Vn[li[b]]
    ka, kb = int(np.abs(va).argmax()), int(np.abs(vb).argmax())
    cos = float(va @ vb / np.linalg.norm(va) / np.linalg.norm(vb))
    s = ka == kb; o = s and va[ka] * vb[kb] < 0
    same += s; opp += o
    rows.append(f"{a}/{b}: axes {ka + 1},{kb + 1} cos {cos:+.2f}{' OPPOSITE ENDS' if o else ''}")
print(f"\nOPPOSITES present among the lemmas: {len(found)}; same main axis {same}; same axis with opposite signs {opp}")
print("  " + " | ".join(rows))
