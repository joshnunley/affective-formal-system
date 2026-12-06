"""Each need as a hidden level that persists from sentence to sentence, observed with noise.
Per need: z_t = phi * z_{t-1} + process noise;  observed weight w_t = z_t + observation noise.
phi and the two noise sizes are estimated from the autocovariances of the observed weights (lags 0, 1, 2)."""
import glob, json, os, re
import numpy as np, torch
from transformers import AutoModel, AutoTokenizer
P = os.path.expanduser("~/expert-language-pilot")
src = open(P + "/scripts/anchors.py").read(); exec(src[src.index("ANCH = {"):src.index("names = list(ANCH)")])
path = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--sentence-transformers--all-mpnet-base-v2/snapshots/*/"))[0]
tok = AutoTokenizer.from_pretrained(path); model = AutoModel.from_pretrained(path).eval().to("mps")
def emb(texts, bs=64):
    out = []
    for s in range(0, len(texts), bs):
        x = tok(texts[s:s + bs], return_tensors="pt", padding=True, truncation=True, max_length=96).to("mps")
        with torch.no_grad(): h = model(**x).last_hidden_state
        m = x["attention_mask"].unsqueeze(-1); out.append(torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=1).cpu().numpy())
    return np.vstack(out)
names = list(ANCH); N = emb(NEUTRAL).mean(0); A = np.array([emb(v).mean(0) - N for v in ANCH.values()])
pinv = np.linalg.pinv(A.T)
turns = json.load(open(P + "/out/turns_lexall.json")); math = json.load(open(P + "/out/turns.json"))
def series(ts, host="Lex Fridman"):
    s = [x for n, t in ts if n != host for x in re.split(r"(?<=[.!?])\s+", t) if len(x.split()) >= 5]
    return (emb(s) - N) @ pinv.T, s
def fit(W):
    out = []
    for k in range(W.shape[1]):
        x = W[:, k] - W[:, k].mean(); g = [float(np.mean(x[l:] * x[:len(x) - l])) for l in range(4)]
        phi = g[2] / g[1] if g[1] > 0 and 0 < g[2] / g[1] < 1 else float("nan")
        sig = g[1] / phi if phi == phi else float("nan")
        out.append((phi, sig / g[0] if sig == sig else float("nan"), g[1] / g[0]))
    return out
runs = {"Terence Tao": math["lex/terence-tao"], "Joel David Hamkins": math["lex/joel-david-hamkins"]}
for e in sorted(turns)[:6]: runs[e.split("/")[1]] = turns[e]
pool = []
print(f"{'interview':<26}{'sentences':>10}   persistence phi per need (how much of a need's level carries to the next sentence)")
print(" " * 39 + " ".join(f"{n[:6]:>7}" for n in names))
for name, ts in runs.items():
    W, s = series(ts); f = fit(W); pool.append([x[0] for x in f])
    print(f"{name[:25]:<26}{len(s):>10}   " + " ".join(f"{x[0]:>7.2f}" for x in f))
pool = np.array(pool); med = np.nanmedian(pool, 0)
print("\nmedian over the interviews, per need:")
for n, p in sorted(zip(names, med), key=lambda t: -t[1]):
    print(f"   {n:<16} phi {p:.2f}   half-life about {np.log(0.5) / np.log(p):.0f} sentences" if p == p and 0 < p < 1 else f"   {n:<16} not estimable")
W, s = series(runs["Terence Tao"]); f = fit(W)
print("\nTao: share of each observed weight that is the persistent level rather than sentence-to-sentence noise: " + ", ".join(f"{n[:6]} {x[1]:.2f}" for n, x in zip(names, f)))
