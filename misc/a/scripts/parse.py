"""Turn the fetched pages into speaker-labelled text. Usage: python3 -I parse.py DATA_DIR OUT_JSON"""
import glob
import html
import json
import os
import re
import sys

TAG = re.compile(r"<[^>]+>")


def clean(s):
    s = TAG.sub(" ", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def parse_lex(text):
    turns = []
    last = None
    for m in re.finditer(
        r'<div class="ts-segment">\s*<span class="ts-name">(.*?)</span>.*?<span class="ts-text">(.*?)</span>\s*</div>',
        text, re.S):
        name = clean(m.group(1)) or last
        last = name
        turns.append((name, clean(m.group(2))))
    return turns


LABEL = re.compile(
    r"^\s*<strong>\s*([^<]{2,60}?)\s*:?\s*</strong>\s*(?:\(\s*[\d:]+\s*\))?\s*:?\s*(.*)$", re.S)


def parse_quanta(text):
    turns = []
    cur = None
    started = False
    for m in re.finditer(r"<p\b[^>]*>(.*?)</p>", text, re.S):
        body = m.group(1)
        lm = LABEL.match(body)
        if lm:
            label = clean(lm.group(1)).rstrip(":").strip()
            # a speaker label is a short name, mostly letters
            if re.fullmatch(r"[A-Za-z .'\-]{2,40}", label) and len(label.split()) <= 4:
                cur = label.upper().split()[-1]
                started = True
                turns.append((cur, clean(lm.group(2))))
                continue
        if started and cur:
            t = clean(body)
            if t:
                turns.append((cur, t))
    return turns


def main(data_dir, out_json):
    out = {}
    for f in sorted(glob.glob(os.path.join(data_dir, "lex", "*.html"))):
        text = open(f, encoding="utf-8", errors="replace").read()
        out["lex/" + os.path.basename(f)[:-5]] = parse_lex(text)
    for f in sorted(glob.glob(os.path.join(data_dir, "joy", "*.html"))):
        text = open(f, encoding="utf-8", errors="replace").read()
        out["joy/" + os.path.basename(f)[:-5]] = parse_quanta(text)
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(out, fh)
    for k, turns in out.items():
        words = {}
        for name, t in turns:
            words[name] = words.get(name, 0) + len(t.split())
        last = turns[-1][0] if turns else None
        print(k)
        print("   ", sorted(words.items(), key=lambda x: -x[1]), "| last speaker:", last)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
