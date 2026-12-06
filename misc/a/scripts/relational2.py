"""Same relational test with stronger embedding models. Usage: python relational2.py MODEL"""
import sys, itertools, numpy as np, torch
from transformers import AutoModel, AutoTokenizer
NAME = sys.argv[1]
tok = AutoTokenizer.from_pretrained(NAME, padding_side="left" if "Qwen" in NAME else "right"); model = AutoModel.from_pretrained(NAME).eval()
INS = "Instruct: Identify how the speaker feels and how the other person feels\nQuery: " if "Qwen" in NAME else ""
def emb(texts):
    out = []
    for s in range(0, len(texts), 16):
        x = tok([INS + t for t in texts[s:s + 16]], return_tensors="pt", padding=True, truncation=True, max_length=96)
        with torch.no_grad(): h = model(**x).last_hidden_state
        if "Qwen" in NAME: e = h[:, -1]
        elif "bge" in NAME or "gte" in NAME: e = h[:, 0]
        else:
            m = x["attention_mask"].unsqueeze(-1); e = (h * m).sum(1) / m.sum(1)
        out.append(torch.nn.functional.normalize(e.float(), dim=1).numpy())
    return np.vstack(out)
src = open("scripts/relational.py").read()
exec(src[src.index("NEED = {"):src.index("cells = {}")]); exec(src[src.index("TEST = ["):src.index("T = emb(")])
cells = {}
for a, b in itertools.product("+-", "+-"):
    cells[(a, b)] = emb([f"{m} when others are {NEED[n][0 if b == '+' else 1]}." for m in ME[a] for n in NEED]).mean(0)
names = {("+", "+"): "shared joy", ("-", "-"): "compassion", ("+", "-"): "gloating", ("-", "+"): "envy"}
keys = list(cells); C = np.array([cells[k] for k in keys]); mu = C.mean(0); Cc = C - mu; Cc /= np.linalg.norm(Cc, axis=1, keepdims=True)
S = (emb([t for t, _ in TEST]) - mu) @ Cc.T
res = collections = {}
for (t, want), s in zip(TEST, S):
    if want: res.setdefault(names[want], []).append(keys[int(s.argmax())] == want)
print(NAME, "|", ", ".join(f"{k} {sum(v)}/{len(v)}" for k, v in res.items()), "| total", sum(sum(v) for v in res.values()), "of 16")
