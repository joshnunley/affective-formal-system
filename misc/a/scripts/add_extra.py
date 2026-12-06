"""Add the named pole words to a model's vocabulary embeddings. Usage: python add_extra.py PROJECT_DIR KEY"""
import glob, os, sys
import numpy as np, torch
from transformers import AutoModel, AutoTokenizer
P, key = sys.argv[1], sys.argv[2]
HUB = os.path.expanduser("~/.cache/huggingface/hub/")
PATHS = {"mpnet": "models--sentence-transformers--all-mpnet-base-v2", "bge": "models--BAAI--bge-large-en-v1.5"}
words = open(os.path.join(P, "wordlist/vocab.txt")).read().split()
E = np.load(os.path.join(P, f"out/emb/words_{key}.npy"))
EXTRA = ["pleasure","pain","cleanliness","dirtiness","satiety","hunger","excitement","boredom","love","abandonment","safety","fear","humor","anger","beauty","disgust","amazement","horror","good","bad","strong","weak","active","passive","joy","sadness","trust","anticipation","surprise","skepticism","humour"]
new = [w for w in EXTRA if w not in set(words)]
path = glob.glob(HUB + PATHS[key] + "/snapshots/*/")[0]
tok = AutoTokenizer.from_pretrained(path); model = AutoModel.from_pretrained(path).eval()
acc = 0
for f in ["{}", "That is {}.", "I feel {}."]:
    x = tok([f.format(w) for w in new], return_tensors="pt", padding=True)
    with torch.no_grad(): h = model(**x).last_hidden_state
    e = h[:, 0] if key == "bge" else (h * x["attention_mask"].unsqueeze(-1)).sum(1) / x["attention_mask"].sum(1, keepdim=True)
    acc = acc + torch.nn.functional.normalize(e, dim=1).numpy()
np.savez(os.path.join(P, f"out/emb/{key}_vocab.npz"), words=np.array(words + new, dtype=object), vecs=np.vstack([E, acc / 3]).astype(np.float32))
print(key, "added", new)
