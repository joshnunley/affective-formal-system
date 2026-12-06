import os, sys, random, statistics as st, torch, glob
sys.argv = [""]
src = open(os.path.expanduser("~/expert-language-pilot/scripts/content_logic.py")).read()
exec(src.split("rows = []")[0])          # items, model, score()
W = ["Question: Can it be true at the same time that {a} and that {na}? Answer Yes or No.\nAnswer:",
     "Statement: {A}, and yet {na}.\nQuestion: Can this statement be true? Answer Yes or No.\nAnswer:"]
res = {}
for need, fams in ITEMS.items():
    vals = []
    for it in fams[1]:
        v = []
        for n in NAMES[:3]:
            a, na = it[0].format(n=n), it[1].format(n=n)
            for w in W: v.append(score(w.format(a=a, na=na, A=cap(a))))
        vals.append(st.mean(v))
    res[need] = vals
    print(f"{need:10s} mean {st.mean(vals):6.2f}   items " + " ".join(f"{x:5.2f}" for x in vals), flush=True)
random.seed(0)
t = res["thirst"]; o = res["nutrition"] + res["grooming"] + res["sexual"]; obs = st.mean(o) - st.mean(t); z = t + o; c = 0
for _ in range(5000):
    random.shuffle(z)
    if st.mean(z[6:]) - st.mean(z[:6]) >= obs: c += 1
print("other three minus thirst: %.2f, one-sided p %.4f" % (obs, (c + 1) / 5001))
