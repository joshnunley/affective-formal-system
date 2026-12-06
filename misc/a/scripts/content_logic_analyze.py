import json, os, random, statistics as st
random.seed(0)
R = json.load(open(os.path.expanduser("~/expert-language-pilot/out/content_logic.json")))
F = ["MP", "MT", "AC", "DA"]; NEEDS = ["thirst", "nutrition", "grooming", "sexual"]
print("mean preference for Yes over No (log odds), by need and family")
for fam in (1, 2):
    print(f" family {fam}:  " + "  ".join(f"{f:>6s}" for f in F))
    for nd in NEEDS + ["abstract"]:
        g = [r for r in R if r["need"] == nd and r["fam"] == fam]
        print(f"   {nd:10s} " + "  ".join(f"{st.mean(r[f] for r in g):6.2f}" for f in F) + "   sd of MP %.2f" % st.pstdev(r["MP"] for r in g))

def loo(rows, labels):
    ok = 0
    for i, r in enumerate(rows):
        best, bd = None, 1e9
        for nd in set(labels):
            g = [x for j, x in enumerate(rows) if j != i and labels[j] == nd]
            c = [st.mean(x[f] for x in g) for f in F]
            d = sum((r[f] - c[k]) ** 2 for k, f in enumerate(F))
            if d < bd: best, bd = nd, d
        ok += best == labels[i]
    return ok / len(rows)

for fam in (1, 2, None):
    rows = [r for r in R if r["need"] in NEEDS and (fam is None or r["fam"] == fam)]
    if fam is None:   # remove family means so family does not carry it
        for f in F:
            for fm in (1, 2):
                m = st.mean(r[f] for r in rows if r["fam"] == fm)
                for r in rows:
                    if r["fam"] == fm: r[f] = r[f] - m
    lab = [r["need"] for r in rows]; obs = loo(rows, lab); null = []
    for _ in range(2000):
        l2 = lab[:]; random.shuffle(l2); null.append(loo(rows, l2))
    p = (sum(x >= obs for x in null) + 1) / 2001
    print(f"H1 family {fam or 'both'}: left-out rule assigned to its own need {obs:.2f} (chance about {st.mean(null):.2f}), p {p:.4f}")

R = json.load(open(os.path.expanduser("~/expert-language-pilot/out/content_logic.json")))
def perm_order(vals_by_need, order):
    """Spearman-like: correlation of rank position with value, permuting need labels over items."""
    xs = [(order.index(n), v) for n in order for v in vals_by_need[n]]
    def r(p):
        mx, my = st.mean(a for a, _ in p), st.mean(b for _, b in p)
        return sum((a - mx) * (b - my) for a, b in p) / (sum((a - mx) ** 2 for a, _ in p) * sum((b - my) ** 2 for _, b in p)) ** .5
    obs = r(xs); pos = [a for a, _ in xs]; c = 0
    for _ in range(5000):
        random.shuffle(pos)
        if r(list(zip(pos, [b for _, b in xs]))) <= obs: c += 1
    return obs, (c + 1) / 5001
v = {n: [r["MP"] for r in R if r["need"] == n and r["fam"] == 1] for n in NEEDS}
print("\nH2 family 1 modus ponens, means:", {n: round(st.mean(v[n]), 2) for n in NEEDS})
print("   trend with position thirst>nutrition>grooming>sexual: r %.2f, one-sided p %.4f" % perm_order(v, NEEDS))
v = {n: [r["AC"] for r in R if r["need"] == n and r["fam"] == 2] for n in NEEDS}
print("H3 family 2 affirming the consequent, means:", {n: round(st.mean(v[n]), 2) for n in NEEDS})
t = v["thirst"]; o = v["nutrition"] + v["grooming"] + v["sexual"]; obs = st.mean(t) - st.mean(o); z = t + o; c = 0
for _ in range(5000):
    random.shuffle(z)
    if st.mean(z[:6]) - st.mean(z[6:]) >= obs: c += 1
print("   thirst minus the other three: %.2f, one-sided p %.4f" % (obs, (c + 1) / 5001))
