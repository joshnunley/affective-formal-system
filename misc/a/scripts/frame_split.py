"""Sort ordinary words by which sentence frame the model expects them in. No word list supplied."""
import numpy as np, torch
from transformers import AutoModelForMaskedLM, AutoTokenizer
from wordfreq import zipf_frequency as zf
tok = AutoTokenizer.from_pretrained("answerdotai/ModernBERT-base"); model = AutoModelForMaskedLM.from_pretrained("answerdotai/ModernBERT-base").eval()
M = tok.mask_token
FR = {"state of a person": ["I feel " + M + ".", "She felt " + M + ".", "We were all feeling " + M + ".", "He is feeling very " + M + " today."],
      "quality of a thing": ["That is so " + M + ".", "What a " + M + " thing.", "The whole thing was very " + M + ".", "It looked " + M + " to me."],
      "thing in the world": ["It is a " + M + ".", "I saw the " + M + ".", "There was a " + M + " on the table.", "They bought a new " + M + "."]}
def lp(frames):
    out = []
    for f in frames:
        x = tok(f, return_tensors="pt")
        with torch.no_grad(): lg = model(**x).logits[0]
        out.append(torch.log_softmax(lg[(x["input_ids"][0] == tok.mask_token_id).nonzero()[0, 0]], -1).numpy())
    return np.mean(out, 0)
L = {k: lp(v) for k, v in FR.items()}
ids, words = [], []
for t in range(len(tok)):
    w = tok.decode(t)
    if w.startswith(" ") and w[1:].isalpha() and w[1:].islower() and len(w) > 3 and zf(w[1:], "en") >= 3.3: ids.append(t); words.append(w[1:])
ids = np.array(ids); A = np.vstack([L[k][ids] for k in FR]); A = A - A.mean(1, keepdims=True)
names = list(FR)
cls = A.argmax(0); margin = np.sort(A, 0)[-1] - np.sort(A, 0)[-2]
print(f"{len(words)} ordinary single-token words; assigned to the frame the model most expects them in")
for k, n in enumerate(names):
    m = np.where(cls == k)[0]; o = m[np.argsort(-margin[m])]
    print(f"\n{n}: {len(m)} words\n   clearest: " + " ".join(words[i] for i in o[:45]))
print("\nclosest to the boundary between a state and a thing:", " ".join(words[i] for i in np.argsort(np.abs(A[0] - A[2]))[:40]))
chk = ["hungry","tired","afraid","lonely","dirty","clean","full","sick","hurt","bored","beautiful","good","bad","food","bed","toilet","home","friend","enemy","war","money","love","pain","true","hard","important","table","dog","blue","seven","run","because"]
print("\nselected words (state / quality / thing scores):")
wi = {w: i for i, w in enumerate(words)}
for w in chk:
    if w in wi: print(f"   {w:<10} {A[0, wi[w]]:+.1f} {A[1, wi[w]]:+.1f} {A[2, wi[w]]:+.1f}  -> {names[cls[wi[w]]]}")
