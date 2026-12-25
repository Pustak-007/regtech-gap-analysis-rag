import json, pathlib, sys
import pytest
root = pathlib.Path(__file__).parent.parent; sys.path[:0] = [str(root), str(root / "eval")]
from metrics import gold_status, score
from regtech.agent import Agent, Settings, check_citation, decide
from regtech.ingest import Chunk, load_filing
from regtech.llm import LLM, LLMError, make
from regtech.retrieve import BM25, Retriever, tokens
CL = {c["id"]: c for c in json.loads((root / "rules/clauses.json").read_text())}; GOLD = json.loads((root / "eval/gold.json").read_text())
CH = [Chunk(1, 1, "Scope 1 emissions were 4.2 tonnes."), Chunk(2, 1, "The board meets every quarter. It reviews risk."), Chunk(3, 1, "No carbon price is applied.")]
CE = {"id": "T", "title": "t", "summary": "s", "obligation": "comply-or-explain", "elements": {"a": "x", "b": "y"}}

class Fake(LLM):
    """Scripted stand-in used only in tests."""
    def __init__(self, *answers): super().__init__(); self.model, self.answers = "fake", list(answers)
    def ask(self, prompt): return json.dumps(self.answers.pop(0))

def test_pdf_and_markdown_give_the_same_paragraphs():
    for co, n in {"harbourline": 37, "pearl_lantern": 42, "kestrel_ridge": 38}.items():
        a, b = load_filing(root / f"samples/{co}.pdf")[1], load_filing(root / f"samples/{co}.md")[1]
        assert len(a) == n and [c.text for c in a] == [c.text for c in b]
def test_number_inside_text_does_not_start_a_paragraph(tmp_path):
    p = tmp_path / "x.txt"; p.write_text("Title\n1. Plan runs to\n2028. Then stops\n2. Next"); assert [c.text for c in load_filing(p)[1]] == ["Plan runs to 2028. Then stops", "Next"]
def test_bm25_hand_value():
    b = BM25(["cat dog", "dog"]); s = b.scores("cat")   # idf = ln(1 + 1.5/1.5) = 0.6931, tf part = 2.5 / (1 + 1.5*(0.25 + 0.75*2/1.5)) = 0.8696
    assert s[0] == pytest.approx(0.6931 * 0.8696, abs=1e-3) and s[1] == 0
def test_tokens_drop_stop_words(): assert tokens("The board is reviewing risks") == ["board", "review", "risk"]
def test_neighbours_are_added():
    r = Retriever(CH); assert [c.num for c in r.search(["carbon price"], 1)] == [3]; assert [c.num for c in r.search(["carbon price"], 1, 1)] == [2, 3]
@pytest.mark.parametrize("para,quote,ok", [(1, "Scope 1 emissions were 4.2 tonnes.", True), (1, "scope 1 EMISSIONS were 4.2", True), (2, "The board meets every quarter.", True),
    (1, "emissions were 42 tonnes", False), (2, "Scope 1 emissions were", False), (9, "The board meets every quarter", False), (2, "board meets", False), (None, "x", False), (2, "The board meets every month", False)])
def test_citation_check(para, quote, ok): assert check_citation({"para": para, "quote": quote}, CH) is ok
def test_status_rules():
    m = {**CE, "obligation": "mandatory"}; e = {"para": 1}
    assert decide(CE, {"a": 1, "b": 1}, None) == "met" and decide(CE, {"a": 1}, e) == "partial" and decide(CE, {}, e) == "explained" and decide(CE, {}, None) == "missing"
    assert decide(m, {}, e) == "missing"      # a mandatory item cannot be explained away
def test_agent_retries_then_drops_a_made_up_quote():
    good, bad = {"para": 2, "quote": "The board meets every quarter"}, {"para": 2, "quote": "The board approved a net zero plan"}
    f = Agent(Fake({"elements": {"a": good, "b": bad}}, {"elements": {"b": bad}}), Retriever(CH), Settings(plan=False, critic=False, second_look=False)).run(CE)
    assert set(f.evidence) == {"a"} and f.status == "partial" and f.needs_review and (f.raw_claims, f.raw_fabricated) == (2, 1)
def test_critic_can_reject():
    f = Agent(Fake({"elements": {"a": {"para": 2, "quote": "The board meets every quarter"}}}, {"verdicts": {"a": False}}), Retriever(CH), Settings(plan=False, second_look=False)).run(CE); assert f.status == "missing"
def test_bad_model_output_is_a_gap_not_a_crash():
    f = Agent(Fake({"elements": "none"}), Retriever(CH), Settings(plan=False, critic=False, second_look=False)).run(CE); assert f.status == "missing"
def test_metrics_by_hand():
    gold = {"c": {"T": {"elements": {"a": [1], "b": []}, "explained": []}}}; F = lambda ev, st: {"c": {"T": dict(evidence=ev, status=st, needs_review=False, raw_claims=len(ev), raw_fabricated=0)}}
    q = lambda n, t: {"para": n, "quote": t}
    s = score({"T": CE}, gold, F({"a": q(1, "Scope 1 emissions were"), "b": q(3, "No carbon price is")}, "met"), {"c": CH}, check_citation)
    assert s["citation_precision"] == .5 and s["hallucination_rate"] == .5 and s["citation_recall"] == 1 and s["status_accuracy"] == 0 and s["gap_recall"] == 0 and s["fabricated_quote_rate"] == 0
    s = score({"T": CE}, gold, F({"a": q(1, "Scope 1 emissions were")}, "partial"), {"c": CH}, check_citation); assert s["status_accuracy"] == s["gap_recall"] == s["citation_precision"] == 1 and s["hallucination_rate"] == 0
def test_labels_point_to_real_clauses_and_paragraphs():
    n = 0
    for co, g in GOLD.items():
        nums = {c.num for c in load_filing(root / f"samples/{co}.md")[1]}
        for cid, l in g.items(): n += 1; assert set(l["elements"]) == set(CL[cid]["elements"]) and all(set(v) <= nums for v in [*l["elements"].values(), l["explained"]])
    assert n == 88
def test_mandatory_scope_2_reason_counts_as_gap(): assert gold_status(CL["HKEX-C2-28(b)"], GOLD["kestrel_ridge"]["HKEX-C2-28(b)"]) == "missing"
def test_recorded_mode_never_invents():
    with pytest.raises(LLMError): make("recorded").ask("something never asked")
def test_gemini_needs_a_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(LLMError): make("gemini").ask("x")
def test_replay_reproduces_published_results(tmp_path):
    import subprocess
    out = tmp_path / "r.json"; subprocess.run([sys.executable, str(root / "eval/run_eval.py"), "--out", str(out)], check=True, capture_output=True)
    a, b = json.loads(out.read_text()), json.loads((root / "runs/results.json").read_text()); assert a["splits"] == b["splits"] and a["findings"] == b["findings"]
