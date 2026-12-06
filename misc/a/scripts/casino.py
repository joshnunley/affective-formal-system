"""CaSiNo: does asking for the need under a request move the outcome toward the hidden 'should'?
Predictions are in PREDICTIONS.md (written first)."""
import json, os, random, statistics as st
P = os.path.expanduser("~/expert-language-pilot")
D = json.load(open(f"{P}/data/casino/casino.json"))
SAT = {"Extremely dissatisfied": 1, "Slightly dissatisfied": 2, "Undecided": 3, "Slightly satisfied": 4, "Extremely satisfied": 5}
random.seed(0)

rows = []
for d in D:
    a, b = d["participant_info"]["mturk_agent_1"], d["participant_info"]["mturk_agent_2"]
    ha, hb = a["value2issue"]["High"], b["value2issue"]["High"]
    deal = None
    logs = d["chat_logs"]
    for i, t in enumerate(logs):
        if t["text"] == "Submit-Deal" and i + 1 < len(logs) and logs[i + 1]["text"] == "Accept-Deal":
            you, they = t["task_data"]["issue2youget"], t["task_data"]["issue2theyget"]
            deal = {t["id"]: you, ("mturk_agent_2" if t["id"] == "mturk_agent_1" else "mturk_agent_1"): they}
    labels = [l for _, l in d.get("annotations", [])]
    labelled = bool(labels)
    asked = any("elicit-pref" in l for l in labels)
    need = sum(("self-need" in l) or ("other-need" in l) for l in labels)
    sat = [SAT.get(x["outcomes"]["satisfaction"]) for x in (a, b)]
    pts = a["outcomes"]["points_scored"] + b["outcomes"]["points_scored"]
    match = None
    if deal and ha != hb:
        match = (int(deal["mturk_agent_1"][ha]) + int(deal["mturk_agent_2"][hb])) / 6
    rows.append(dict(conflict=ha == hb, deal=deal is not None, labelled=labelled, asked=asked, need=need,
                     sat=st.mean(sat) if None not in sat else None, pts=pts, match=match))

def mean(xs):
    xs = [x for x in xs if x is not None]
    return (st.mean(xs), len(xs)) if xs else (float("nan"), 0)

def perm(x, y, n=10000):
    """Two-sided permutation p for a difference in means."""
    x = [v for v in x if v is not None]; y = [v for v in y if v is not None]
    obs = st.mean(x) - st.mean(y); z = x + y; k = len(x); c = 0
    for _ in range(n):
        random.shuffle(z)
        if abs(st.mean(z[:k]) - st.mean(z[k:])) >= abs(obs) - 1e-12: c += 1
    return obs, (c + 1) / (n + 1)

def corr(x, y):
    p = [(u, v) for u, v in zip(x, y) if u is not None and v is not None]
    mx, my = st.mean(u for u, _ in p), st.mean(v for _, v in p)
    num = sum((u - mx) * (v - my) for u, v in p)
    den = (sum((u - mx) ** 2 for u, _ in p) * sum((v - my) ** 2 for _, v in p)) ** .5
    return num / den, len(p)

n = len(rows)
print(f"dialogues {n}; with a deal {sum(r['deal'] for r in rows)}; labelled {sum(r['labelled'] for r in rows)}")
print(f"real conflict (same High item) {sum(r['conflict'] for r in rows)}; no conflict {sum(not r['conflict'] for r in rows)}")
nc = [r for r in rows if not r["conflict"] and r["deal"]]
rc = [r for r in rows if r["conflict"] and r["deal"]]
print(f"\nmatch score in no-conflict deals: mean {mean([r['match'] for r in nc])[0]:.3f} (n {len(nc)}); "
      f"at 6/6: {sum(r['match'] == 1 for r in nc)}; false agreement (<= 4/6): {sum(r['match'] <= 4/6 + 1e-9 for r in nc)}")

print("\nP5. satisfaction, real conflict vs none (deals):")
print("   no conflict %.3f (n %d)   real conflict %.3f (n %d)" % (*mean([r['sat'] for r in nc]), *mean([r['sat'] for r in rc])))
print("   difference %.3f, p %.4f" % perm([r['sat'] for r in nc], [r['sat'] for r in rc]))

print("\nP2. no-conflict deals: correlation of match score with satisfaction: r %.3f (n %d)" % corr([r['match'] for r in nc], [r['sat'] for r in nc]))
fa = [r for r in nc if r['match'] <= 4/6 + 1e-9]; ok = [r for r in nc if r['match'] > 4/6 + 1e-9]
print("   satisfaction: false agreement %.3f (n %d)   otherwise %.3f (n %d)" % (*mean([r['sat'] for r in fa]), *mean([r['sat'] for r in ok])))
print("   difference %.3f, p %.4f" % perm([r['sat'] for r in fa], [r['sat'] for r in ok]))

L = [r for r in rows if r["labelled"] and r["deal"]]
ncl = [r for r in L if not r["conflict"]]; rcl = [r for r in L if r["conflict"]]
print(f"\nlabelled deals {len(L)}: no conflict {len(ncl)} (asked {sum(r['asked'] for r in ncl)}), real conflict {len(rcl)} (asked {sum(r['asked'] for r in rcl)})")
A, N = [r for r in ncl if r["asked"]], [r for r in ncl if not r["asked"]]
print("\nP1. no-conflict: match score, asked %.3f (n %d) vs not %.3f (n %d)" % (*mean([r['match'] for r in A]), *mean([r['match'] for r in N])))
print("   difference %.3f, p %.4f" % perm([r['match'] for r in A], [r['match'] for r in N]))
print("P4. false agreement rate: asked %.3f, not asked %.3f" % (st.mean(r['match'] <= 4/6 + 1e-9 for r in A), st.mean(r['match'] <= 4/6 + 1e-9 for r in N)))
print("   difference %.3f, p %.4f" % perm([float(r['match'] <= 4/6 + 1e-9) for r in A], [float(r['match'] <= 4/6 + 1e-9) for r in N]))

print("\nP3. effect of asking, by conflict:")
for key in ("sat", "pts"):
    e = {}
    for name, grp in (("no conflict", ncl), ("real conflict", rcl)):
        a_, n_ = [r[key] for r in grp if r["asked"]], [r[key] for r in grp if not r["asked"]]
        d_, p_ = perm(a_, n_)
        e[name] = d_
        print(f"   {key:3s} {name:13s}: asked {mean(a_)[0]:.3f} (n {mean(a_)[1]}), not {mean(n_)[0]:.3f} (n {mean(n_)[1]}); difference {d_:+.3f}, p {p_:.4f}")
    # permutation test of the interaction: shuffle 'asked' within each conflict group
    obs = e["no conflict"] - e["real conflict"]; c = 0; R = 5000
    for _ in range(R):
        ds = []
        for grp in (ncl, rcl):
            g = [r for r in grp if r[key] is not None]; fl = [r["asked"] for r in g]; random.shuffle(fl)
            x = [r[key] for r, f in zip(g, fl) if f]; y = [r[key] for r, f in zip(g, fl) if not f]
            ds.append(st.mean(x) - st.mean(y))
        if abs(ds[0] - ds[1]) >= abs(obs) - 1e-12: c += 1
    print(f"   {key:3s} interaction (no conflict minus real conflict): {obs:+.3f}, p {(c + 1) / (R + 1):.4f}")

print("\nSecondary: need statements per dialogue vs match (no-conflict, labelled): r %.3f (n %d)" % corr([r['need'] for r in ncl], [r['match'] for r in ncl]))
