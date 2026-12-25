"""Builds docs/index.html and the sample gap reports from runs/results.json. No model calls."""
import json, pathlib, sys
root = pathlib.Path(__file__).parent.parent; sys.path.insert(0, str(root))
from regtech.ingest import load_filing
from regtech.report import markdown, page
cs = json.loads((root / "rules/clauses.json").read_text()); r = json.loads((root / "runs/results.json").read_text()); titles = {co: load_filing(root / f"samples/{co}.pdf")[0] for co in r["findings"]["agent"]}
(root / "docs/index.html").write_text(page(cs, r, {k: v.split(" - ")[0].replace(" (FICTIONAL COMPANY)", " (fictional)") for k, v in titles.items()}), encoding="utf-8")
for co, f in r["findings"]["agent"].items():
    use = [c for c in cs if c["id"] in f]; (root / f"docs/gap_report_{co}.md").write_text(markdown(titles[co], use, list(f.values()), r["model"], sorted({c["regulator"] for c in use})), encoding="utf-8")
