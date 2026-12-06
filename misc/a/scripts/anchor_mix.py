import glob, os, re, sys
import numpy as np, torch
from scipy.optimize import nnls
from transformers import AutoModel, AutoTokenizer
src = open("scripts/anchors.py").read()
exec(src[src.index("ANCH = {"):src.index("names = list(ANCH)")])
path = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--sentence-transformers--all-mpnet-base-v2/snapshots/*/"))[0]
tok = AutoTokenizer.from_pretrained(path); model = AutoModel.from_pretrained(path).eval()
def emb(texts):
    x = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=96)
    with torch.no_grad(): h = model(**x).last_hidden_state
    m = x["attention_mask"].unsqueeze(-1); return torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=1).numpy()
names = list(ANCH); N = emb(NEUTRAL).mean(0)
A = np.array([emb(v).mean(0) - N for v in ANCH.values()])          # each anchor as a direction away from neutral talk
C = (A / np.linalg.norm(A, axis=1, keepdims=True)); C = C @ C.T
print("how alike the anchor directions are (1 = identical):")
print("              " + " ".join(f"{n[:6]:>7}" for n in names))
for i, n in enumerate(names): print(f"{n[:13]:<14}" + " ".join(f"{C[i, j]:>7.2f}" for j in range(len(names))))
S = ["I was hungry and tired and just wanted to go home.", "I wanted faster, I wanted more.", "I had no will to live.", "When I first woke up after surgery, I was super drugged up.",
     "She held me while I cried and I finally fell asleep.", "The smell of the kitchen made my mouth water.", "The theorem is true for all prime numbers.", "It was a beautiful evening and we laughed all night."]
for s in S:
    y = emb([s])[0] - N; w, r = nnls(A.T, y)
    expl = 1 - r ** 2 / (y @ y)
    top = [(w[i], names[i]) for i in np.argsort(-w) if w[i] > 0.05][:4]
    print(f"\n{s}\n   " + ", ".join(f"{n} {v:.2f}" for v, n in top) + f"   | share of the sentence explained by the ten anchors: {expl:.2f}")
