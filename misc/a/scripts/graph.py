"""Directed graph of moves between the nine pairs. Usage: python3 -I graph.py PROJECT_DIR"""
import collections
import itertools
import json
import os
import random
import re
import sys

P = sys.argv[1]
vocab = set(open(os.path.join(P, "wordlist/vocab.txt")).read().split())


def load(f):
    d = {}
    for line in open(os.path.join(P, f), encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if p[0] in vocab and len(p) >= 4 and p[1].isdigit():
            d[p[0]] = (int(p[1]), p[2].strip()[:1])
    return d


A = load("wordlist/sort_A.tsv")
B = load("wordlist/sort_B.tsv")
PAIR = {w: A[w][0] for w in A if w in B and A[w][0] == B[w][0]}
POLE = {w: A[w][1] for w in PAIR if A[w][1] == B[w][1]}
TECH = {"learning", "neural", "network", "networks", "mind"}
HOSTS = {"Lex Fridman", "STROGATZ", "LEVIN", "ANNOUNCER", "QUESTION", "QA"}
W = re.compile(r"[a-z]+(?:'[a-z]+)?")
turns = json.load(open(os.path.join(P, "out/turns.json")))

# answers[(corpus, speaker)] = list of answers; an answer is a list of (pair, pole)
answers = collections.defaultdict(list)
for ep, ts in turns.items():
    corpus = ep.split("/")[0]
    prev = None
    for name, text in ts:
        toks = W.findall(text.lower().replace("’", "'"))
        hits = []
        for j, w in enumerate(toks):
            if w == "deep" and j + 1 < len(toks) and toks[j + 1] in TECH:
                continue
            if w in PAIR:
                hits.append((PAIR[w], POLE.get(w, "")))
        if name in HOSTS:
            prev = name
            continue
        key = (corpus, name)
        if prev == name and answers[key]:
            answers[key][-1].extend(hits)
        else:
            answers[key].append(hits)
        prev = name


def moves_of(ans_list):
    out = []
    for a in ans_list:
        out.extend(zip(a, a[1:]))
    return out


def shuffled(ans_list, rnd):
    flat = [h for a in ans_list for h in a]
    rnd.shuffle(flat)
    out, k = [], 0
    for a in ans_list:
        out.append(flat[k:k + len(a)])
        k += len(a)
    return out


all_moves = [m for k in answers for m in moves_of(answers[k])]
M = collections.Counter((a[0], b[0]) for a, b in all_moves)
n_moves = len(all_moves)
print("guests:", len(answers), " tokens:", sum(len(a) for k in answers for a in answers[k]), " moves:", n_moves)
print("\nmove counts, row = from, column = to")
print("     " + "".join(f"{j:>5}" for j in range(1, 10)))
for i in range(1, 10):
    print(f"{i:>3}  " + "".join(f"{M[(i, j)]:>5}" for j in range(1, 10)))

# null distribution
rnd = random.Random(7)
REPS = 2000
null_stay = []
null_touch = collections.defaultdict(list)
null_dist = []
null_up = []
for _ in range(REPS):
    mv = [m for k in answers for m in moves_of(shuffled(answers[k], rnd))]
    c = collections.Counter((a[0], b[0]) for a, b in mv)
    stay = sum(v for (i, j), v in c.items() if i == j)
    null_stay.append(stay / len(mv))
    sw = [(i, j, v) for (i, j), v in c.items() if i != j]
    tot = sum(v for _, _, v in sw)
    null_dist.append(sum(abs(i - j) * v for i, j, v in sw) / tot)
    null_up.append(sum(v for i, j, v in sw if j > i) / tot)
    for k in range(1, 10):
        null_touch[k].append(sum(v for i, j, v in sw if k in (i, j)) / tot)


def summ(obs, null):
    m = sum(null) / len(null)
    sd = (sum((x - m) ** 2 for x in null) / len(null)) ** 0.5
    p_hi = sum(x >= obs for x in null) / len(null)
    return m, sd, (obs - m) / sd if sd else 0.0, p_hi


stay = sum(v for (i, j), v in M.items() if i == j) / n_moves
m, sd, z, p = summ(stay, null_stay)
print(f"\n1 STICKINESS  stay in same pair: observed {stay:.3f}  null {m:.3f} (sd {sd:.3f})  z {z:+.1f}")

sw = {(i, j): v for (i, j), v in M.items() if i != j}
tot_sw = sum(sw.values())
und = collections.Counter()
for (i, j), v in sw.items():
    und[(min(i, j), max(i, j))] += v
obs_dist = sum(abs(i - j) * v for (i, j), v in sw.items()) / tot_sw
m, sd, z, p = summ(obs_dist, null_dist)
print(f"\n2 ORDER  mean distance of pair-changing moves on the 1-9 order: observed {obs_dist:.3f}  null {m:.3f} (sd {sd:.3f})  z {z:+.1f}")


def rank_orderings(und, labels, given):
    scores = []
    for perm in itertools.permutations(range(len(labels))):
        if perm[0] > perm[-1]:
            continue  # a reversed order is the same order
        pos = {labels[k]: perm[k] for k in range(len(labels))}
        scores.append((sum(abs(pos[i] - pos[j]) * v for (i, j), v in und.items()), tuple(sorted(labels, key=lambda x: pos[x]))))
    scores.sort()
    gpos = {lab: k for k, lab in enumerate(given)}
    gscore = sum(abs(gpos[i] - gpos[j]) * v for (i, j), v in und.items())
    better = sum(s < gscore for s, _ in scores)
    return gscore, better, len(scores), scores


labels = list(range(1, 10))
g, better, n, scores = rank_orderings(und, labels, labels)
print(f"  Josh's order: total distance {g}; {better} of {n} orderings are shorter ({100 * better / n:.1f}%)")
print("  five orderings the data prefer:", [" ".join(map(str, o)) for _, o in scores[:5]])
print(f"  best total {scores[0][0]}, median {scores[len(scores) // 2][0]}, worst {scores[-1][0]}")
# pairs 8 and 9 merged
und8 = collections.Counter()
for (i, j), v in und.items():
    a, b = min(i, 8), min(j, 8)
    if a != b:
        und8[(min(a, b), max(a, b))] += v
lab8 = list(range(1, 9))
g, better, n, sc8 = rank_orderings(und8, lab8, lab8)
print(f"  with 8 and 9 merged: {better} of {n} orderings are shorter ({100 * better / n:.1f}%); preferred:", " ".join(map(str, sc8[0][1])))

print("\n3 HUB  share of pair-changing moves that touch each pair, observed / null")
tok = collections.Counter(h[0] for k in answers for a in answers[k] for h in a)
ntok = sum(tok.values())
for k in range(1, 10):
    obs = sum(v for (i, j), v in sw.items() if k in (i, j)) / tot_sw
    m, sd, z, p = summ(obs, null_touch[k])
    print(f"  pair {k}: tokens {100 * tok[k] / ntok:>4.1f}%  observed {obs:.3f}  null {m:.3f}  ratio {obs / m:.2f}  z {z:+.1f}")

up = sum(v for (i, j), v in sw.items() if j > i) / tot_sw
m, sd, z, p = summ(up, null_up)
print(f"\n4 DIRECTION  moves up the order: observed {up:.3f}  null {m:.3f} (sd {sd:.3f})  z {z:+.1f}")
pm = collections.Counter((a[1], b[1]) for a, b in all_moves if a[1] in "12" and b[1] in "12" and a[1] and b[1])
print("  pole moves (from,to):", dict(pm))
tp = collections.Counter(h[1] for k in answers for a in answers[k] for h in a if h[1] in ("1", "2"))
p2 = tp["2"] / (tp["1"] + tp["2"])
print(f"  second-pole share of tokens {p2:.3f}; after a second-pole token the next is second-pole {pm[('2', '2')] / (pm[('2', '2')] + pm[('2', '1')]):.3f}; after a first-pole token {pm[('1', '2')] / (pm[('1', '2')] + pm[('1', '1')]):.3f}")

print("\n   strongest asymmetries (from -> to, count, reverse count)")
asym = sorted(((abs(sw.get((i, j), 0) - sw.get((j, i), 0)), i, j) for i in range(1, 10) for j in range(i + 1, 10)), reverse=True)[:6]
for d, i, j in asym:
    print(f"   {i}->{j}: {sw.get((i, j), 0)}   {j}->{i}: {sw.get((j, i), 0)}")

print("\n5 PER SPEAKER (at least 100 moves)  share of moves that change pair")
rows = []
for key, al in answers.items():
    mv = moves_of(al)
    if len(mv) < 100:
        continue
    obs = sum(a[0] != b[0] for a, b in mv) / len(mv)
    null = []
    for _ in range(1000):
        s = moves_of(shuffled(al, rnd))
        null.append(sum(a[0] != b[0] for a, b in s) / len(s))
    m, sd, z, p = summ(obs, null)
    rows.append((obs / m, key, len(mv), obs, m, z))
for r, key, n, obs, m, z in sorted(rows, reverse=True):
    print(f"  {key[0]:<4}{key[1]:<20} moves {n:>4}  change {obs:.3f}  null {m:.3f}  ratio {r:.2f}  z {z:+.1f}")
