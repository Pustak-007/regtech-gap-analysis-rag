"""Agent loop: plan -> retrieve -> assess -> verify citation -> critic -> second look -> status.

The LLM only finds and judges evidence. Code decides whether a citation is genuine and what the status is."""
import pathlib, re
from dataclasses import asdict, dataclass, field

PROMPTS = pathlib.Path(__file__).parent.parent / "prompts"
prompt = lambda name, **k: (PROMPTS / f"{name}.txt").read_text(encoding="utf-8").format(**k)
# Lower case, punctuation dropped, but decimal points and % kept so that 4.2 never matches 42.
squash = lambda s: " ".join(re.sub(r"\.(?!\d)|[^\w%$.]+", " ", str(s)).lower().split())

def queries_for(clause, per_element=True):
    base = f"{clause['title']}. {clause['summary']}"
    return [base] + [f"{clause['title']}: {t}" for t in clause["elements"].values()] if per_element else [base + " " + " ".join(clause["elements"].values())]

@dataclass
class Finding:
    clause: str
    status: str = "missing"
    evidence: dict = field(default_factory=dict)      # element -> {"para", "quote"}
    explanation: dict | None = None
    missing: list = field(default_factory=list)
    needs_review: bool = False
    log: list = field(default_factory=list)           # audit trail of what each step did
    raw_claims: int = 0                               # claims before any check
    raw_fabricated: int = 0                           # of those, quote not found in the cited paragraph

def check_citation(claim, chunks):
    """True only if the quote (at least three words) appears in the cited paragraph."""
    if not isinstance(claim, dict): return False
    try: para = int(claim.get("para"))
    except (TypeError, ValueError): return False
    q = squash(claim.get("quote", ""))
    return len(q.split()) >= 3 and any(c.num == para and f" {q} " in f" {squash(c.text)} " for c in chunks)

def decide(clause, evidence, explanation):
    """Status rule. A reason for not disclosing only counts under comply-or-explain provisions."""
    if len(evidence) == len(clause["elements"]): return "met"
    if evidence: return "partial"
    return "explained" if explanation and clause["obligation"] == "comply-or-explain" else "missing"

@dataclass
class Settings:
    prompt: str = "assess_v2"
    k: int = 12
    neighbours: int = 6          # also read around the top hits
    plan: bool = True
    verify: bool = True          # citation check with one retry
    critic: bool = True
    second_look: bool = True
    full_document: bool = False

class Agent:
    def __init__(self, llm, retriever, settings=None): self.llm, self.r, self.s = llm, retriever, settings or Settings()

    def plan(self, clause):
        out = self.llm.ask_json(prompt("plan", title=clause["title"], summary=clause["summary"], elements=self._els(clause, clause["elements"]))) or {}
        s = out.get("sentences"); return [str(v) for v in s.values()] if isinstance(s, dict) else []

    @staticmethod
    def _els(clause, ids): return "\n".join(f"{i}: {clause['elements'][i]}" for i in ids)

    def _assess(self, clause, ids, chunks, note=""):
        p = prompt(self.s.prompt, id=clause["id"], title=clause["title"], summary=clause["summary"], elements=self._els(clause, ids),
                   extracts="\n".join(f"[{c.num}] {c.text}" for c in chunks)) + note
        out = self.llm.ask_json(p) or {}; els = out.get("elements"); els = els if isinstance(els, dict) else {}
        return {i: els[i] for i in ids if isinstance(els.get(i), dict)}, out.get("explanation") if isinstance(out.get("explanation"), dict) else None

    def _round(self, clause, ids, chunks, f):
        claims, expl = self._assess(clause, ids, chunks)
        f.raw_claims += len(claims); bad = [i for i, c in claims.items() if not check_citation(c, chunks)]; f.raw_fabricated += len(bad)
        f.log.append(f"assess: claimed {sorted(claims) or 'nothing'} from paragraphs {[c.num for c in chunks]}")
        if not self.s.verify: return claims, expl
        if bad:
            f.log.append(f"verify: quote not found for {bad}, asked again")
            again, _ = self._assess(clause, bad, chunks, "\n\nYour last answer had quotes that are not in the cited paragraph. Copy each quote exactly from one paragraph, or answer null.\n")
            for i in bad:
                if check_citation(again.get(i), chunks): claims[i] = again[i]
                else: claims.pop(i); f.needs_review = True; f.log.append(f"verify: dropped {i}, no genuine quote")
        if expl and expl.get("para") is None: expl = None
        if expl and not check_citation(expl, chunks): f.log.append("verify: dropped explanation, no genuine quote"); expl = None
        if self.s.critic and claims:
            v = (self.llm.ask_json(prompt("critic", id=clause["id"], title=clause["title"], summary=clause["summary"],
                 claims="\n".join(f"{i}: element \"{clause['elements'][i]}\" is claimed from paragraph: \"{next(c.text for c in chunks if c.num == int(claims[i]['para']))}\"" for i in claims))) or {}).get("verdicts")
            for i in list(claims):
                if isinstance(v, dict) and v.get(i) is False: claims.pop(i); f.log.append(f"critic: rejected {i}")
        return claims, expl

    def run(self, clause):
        f = Finding(clause["id"]); ids = list(clause["elements"])
        if self.s.full_document: chunks = self.r.chunks
        else:
            q = queries_for(clause); hints = self.plan(clause) if self.s.plan else []
            chunks = self.r.search(q + hints, self.s.k, self.s.neighbours)
        f.evidence, f.explanation = self._round(clause, ids, chunks, f)
        left = [i for i in ids if i not in f.evidence]; seen = {c.num for c in chunks}
        if self.s.second_look and left and not self.s.full_document:
            more = [c for c in self.r.search([clause["elements"][i] for i in left] + hints, len(self.r.chunks)) if c.num not in seen]
            order = {c.num: n for n, c in enumerate(self.r.rank(" ".join([clause["elements"][i] for i in left] + hints)))}
            more = sorted(sorted(more, key=lambda c: order[c.num])[: self.s.k], key=lambda c: c.num)
            if more:
                f.log.append(f"second look for {left}"); ev, ex = self._round(clause, left, more, f)
                f.evidence.update(ev); f.explanation = f.explanation or ex
        f.missing = [i for i in ids if i not in f.evidence]
        f.status = decide(clause, f.evidence, f.explanation)
        return f

def applicable(clauses, regulators): return [c for c in clauses if c["regulator"] in regulators]
def to_dict(f): return asdict(f)
