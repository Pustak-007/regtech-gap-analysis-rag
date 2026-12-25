"""Checklist and gap report (Markdown) and the static demo page (HTML)."""
import html, json, pathlib
LABEL = {"met": "Met", "partial": "Partly met", "explained": "Not disclosed, reason given", "missing": "Gap"}

def markdown(title, clauses, findings, model, regulators):
    by = {f["clause"]: f for f in findings}; n = {s: sum(f["status"] == s for f in findings) for s in LABEL}
    cell = lambda s: str(s).replace("|", "\\|")
    out = [f"# Gap report: {title}", "", f"Rules checked: {', '.join(regulators)} ({len(findings)} clauses). Model: {model}. Prototype output, not legal advice. A person must confirm every line.", "",
           "| " + " | ".join(LABEL.values()) + " |", "|" + "---|" * len(LABEL), "| " + " | ".join(str(n[s]) for s in LABEL) + " |", "", "## Gaps to act on", ""]
    for c in clauses:
        f = by[c["id"]]
        if f["status"] == "met": continue
        out.append(f"- **{c['id']} {c['title']}** ({c['obligation']}): {LABEL[f['status']]}. Not found: " + "; ".join(c["elements"][e] for e in f["missing"]) + (f". Reason in paragraph {f['explanation']['para']}: \"{f['explanation']['quote']}\"" if f["explanation"] and f["status"] in ("explained", "missing") else "") + (" **Needs manual review.**" if f["needs_review"] else ""))
    out += ["", "## Full checklist", "", "| Clause | Requirement | Status | Evidence |", "|---|---|---|---|"]
    for c in clauses:
        f = by[c["id"]]; ev = "<br>".join(f"({k}) para {v['para']}: \"{cell(v['quote'])}\"" for k, v in sorted(f["evidence"].items())) or "none"
        out.append(f"| [{c['id']}]({c['url']}) | {cell(c['title'])} | {LABEL[f['status']]} | {ev} |")
    return "\n".join(out) + "\n"

def page(clauses, results, filings):
    data = {"clauses": {c["id"]: c for c in clauses}, "findings": results["findings"]["agent"], "filings": filings, "label": LABEL}
    m = results["splits"]["test"]; pct = lambda x: "n/a" if x is None else f"{x*100:.0f}%"
    cols = [("status_accuracy", "Status right"), ("citation_precision", "Citation precision"), ("citation_recall", "Evidence found"), ("hallucination_rate", "Unsupported claims"), ("gap_recall", "Gaps caught")]
    rows = "".join(f"<tr><th scope=row>{html.escape(n)}</th>" + "".join(f"<td>{pct(v[k])}</td>" for k, _ in cols) + "</tr>" for n, v in m.items())
    t = (pathlib.Path(__file__).parent / "page.html").read_text(encoding="utf-8")
    return t.replace("{{HEAD}}", "".join(f"<th scope=col>{l}</th>" for _, l in cols)).replace("{{ROWS}}", rows).replace("{{N}}", str(next(iter(m.values()))["counts"]["n"])).replace("{{MODEL}}", html.escape(results["model"])).replace("{{DATES}}", ", ".join(results["dates"])).replace("{{DATA}}", json.dumps(data).replace("</", "<\\/"))
