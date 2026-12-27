#!/usr/bin/env python3
"""Build soyagacim.ayestech.com (index.html) from tools/raw.txt.

raw.txt: one person per line
  id|name|sex(M/F)|birth|birth place|death (year or Merhum/Merhume)|death place|parents|spouses|children|relation-to-root
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"


def load():
    people = {}
    for line in (TOOLS / "raw.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        f = line.split("|")
        f += [""] * (11 - len(f))
        pid, name, sex, b, bp, d, dp, par, sp, ch, rel = f[:11]
        ids = lambda s: [x for x in s.split(",") if x]
        p = {"id": pid, "n": name, "s": sex, "p": ids(par), "sp": ids(sp), "c": ids(ch), "r": rel}
        if b: p["b"] = b
        if bp: p["bp"] = bp
        if d in ("Merhum", "Merhume"):
            p["dead"] = 1
        elif d:
            p["d"] = d; p["dead"] = 1
        if dp: p["dp"] = dp
        people[pid] = p
    # make links symmetric so every view is consistent
    for p in people.values():
        for c in p["c"]:
            if c in people and p["id"] not in people[c]["p"]:
                people[c]["p"].append(p["id"])
        for par in p["p"]:
            if par in people and p["id"] not in people[par]["c"]:
                people[par]["c"].append(p["id"])
        for s in p["sp"]:
            if s in people and p["id"] not in people[s]["sp"]:
                people[s]["sp"].append(p["id"])
    return people


def main():
    people = load()
    css = (TOOLS / "base.css").read_text(encoding="utf-8")
    tpl = (TOOLS / "template.html").read_text(encoding="utf-8")
    data = json.dumps(list(people.values()), ensure_ascii=False, separators=(",", ":"))
    html = tpl.replace("/*BASE_CSS*/", css).replace("/*DATA*/[]", data).replace("{{COUNT}}", str(len(people)))
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"index.html: {len(people)} people")


if __name__ == "__main__":
    main()
