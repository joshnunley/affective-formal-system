"""One sweep with an autoregressive model: how tight is each word's cloud of in-context vectors?
Usage: python ar_sweep.py PROJECT_DIR [words_per_show]
Text: several podcasts, balanced by show. For each word occurrence the model's hidden vector at the word
(left context only) is taken at a middle layer. Per word: mean pairwise cosine of its centred unit vectors.
"""
import collections, json, os, random, re, sys, time
import numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from wordfreq import zipf_frequency as zf
P = sys.argv[1]; CAP = int(sys.argv[2]) if len(sys.argv) > 2 else 200000
random.seed(0); T0 = time.time()
docs = json.load(open(P + "/out/" + os.environ.get("DOCS", "pods_docs.json"))); TAGOUT = os.environ.get("TAGOUT", "")
lex = json.load(open(P + "/out/turns_lexall.json"))
for e, ts in lex.items():
    docs["lex/" + e.split("/")[1]] = [t for _, t in ts if len(t.split()) >= 8]
by = collections.defaultdict(list)
for k, paras in docs.items(): by[k.split("/")[0]].append((k, paras))
paras, show_of = [], []
for show, ds in by.items():
    random.shuffle(ds); n = 0
    for k, ps in ds:
        for p in ps:
            if n >= CAP: break
            p = " ".join(p.split()[:150]); paras.append(p); show_of.append(show); n += len(p.split())
    print(f"  {show}: {len(ds)} episodes available, {n} words used", flush=True)
STOP = set("the a an and or but if then so of in on at to for from by with about as is are was were be been being am do does did done have has had i you he she it we they me him her us them my your his its our their this that these those there here what which who when where why how not no yes can could would should will may might must just very really also too more most much many some any all each every both one two three other another such than into over under up down out off again only own same because while yeah okay like know think thing things get got go going say said see mean right well kind sort actually people lot way time something".split())
WORD = re.compile(r"[A-Za-z]+")
cnt = collections.Counter(); shows_with = collections.defaultdict(set)
for p, s in zip(paras, show_of):
    for w in WORD.findall(p.lower()):
        cnt[w] += 1; shows_with[w].add(s)
nshow = len(by)
vocab = [w for w, c in cnt.items() if c >= 30 and len(w) > 2 and w not in STOP and len(shows_with[w]) >= min(4, nshow) and zf(w, "en") >= 2.8]
vi = {w: i for i, w in enumerate(vocab)}
print(f"paragraphs {len(paras)}; words tracked (at least 30 uses, in at least {min(4, nshow)} of {nshow} shows): {len(vocab)}", flush=True)

