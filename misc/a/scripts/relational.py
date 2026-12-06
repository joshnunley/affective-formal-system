"""Anchors built from a template: my state x the other's state. Do known social-emotion sentences land in the predicted cell?"""
import glob, os, itertools
import numpy as np, torch
from transformers import AutoModel, AutoTokenizer
path = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--sentence-transformers--all-mpnet-base-v2/snapshots/*/"))[0]
tok = AutoTokenizer.from_pretrained(path); model = AutoModel.from_pretrained(path).eval()
def emb(texts):
    out = []
    for s in range(0, len(texts), 64):
        x = tok(texts[s:s + 64], return_tensors="pt", padding=True, truncation=True, max_length=64)
        with torch.no_grad(): h = model(**x).last_hidden_state
        m = x["attention_mask"].unsqueeze(-1); out.append(torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=1).numpy())
    return np.vstack(out)
NEED = {"food": ("fed", "hungry"), "sleep": ("rested", "tired"), "health": ("well", "sick"), "touch": ("held", "abandoned"), "safety": ("safe", "hurt"), "smell": ("given good food", "given rotten food"), "sex": ("sexually satisfied", "sexually frustrated"), "sound": ("soothed by sweet sounds", "tormented by harsh noise"), "sight": ("in the light", "left in the dark"), "relief": ("relieved", "desperate for a toilet")}
ME = {"+": ["I feel good", "It pleases me", "I am glad"], "-": ["I feel bad", "It pains me", "I suffer"]}
cells = {}
for a, b in itertools.product("+-", "+-"):
    sents = [f"{m} when others are {NEED[n][0 if b == '+' else 1]}." for m in ME[a] for n in NEED]
    cells[(a, b)] = emb(sents).mean(0)
names = {("+", "+"): "pleasure at others' pleasure", ("-", "-"): "pain at others' pain", ("+", "-"): "pleasure at others' pain", ("-", "+"): "pain at others' pleasure"}
keys = list(cells); C = np.array([cells[k] for k in keys]); mu = C.mean(0); Cc = C - mu; Cc /= np.linalg.norm(Cc, axis=1, keepdims=True)
print("likeness between the four anchors after removing what they share:")
for i, k in enumerate(keys): print(f"   {names[k]:<30}" + " ".join(f"{Cc[i] @ Cc[j]:+.2f}" for j in range(4)))
TEST = [("I pitied him.", ("-", "-")), ("I felt such compassion for the refugees.", ("-", "-")), ("My heart broke for her.", ("-", "-")), ("I grieved with the family.", ("-", "-")),
        ("I envied her success.", ("-", "+")), ("I was jealous of his new house.", ("-", "+")), ("I resented their good fortune.", ("-", "+")), ("It galled me to see him win.", ("-", "+")),
        ("I gloated over his failure.", ("+", "-")), ("I was secretly delighted when she lost.", ("+", "-")), ("He enjoyed watching them suffer.", ("+", "-")), ("Serves them right, I thought happily.", ("+", "-")),
        ("I was so happy for her.", ("+", "+")), ("I rejoiced at their good news.", ("+", "+")), ("I was proud of my son.", ("+", "+")), ("We celebrated his recovery together.", ("+", "+")),
        ("The meeting is on Tuesday.", None), ("I was hungry.", None)]
T = emb([t for t, _ in TEST]) - mu; S = T @ Cc.T; right = n = 0
for (t, want), s in zip(TEST, S):
    got = keys[int(s.argmax())]; margin = np.sort(s)[-1] - np.sort(s)[-2]
    if want: n += 1; right += got == want
    print(f"   {t:<44} -> {names[got]:<30} margin {margin:.2f}" + ("" if want is None else ("  ok" if got == want else f"  (expected {names[want]})")))
print(f"correct cell for {right} of {n} social-emotion sentences; chance would be {n / 4:.0f}")
