"""Embed every vocabulary word with a cached sentence-embedding model (offline).
Usage: python embed_words.py PROJECT_DIR MODEL_KEY   (MODEL_KEY: mpnet | bge | minilm)
Each word is embedded bare and in two frames; the three vectors are averaged.
"""
import glob
import os
import sys

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

P, key = sys.argv[1], sys.argv[2]
HUB = os.path.expanduser("~/.cache/huggingface/hub/")
PATHS = {
    "mpnet": "models--sentence-transformers--all-mpnet-base-v2",
    "bge": "models--BAAI--bge-large-en-v1.5",
    "minilm": "models--sentence-transformers--all-MiniLM-L6-v2",
}
path = glob.glob(HUB + PATHS[key] + "/snapshots/*/")[0]
tok = AutoTokenizer.from_pretrained(path)
model = AutoModel.from_pretrained(path).eval()
torch.set_num_threads(6)

words = open(os.path.join(P, "wordlist/vocab.txt")).read().split()
FRAMES = ["{}", "That is {}.", "I feel {}."]


def embed(texts, bs=128):
    out = []
    for i in range(0, len(texts), bs):
        x = tok(texts[i:i + bs], return_tensors="pt", padding=True, truncation=True, max_length=32)
        with torch.no_grad():
            h = model(**x).last_hidden_state
        if key == "bge":
            e = h[:, 0]
        else:
            m = x["attention_mask"].unsqueeze(-1)
            e = (h * m).sum(1) / m.sum(1)
        out.append(torch.nn.functional.normalize(e, dim=1).numpy())
    return np.vstack(out)


acc = np.zeros((len(words), model.config.hidden_size), dtype=np.float32)
for f in FRAMES:
    acc += embed([f.format(w) for w in words])
acc /= len(FRAMES)
os.makedirs(os.path.join(P, "out/emb"), exist_ok=True)
np.save(os.path.join(P, f"out/emb/words_{key}.npy"), acc)
print(key, acc.shape)