NAME = "Qwen/Qwen2.5-1.5B"
tok = AutoTokenizer.from_pretrained(NAME); tok.padding_side = "right"
model = AutoModelForCausalLM.from_pretrained(NAME, torch_dtype=torch.float16).eval().to("mps")
NL = model.config.num_hidden_layers; LAYERS = [NL // 2, (3 * NL) // 4]
D = model.config.hidden_size
order = np.argsort([len(p) for p in paras])          # similar lengths together
BS = 8


def states(batch):
    x = tok(batch, return_tensors="pt", padding=True, truncation=True, max_length=220, return_offsets_mapping=True)
    off = x.pop("offset_mapping").numpy()
    with torch.no_grad():
        hs = model.model(**{k: v.to("mps") for k, v in x.items()}, output_hidden_states=True).hidden_states
    out = [hs[l].float().cpu().numpy() for l in LAYERS]
    del hs
    return out, off, x["attention_mask"].numpy()


# global mean from a sample, for centring
samp = random.sample(range(len(paras)), min(600, len(paras)))
acc = [np.zeros(D) for _ in LAYERS]; n = 0
for s in range(0, len(samp), BS):
    H, off, am = states([paras[i] for i in samp[s:s + BS]])
    for li in range(len(LAYERS)): acc[li] += (H[li] * am[..., None]).sum((0, 1))
    n += am.sum()
MU = [a / n for a in acc]
print(f"model loaded, mean estimated in {time.time() - T0:.0f}s; layers {LAYERS} of {NL}", flush=True)

S = [np.zeros((len(vocab), D), dtype=np.float32) for _ in LAYERS]; N = np.zeros(len(vocab), dtype=np.int64)
RP = np.random.default_rng(0).standard_normal((D, 128)).astype(np.float32) / np.sqrt(128)     # random projection for a stored sample
KEEP = 64; RES = np.zeros((len(vocab), KEEP, 128), dtype=np.float16); RSHOW = np.zeros((len(vocab), KEEP), dtype=np.int8)
shows = sorted(by); sidx = {s_: i for i, s_ in enumerate(shows)}
t1 = time.time()
for b in range(0, len(order), BS):
    idx = order[b:b + BS]; batch = [paras[i] for i in idx]
    H, off, am = states(batch)
    for r, text in enumerate(batch):
        ends = {int(e): t for t, (s_, e) in enumerate(off[r]) if am[r, t] and e > s_}
        low = text.lower()
        for m in WORD.finditer(low):
            w = m.group(0)
            if w in vi and m.end() in ends:
                t = ends[m.end()]; k = vi[w]
                if li_ok := True:
                    for li in range(len(LAYERS)):
                        v = H[li][r, t] - MU[li]; S[li][k] += v / (np.linalg.norm(v) + 1e-9)
                    N[k] += 1
                    slot = N[k] - 1 if N[k] <= KEEP else (random.randrange(N[k]) if random.random() < KEEP / N[k] else -1)   # reservoir sample
                    if 0 <= slot < KEEP:
                        v0 = H[0][r, t] - MU[0]; RES[k, slot] = (v0 / (np.linalg.norm(v0) + 1e-9)) @ RP; RSHOW[k, slot] = sidx[show_of[idx[r]]]
    if (b // BS) % 50 == 0: torch.mps.empty_cache()
    if b and (b // BS) % 200 == 0:
        el = time.time() - t1; print(f"  {b}/{len(order)} paragraphs in {el:.0f}s, about {el * (len(order) - b) / b:.0f}s left", flush=True)
out = {}
for li, L in enumerate(LAYERS):
    n = np.maximum(N, 2).astype(np.float64)
    out[L] = ((S[li].astype(np.float64) ** 2).sum(1) - n) / (n * (n - 1))
np.savez(P + f"/out/ar_sample{TAGOUT}.npz", RES=RES, RSHOW=RSHOW, shows=np.array(shows, dtype=object))
np.savez(P + f"/out/ar_sweep{TAGOUT}.npz", words=np.array(vocab, dtype=object), N=N, **{f"tight{L}": out[L] for L in LAYERS},
         **{f"cent{L}": (S[li] / np.maximum(N, 1)[:, None]).astype(np.float32) for li, L in enumerate(LAYERS)})
print(f"saved; total {time.time() - T0:.0f}s", flush=True)
L = LAYERS[0]; tight = out[L]; ok = N >= 30
z = (tight - tight[ok].mean()) / tight[ok].std()
o = [i for i in np.argsort(-tight) if ok[i]]
print(f"\nlayer {L}. correlation of tightness with log count: {np.corrcoef(tight[ok], np.log(N[ok]))[0, 1]:+.2f}; between the two layers: {np.corrcoef(out[LAYERS[0]][ok], out[LAYERS[1]][ok])[0, 1]:+.2f}")
print("\nTIGHTEST WORDS:", " ".join(vocab[i] for i in o[:150]))
print("\nLOOSEST WORDS:", " ".join(vocab[i] for i in o[::-1][:80]))
def show(label, ws):
    print(f"\n{label}: " + ", ".join(f"{w} {z[vi[w]]:+.1f}" if w in vi and ok[vi[w]] else f"{w} (rare)" for w in ws))
show("INDIVIDUAL WORDS (z of tightness; 0 = average word)", ["hungry","starving","full","tired","exhausted","awake","asleep","rested","sick","hurt","injured","healthy","dirty","clean","aroused","lonely","abandoned","held","bored","excited","afraid","scared","safe","disgusted","nauseous","dark","bright","loud","quiet","thirsty","cold","warm","pain","pleasure","pee","bathroom"])
show("GENERAL WORDS", ["good","bad","beautiful","great","nice","terrible","love","hate","happy","sad","amazing","funny","interesting","important","true","fine","hard"])
show("COLLECTIVE CANDIDATES", ["war","peace","exile","feast","famine","funeral","wedding","marriage","oath","treason","sacred","holy","taboo","tribe","village","king","election","vote","justice","revenge","punishment","prison","homeland","refugee","citizen","ritual","sacrifice","burial","ceremony","shame","honor","loyal","betrayed","traitor","guilty","innocent","church","army","court","jury"])
