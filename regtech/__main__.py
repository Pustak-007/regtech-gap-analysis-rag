"""python -m regtech samples/kestrel_ridge.pdf --regulators HKEX SFC --provider recorded --out report.md"""
import argparse, json, pathlib
from .agent import Agent, applicable, to_dict
from .ingest import load_filing
from .llm import make
from .report import markdown
from .retrieve import Retriever
root = pathlib.Path(__file__).parent.parent
ap = argparse.ArgumentParser(prog="regtech"); ap.add_argument("filing"); ap.add_argument("--regulators", nargs="+", default=["HKEX"], choices=["HKEX", "HKMA", "SFC"])
ap.add_argument("--provider", default="recorded", choices=["gemini", "local", "recorded"]); ap.add_argument("--model"); ap.add_argument("--out", default="gap_report.md"); a = ap.parse_args()
title, chunks = load_filing(a.filing); cs = applicable(json.loads((root / "rules/clauses.json").read_text()), a.regulators)
llm = make(a.provider, a.model, root / "runs/llm_record.jsonl"); agent = Agent(llm, Retriever(chunks)); found = [to_dict(agent.run(c)) for c in cs]
pathlib.Path(a.out).write_text(markdown(title, cs, found, f"{llm.model} ({a.provider})", a.regulators), encoding="utf-8")
print(f"{title}\n{len(found)} clauses checked, {sum(f['status'] != 'met' for f in found)} with gaps or reasons, {llm.live_calls} live and {llm.replayed} replayed calls. Report: {a.out}")
