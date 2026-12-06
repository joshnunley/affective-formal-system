"""Count nine-pair words per guest. Usage: python3 -I count.py TURNS_JSON OUT_DIR"""
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lexicon import PAIRS, PAIR9_WIDE_POS, INTEREST  # noqa: E402

HOSTS = {"Lex Fridman", "STROGATZ", "LEVIN", "ANNOUNCER", "QUESTION", "QA"}
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")


def compile_list(pats):
    return re.compile(r"^(?:" + "|".join(pats) + r")$")


RULES = []  # (pair_index 1..9, pole, regex)
for i, (name, poles) in enumerate(PAIRS, start=1):
    for pole, pats in poles.items():
        RULES.append((i, pole, compile_list(pats)))
WIDE = compile_list(PAIR9_WIDE_POS)
INT = compile_list(INTEREST)


def classify(w):
    for i, pole, rx in RULES:
        if rx.match(w):
            return i, pole
    return None


def com(counts):
    n = sum(counts)
    return sum((i + 1) * c for i, c in enumerate(counts)) / n if n else float("nan")


def boot(hits, reps=2000, seed=0):
    if len(hits) < 5:
        return (float("nan"), float("nan"))
    rnd = random.Random(seed)
    vals = []
    for _ in range(reps):
        s = [rnd.choice(hits) for _ in hits]
        vals.append(sum(s) / len(s))
    vals.sort()
    return vals[int(0.025 * reps)], vals[int(0.975 * reps)]


def main(turns_json, out_dir):
    data = json.load(open(turns_json, encoding="utf-8"))
    rows = []
    kwic = []
    for ep, turns in data.items():
        corpus = ep.split("/")[0]
        speakers = {}
        for name, text in turns:
            if name in HOSTS:
                continue
            speakers.setdefault(name, []).append(text)
        for name, texts in speakers.items():
            total = 0
            pos = [0] * 9
            neg = [0] * 9
            sk = an = wide = interest = 0
            hit_pairs = []
            for text in texts:
                toks = WORD.findall(text.lower().replace("’", "'"))
                total += len(toks)
                for j, w in enumerate(toks):
                    if WIDE.match(w):
                        wide += 1
                    if INT.match(w):
                        interest += 1
                    c = classify(w)
                    if not c:
                        continue
                    i, pole = c
                    if pole == "pos":
                        pos[i - 1] += 1
                    else:
                        neg[i - 1] += 1
                        if pole == "neg_skeptic":
                            sk += 1
                        if pole == "neg_anger":
                            an += 1
                    hit_pairs.append(i)
                    ctx = " ".join(toks[max(0, j - 8):j]) + " [" + w + "] " + " ".join(toks[j + 1:j + 9])
                    kwic.append((corpus, name, i, pole, w, ctx))
            both = [p + n for p, n in zip(pos, neg)]
            lo, hi = boot(hit_pairs)
            rows.append(dict(corpus=corpus, episode=ep, speaker=name, words=total, pos=pos, neg=neg,
                             both=both, hits=sum(both), com=com(both), com_lo=lo, com_hi=hi,
                             com_pos=com(pos), com_neg=com(neg), skeptic=sk, anger=an,
                             wide9=wide, interest=interest))
    json.dump(rows, open(os.path.join(out_dir, "counts.json"), "w"), indent=1)
    with open(os.path.join(out_dir, "hits_in_context.tsv"), "w", encoding="utf-8") as fh:
        for r in kwic:
            fh.write("\t".join(str(x) for x in r) + "\n")

    for corpus in ("lex", "joy"):
        sel = sorted([r for r in rows if r["corpus"] == corpus], key=lambda r: -r["com"])
        print("\n==", corpus, "== sorted by centre of mass (1-9)")
        print(f"{'speaker':<20}{'words':>7}{'hits':>6}{'/10k':>7}  {'CoM':>5} {'95% boot':>13} {'CoM+':>5} {'CoM-':>5}  "
              + " ".join(f"p{i}" .rjust(4) for i in range(1, 10)) + "   p9+/10k  p9wide/10k")
        for r in sel:
            sh = [100 * b / r["hits"] if r["hits"] else 0 for b in r["both"]]
            print(f"{r['speaker']:<20}{r['words']:>7}{r['hits']:>6}{1e4 * r['hits'] / r['words']:>7.1f}  "
                  f"{r['com']:>5.2f} [{r['com_lo']:>4.2f},{r['com_hi']:>4.2f}] {r['com_pos']:>5.2f} {r['com_neg']:>5.2f}  "
                  + " ".join(f"{s:>4.0f}" for s in sh)
                  + f"   {1e4 * r['pos'][8] / r['words']:>6.1f}  {1e4 * (r['pos'][8] + r['wide9']) / r['words']:>8.1f}")
        # pooled others vs Tao
        tao = [r for r in sel if "tao" in r["speaker"].lower()]
        oth = [r for r in sel if "tao" not in r["speaker"].lower()]
        if tao and oth:
            pooled = [sum(r["both"][i] for r in oth) for i in range(9)]
            n = sum(pooled)
            w = sum(r["words"] for r in oth)
            print(f"{'ALL OTHERS POOLED':<20}{w:>7}{n:>6}{1e4 * n / w:>7.1f}  {com(pooled):>5.2f}"
                  + " " * 28 + " ".join(f"{100 * p / n:>4.0f}" for p in pooled))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
