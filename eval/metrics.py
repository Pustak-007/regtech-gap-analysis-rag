"""Metrics, kept small so each can be checked by hand (see tests/test_metrics.py)."""
STATUSES = ("met", "partial", "explained", "missing")

def gold_status(clause, label):
    from regtech.agent import decide
    return decide(clause, {k: 1 for k, v in label["elements"].items() if v}, label["explained"] or None)

def _para(c):
    try: return int(c.get("para"))
    except (TypeError, ValueError): return -1

def score(clauses, gold, findings, chunks_by_co, check):
    """findings: {company: {clause_id: finding dict}}"""
    t = dict(claims=0, cited_right=0, unsupported=0, fabricated=0, gold_elements=0, found=0, status_right=0, n=0, gap_n=0, gap_found=0, flagged=0, flagged_right=0, answered=0, raw_claims=0, raw_fabricated=0)
    conf = {(g, p): 0 for g in STATUSES for p in STATUSES}
    for co, labels in gold.items():
        for cid, lab in labels.items():
            f, c = findings[co][cid], clauses[cid]; g = gold_status(c, lab); t["n"] += 1; conf[g, f["status"]] += 1; t["status_right"] += g == f["status"]
            t["raw_claims"] += f["raw_claims"]; t["raw_fabricated"] += f["raw_fabricated"]
            for el, ok in lab["elements"].items():
                t["gold_elements"] += bool(ok); claim = f["evidence"].get(el)
                if claim:
                    t["claims"] += 1; right = _para(claim) in ok; t["cited_right"] += right; t["found"] += right; t["unsupported"] += not ok
                    t["fabricated"] += not check(claim, chunks_by_co[co])
            t["gap_n"] += g != "met"; t["flagged"] += f["status"] != "met"; t["gap_found"] += g != "met" and f["status"] != "met"
            genuine = all(check(e, chunks_by_co[co]) for e in f["evidence"].values()); t["answered"] += genuine and not f["needs_review"]
    d = lambda a, b: a / b if b else None
    f1 = []
    for s in STATUSES:
        tp = conf[s, s]; p = d(tp, sum(conf[g, s] for g in STATUSES)); r = d(tp, sum(conf[s, x] for x in STATUSES))
        if r is not None: f1.append(2 * p * r / (p + r) if p and r else 0.0)
    return dict(counts=t, confusion={f"{g}->{p}": v for (g, p), v in conf.items() if v},
                citation_precision=d(t["cited_right"], t["claims"]), citation_recall=d(t["found"], t["gold_elements"]),
                hallucination_rate=d(t["unsupported"], t["claims"]), fabricated_quote_rate=d(t["fabricated"], t["claims"]),
                raw_fabricated_quote_rate=d(t["raw_fabricated"], t["raw_claims"]), rule_coverage=d(t["answered"], t["n"]),
                status_accuracy=d(t["status_right"], t["n"]), status_macro_f1=sum(f1) / len(f1), gap_recall=d(t["gap_found"], t["gap_n"]), gap_precision=d(t["gap_found"], t["flagged"]))
