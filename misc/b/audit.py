"""Audit of what the grammar generates: which statements are unreasonable, and why.
Each rule below is a PROPOSAL for discussion. Run: python3 audit.py"""
import collections, random
from needgrammar import Body, Need, Ref, Side, Statement, render_do, render_show, statements

RULES = {
    "A": "If I am the one who desires the act, the reason is my body directly. A sanction from someone else means they are the one who desires it.",
    "B": "Showing is done to someone else. Showing to myself is not a showing.",
    "C": "The reason for showing begins with the one it is shown to, since they are the one who would react.",
    "D": "Whoever desires me to show something is not me unless the reason runs through the audience (showing is never for its own sake).",
}

def broken(s: Statement):
    out = []
    if s.do.wisher is Ref.MYSELF and any(isinstance(x, Ref) for x in s.do.reason.chain): out.append("A")
    if s.show.audience is Ref.MYSELF: out.append("B")
    first = s.show.reason.chain[0]
    if s.show.audience is not Ref.MYSELF and first is not s.show.audience: out.append("C")
    if s.show.wisher is Ref.MYSELF and s.show.audience is not Ref.MYSELF and isinstance(first, Body): out.append("D")
    return out

random.seed(4)
for need in (Need.THIRST, Need.GROOMING):
    allst = list(statements(need)); c = collections.Counter(); ok = []; ex = {}
    for s in allst:
        b = broken(s)
        if not b: ok.append(s)
        for r in b:
            c[r] += 1; ex.setdefault(r, []).append(s)
    print(f"== {need.base}: {len(allst)} generated; reasonable under all four proposed rules: {len(ok)}")
    for r in sorted(RULES): print(f"   rule {r} broken by {c[r]:>5}")
    if need is Need.THIRST:
        for r in sorted(RULES):
            s = random.choice(ex[r]); print(f"\n   Example breaking rule {r}  ({RULES[r]})")
            print("      " + (render_do(s.do) if r == "A" else render_show(s.show)))
        print("\n   Three that pass all four rules:")
        for s in random.sample(ok, 3): print("      " + render_do(s.do)); print("      " + render_show(s.show)); print()
