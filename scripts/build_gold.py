"""Labels for the sample filings: clause -> element -> paragraph numbers that satisfy it ([] = gap).
'explained' lists paragraphs giving a considered reason for non-disclosure."""
import json, pathlib
G = {
"harbourline": {
 "13": dict(a=[4], b=[5], c=[6]), "14": dict(a=[5], b=[7], c=[8]), "15": dict(a=[2], b=[3]), "A2.1": dict(a=[10], b=[11]),
 "B2.1": dict(a=[15], b=[15]), "B7.2": dict(a=[37], b=[37]), "19(a)": dict(a=[17], b=[18], c=[]), "19(b)": dict(a=[19], b=[31]),
 "20": dict(a=[20], b=[21], c=[22]), "21": dict(a=[23], b=[24]), "22": dict(a=[25], b=[26], c=[27]), "24": dict(a=[28], b=[]),
 "26": dict(a=[], b=[], c=[], explained=[29]), "27": dict(a=[30], b=[31], c=[31]), "28(a)": dict(a=[12]), "28(b)": dict(a=[13]),
 "28(c)": dict(a=[], explained=[14]), "29": dict(a=[7], b=[13]), "31": dict(a=[], b=[24]), "33": dict(a=[27]), "34": dict(a=[32], b=[32]),
 "35": dict(a=[]), "37": dict(a=[34], b=[34], c=[]), "39": dict(a=[35], b=[36])},
"pearl_lantern": {
 "13": dict(a=[3], b=[4], c=[]), "14": dict(a=[4], b=[5], c=[6]), "15": dict(a=[2], b=[]), "A2.1": dict(a=[7], b=[]),
 "B2.1": dict(a=[], b=[]), "B7.2": dict(a=[9], b=[10]), "19(a)": dict(a=[11], b=[12], c=[13]), "19(b)": dict(a=[14], b=[15]),
 "20": dict(a=[16], b=[17], c=[]), "21": dict(a=[18], b=[19]), "22": dict(a=[22], b=[23], c=[24]), "24": dict(a=[25], b=[25]),
 "26": dict(a=[26], b=[27], c=[28]), "27": dict(a=[30], b=[], c=[31]), "28(a)": dict(a=[36]), "28(b)": dict(a=[37]), "28(c)": dict(a=[38]),
 "29": dict(a=[5], b=[]), "31": dict(a=[21], b=[21]), "33": dict(a=[39]), "34": dict(a=[], b=[]), "35": dict(a=[40]),
 "37": dict(a=[41], b=[41], c=[41]), "39": dict(a=[], b=[]),
 "3.1.5": dict(a=[14], b=[14]), "3.2.3": dict(a=[12], b=[]), "3.2.6": dict(a=[32], b=[32]), "5.1.3": dict(a=[33], b=[14, 33], c=[]),
 "5.3.4": dict(a=[26], b=[29]), "5.4.3": dict(a=[20], b=[21]), "5.5.4": dict(a=[34]), "6.2.1": dict(a=[35])},
"kestrel_ridge": {
 "13": dict(a=[3], b=[], c=[4, 12]), "14": dict(a=[], b=[], c=[]), "15": dict(a=[2], b=[2]), "A2.1": dict(a=[5], b=[6]),
 "B2.1": dict(a=[7], b=[]), "B7.2": dict(a=[8], b=[9]), "19(a)": dict(a=[10], b=[11], c=[]), "19(b)": dict(a=[13], b=[30]),
 "20": dict(a=[15, 18], b=[], c=[16]), "21": dict(a=[], b=[15, 18]), "22": dict(a=[19], b=[], c=[14]), "24": dict(a=[], b=[], explained=[28]),
 "26": dict(a=[], b=[], c=[], explained=[24]), "27": dict(a=[29], b=[30], c=[30]), "28(a)": dict(a=[31]), "28(b)": dict(a=[], explained=[32]),
 "28(c)": dict(a=[33]), "29": dict(a=[], b=[]), "31": dict(a=[], b=[]), "33": dict(a=[], explained=[34]), "34": dict(a=[35], b=[35]),
 "35": dict(a=[36]), "37": dict(a=[37], b=[], c=[37]), "39": dict(a=[38], b=[]),
 "10": dict(a=[10], b=[12], c=[11]), "11": dict(a=[13], b=[14], c=[]), "13s": dict(a=[18], b=[19], c=[]), "17": dict(a=[21]),
 "18(i)": dict(a=[22], b=[23]), "22(iii)": dict(a=[27], b=[]), "25": dict(a=[20]), "26(ii)": dict(a=[25], b=[26], c=[])}}
root = pathlib.Path(__file__).parent.parent
clauses = json.loads((root / "rules/clauses.json").read_text()); out = {}
for co, g in G.items():
    regs = {"harbourline": ["HKEX"], "pearl_lantern": ["HKEX", "HKMA"], "kestrel_ridge": ["HKEX", "SFC"]}[co]; out[co] = {}
    for c in clauses:
        if c["regulator"] in regs:
            key = "13s" if c["id"] == "SFC-21EC31-13" else c["ref"]; lab = dict(g[key]); ex = lab.pop("explained", [])
            assert set(lab) == set(c["elements"]), (co, c["id"])
            out[co][c["id"]] = {"elements": lab, "explained": ex}
(root / "eval/gold.json").write_text(json.dumps(out, indent=1)); print({k: (len(v), sum(len(x["elements"]) for x in v.values())) for k, v in out.items()})
