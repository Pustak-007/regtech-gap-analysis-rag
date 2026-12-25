"""Recall of labelled evidence paragraphs in the retrieved set. No LLM involved."""
import argparse, json, pathlib, sys
root = pathlib.Path(__file__).parent.parent; sys.path.insert(0, str(root))
from regtech.ingest import load_filing
from regtech.retrieve import MiniLM, Retriever
from regtech.agent import queries_for
ap = argparse.ArgumentParser(); ap.add_argument("--minilm", help="model path or hub id; omit for BM25 only"); a = ap.parse_args()
clauses = {c["id"]: c for c in json.loads((root / "rules/clauses.json").read_text())}; gold = json.loads((root / "eval/gold.json").read_text())
emb = MiniLM(a.minilm) if a.minilm else None
for name, e in [("BM25", None)] + ([("BM25+MiniLM", emb)] if emb else []):
    for split, cos in {"dev": ["harbourline"], "test": ["pearl_lantern", "kestrel_ridge"]}.items():
        for mode in ("single query", "query per element"):
            row = []
            for k in (4, 8, 12):
                hit = n = 0
                for co in cos:
                    r = Retriever(load_filing(root / f"samples/{co}.pdf")[1], e)
                    for cid, lab in gold[co].items():
                        got = {c.num for c in r.search(queries_for(clauses[cid], mode == "query per element"), k)}
                        for g in list(lab["elements"].values()) + [lab["explained"]]:
                            if g: n += 1; hit += bool(set(g) & got)
                row.append(f"recall@{k}={hit}/{n} ({hit/n:.2f})")
            print(f"{name:12} {split:4} {mode:18}", "  ".join(row))
