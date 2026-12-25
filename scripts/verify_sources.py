"""Downloads the official documents and checks that every clause's paragraph exists and holds its anchor words.
Usage: python scripts/verify_sources.py [folder]   (needs `pdftotext`; files are not committed)"""
import json, pathlib, re, subprocess, sys, urllib.request
root = pathlib.Path(__file__).parent.parent
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root / "sources"); out.mkdir(exist_ok=True)
clauses = json.loads((root / "rules/clauses.json").read_text())
def text(reg, url):
    p = out / f"{reg}.pdf"
    if not p.exists():
        r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (rule-reference check)"})
        p.write_bytes(urllib.request.urlopen(r, timeout=90).read())
    return subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, check=True).stdout.replace("\f", "\n")
def paragraph(reg, ref, t):
    """Text from the paragraph's own number up to the next paragraph number."""
    if reg == "HKEX":
        t = t[t.index("Part B: Mandatory Disclosure Requirements"):]   # first full text of the Code: Main Board
        if ref[0] in "AB":
            m = re.search(rf"KPI {re.escape(ref)}\b.*?(?=KPI [AB]\d|Aspect [AB]\d)", t, re.S); return m and m.group(0)
        t = t[: t.index("Part B: Consequential changes to the Listing Rules")]
        n = int(re.match(r"\d+", ref).group())
        m = re.search(rf"^ *{n}\.\s.*?(?=^ *{n+1}\.\s)", t, re.S | re.M)
        body = m and m.group(0)
        sub = re.search(r"\((\w)\)", ref)
        if body and sub:
            m = re.search(rf"^ *(?:\d+\.\s+)?\({sub.group(1)}\)\s.*?(?=^ *\({chr(ord(sub.group(1))+1)}\)\s|\Z)", body, re.S | re.M); body = m and m.group(0)
        return body
    if reg == "HKMA":
        a, b, c = ref.split(".")
        m = re.search(rf"^ *{re.escape(ref)}\s.*?(?=^ *{a}\.\d+(?:\.\d+)?\s|^ *{int(a)+1}\.\s|\Z)", t[t.index("1.1.1"):], re.S | re.M); return m and m.group(0)
    n = int(re.match(r"\d+", ref).group())
    m = re.search(rf"^ *{n}\. .*?(?=^ *{n+1}\. )", t, re.S | re.M); return m and m.group(0)
squash = lambda s: re.sub(r"\W+", "", s).lower()
bad, texts = 0, {}
for c in clauses:
    t = texts.setdefault(c["regulator"], None) or text(c["regulator"], c["url"]); texts[c["regulator"]] = t
    p = paragraph(c["regulator"], c["ref"], t)
    ok = bool(p) and squash(c["anchor"]) in squash(p)
    bad += not ok
    print("OK  " if ok else "FAIL", c["id"], "|", c["title"])
print(f"{len(clauses)-bad}/{len(clauses)} clause references confirmed in the official documents"); sys.exit(bad > 0)
