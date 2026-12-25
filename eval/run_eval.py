"""Runs every system on the labelled filings and writes runs/results.json.

python eval/run_eval.py                                             replay the published run, no key needed
python eval/run_eval.py --split dev --model gemini-3.5-flash-lite    replay the final development run
python eval/run_eval.py --provider gemini --split test               live run on the held-out filings"""
import argparse, json, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
root = pathlib.Path(__file__).parent.parent; sys.path[:0] = [str(root), str(root / "eval")]
from metrics import gold_status, score
from regtech.agent import Agent, Settings, applicable, check_citation, queries_for, to_dict
from regtech.ingest import load_filing
from regtech.llm import make
from regtech.retrieve import Retriever
SPLITS = {"dev": ["harbourline"], "test": ["pearl_lantern", "kestrel_ridge"]}
SYSTEMS = {"single prompt v1": Settings("assess_v1", k=6, neighbours=0, plan=False, verify=False, critic=False, second_look=False),
           "single prompt v2": Settings("assess_v2", k=6, neighbours=0, plan=False, verify=False, critic=False, second_look=False),
           "agent": Settings(), "agent, no critic": Settings(critic=False),
           "full document": Settings(full_document=True, critic=False)}
PUBLISHED = {"dev": ["agent"], "test": ["single prompt v2", "full document", "agent", "agent, no critic"]}   # what the default command runs

def keyword_baseline(clause, r, threshold):
    """No LLM: cite the best BM25 paragraph for each element if its score passes a threshold set on the dev filing."""
    ev = {}
    for el, t in clause["elements"].items():
        s = r.bm25.scores(f"{clause['title']}: {t}"); i = max(range(len(s)), key=lambda j: s[j])
        if s[i] >= threshold: ev[el] = {"para": r.chunks[i].num, "quote": r.chunks[i].text}
    st = "met" if len(ev) == len(clause["elements"]) else "partial" if ev else "missing"
    return dict(clause=clause["id"], status=st, evidence=ev, explanation=None, missing=[e for e in clause["elements"] if e not in ev], needs_review=False, log=["keyword baseline"], raw_claims=len(ev), raw_fabricated=0)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--provider", default="recorded"); ap.add_argument("--model"); ap.add_argument("--record", default=str(root / "runs/llm_record.jsonl"))
    ap.add_argument("--split", choices=["dev", "test", "all"], default="all"); ap.add_argument("--systems", nargs="*", choices=list(SYSTEMS)); ap.add_argument("--out", default=str(root / "runs/results.json")); a = ap.parse_args()
    clauses = {c["id"]: c for c in json.loads((root / "rules/clauses.json").read_text())}; gold = json.loads((root / "eval/gold.json").read_text())
    llm = make(a.provider, a.model, a.record); R = {co: Retriever(load_filing(root / f"samples/{co}.pdf")[1]) for co in gold}; ch = {co: r.chunks for co, r in R.items()}
    def base(co, th): return {cid: keyword_baseline(clauses[cid], R[co], th) for cid in gold[co]}
    dev = {co: gold[co] for co in SPLITS["dev"]}
    th = max((x / 2 for x in range(2, 31)), key=lambda x: score(clauses, dev, {co: base(co, x) for co in dev}, ch, check_citation)["status_macro_f1"])
    out = {"model": llm.model, "keyword_threshold": th, "splits": {}, "findings": {}}
    for split in (["dev", "test"] if a.split == "all" else [a.split]):
        g = {co: gold[co] for co in SPLITS[split]}; sysf = {"keyword baseline": {co: base(co, th) for co in g}}
        for name in a.systems or (PUBLISHED[split] if a.split == "all" else list(SYSTEMS)):
            one = lambda co, cid: to_dict(Agent(llm, R[co], SYSTEMS[name]).run(clauses[cid]))
            with ThreadPoolExecutor(4 if a.provider == "gemini" else 1) as ex: sysf[name] = {co: dict(zip(g[co], ex.map(lambda cid: one(co, cid), g[co]))) for co in g}
        out["splits"][split] = {n: score(clauses, g, f, ch, check_citation) for n, f in sysf.items()}
        for n, f in sysf.items(): out["findings"].setdefault(n, {}).update(f)
        print(f"\n{split}: {sum(len(v) for v in g.values())} clause checks, model {llm.model}")
        cols = ["status_accuracy", "status_macro_f1", "citation_precision", "citation_recall", "hallucination_rate", "raw_fabricated_quote_rate", "rule_coverage", "gap_recall", "gap_precision"]
        print(f"{'':18}" + " ".join(f"{c[:15]:>15}" for c in cols))
        for n, m in out["splits"][split].items(): print(f"{n:18}" + " ".join(f"{'n/a' if m[c] is None else format(m[c], '.3f'):>15}" for c in cols))
    served = [r for r in llm.cache.values() if r["model"] == llm.model]
    out["recorded_calls"] = len(served); out["served_by"] = sorted({r["served_by"] for r in served}); out["dates"] = sorted({r["date"] for r in served})
    pathlib.Path(a.out).write_text(json.dumps(out, indent=1)); print(f"\nlive calls {llm.live_calls}, replayed {llm.replayed}, saved {a.out}")
if __name__ == "__main__": main()
