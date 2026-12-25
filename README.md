# RegTech gap analysis (agentic RAG prototype)

Checks a listed company's report against 40 HKEX, HKMA and SFC climate and ESG clauses. It returns a checklist, a gap report, and a quoted paragraph behind every finding. The three sample companies are fictional.

![Checklist for a fictional fund manager](docs/demo.png)

> Prototype for learning. Not legal advice. Rule summaries are paraphrased, so check the official text before relying on them.

## How it works
```
report (PDF) -> numbered paragraphs
for each clause:
  plan        model writes sentences a report might contain
  retrieve    BM25 search with those sentences, plus neighbouring paragraphs
  assess      model names a paragraph and an exact quote for each element, or null
  verify      code checks that the quote is in that paragraph; one retry, then dropped
  critic      model checks that the paragraph really supports the element
  second look unread paragraphs are searched for anything still missing
  decide      code sets the status: met, partly met, reason given, or gap
```
The model finds evidence. Code decides the status. For example, a reason for not disclosing is accepted for "comply or explain" items but not for mandatory Scope 2 emissions:

![A missing Scope 2 figure is a gap even though a reason was given](docs/evidence.png)

## Results
Real run of `gemini-3.1-flash-lite` (Google Gemini API, free tier) on 25 December 2026. Held-out test: 64 clause checks on two filings that were not used for tuning.

| System | Status right | Citation precision | Evidence found | Unsupported claims | Gaps caught |
|---|---|---|---|---|---|
| Keyword baseline, no model | 40/64 (63%) | 34/123 (28%) | 34/95 (36%) | 35/123 (28%) | 7/30 (23%) |
| One prompt, top 6 paragraphs | 43/64 (67%) | 55/78 (71%) | 55/95 (58%) | 6/78 (8%) | 27/30 (90%) |
| One prompt, whole document | 52/64 (81%) | 88/107 (82%) | 88/95 (93%) | 13/107 (12%) | 21/30 (70%) |
| Agent without critic | 51/64 (80%) | 85/106 (80%) | 85/95 (89%) | 12/106 (11%) | 23/30 (77%) |
| **Agent** | **55/64 (86%)** | **85/99 (86%)** | **85/95 (89%)** | **6/99 (6%)** | **25/30 (83%)** |

- **Citation precision:** the cited paragraph is one the labels accept.
- **Unsupported claims:** the system says an element is covered, but the labels say it is not. This is the hallucination measure. Every quote in the agent's final output is word for word in its cited paragraph (99 of 99), because code enforces it.
- **Rule coverage:** all 64 clauses got an answer whose quotes were genuine.

**What this shows, and what it does not**
- The agent clearly beat the one-prompt version with six paragraphs (exact McNemar test, p = 0.012).
- Its lead over simply sending the whole document is small and could be chance (p = 0.45), and it used about 3.5 calls per clause instead of 1. On short reports, the simple method is a fair choice. Retrieval should matter more for reports that do not fit in a prompt, but that was not tested.
- The agent still missed 5 of 30 gaps. All five were partly met items that it called met. A person must review the output.

### How it was improved
Tuning used one filing (24 checks) with `gemini-3.5-flash-lite`:

| Change | Status right on the development filing |
|---|---|
| First prompt | 15/24 |
| Clearer rules for evidence and reasons | 16/24 |
| Full agent loop, reading around the top hits | 22/24 |

The review also found a bug in my citation check, which rejected real quotes that ended with a full stop, and a few wrong labels. Both were fixed before any model saw the test filings. The test then used a different model, because the first one's free daily limit ran out before its held-out run finished. That unfinished run is not reported.

## Rules covered
| Source | Clauses | Official text |
|---|---|---|
| HKEX Listing Rules, Appendix C2 (ESG Reporting Code) | 24 | [Consultation conclusions, April 2024](https://www.hkex.com.hk/-/media/HKEX-Market/News/Market-Consultations/2016-Present/April-2023-Climate-related-Disclosures/Conclusions-Apr-2024/cp202304cc.pdf), which contain the amended Code |
| HKMA Supervisory Policy Manual GS-1, Climate Risk Management | 8 | [V.1, 30 December 2021](https://brdr.hkma.gov.hk/eng/doc-ldg/docId/getPdf/20211230-2-EN/GS-1.pdf) |
| SFC circular 21EC31, climate risks for fund managers | 8 | [20 August 2021](https://apps.sfc.hk/edistributionWeb/api/circular/openFile?lang=EN&refNo=21EC31) |

`python scripts/verify_sources.py` downloads these documents and checks that each cited paragraph exists and covers the topic: 40 of 40 passed. HKEX's live online rulebook does not allow automated access, so later amendments were not checked. This is a selection of clauses, not the full rules.

## Try it
```bash
pip install -r requirements.txt
python -m pytest                          # 24 tests
python eval/run_eval.py                   # rebuilds the results from saved real responses, no key needed
python -m regtech samples/kestrel_ridge.pdf --regulators HKEX SFC --out report.md
```
Open `docs/index.html` for the demo, or read a [sample gap report](docs/gap_report_kestrel_ridge.md).

For a new report, use a live model:
```bash
export GEMINI_API_KEY=...                 # never commit a key
python -m regtech my_report.pdf --regulators HKEX --provider gemini
LOCAL_GGUF=model.gguf python -m regtech my_report.pdf --provider local    # needs llama-cpp-python; not evaluated here
```
`runs/llm_record.jsonl` holds the 534 saved responses behind the tables above. Recorded mode only replays them and stops if it meets a new prompt.

## Limits
- The filings and their labels were written with the same AI tools as the code. No compliance professional has reviewed the labels, and some are open to debate.
- The filings have 37 to 42 short paragraphs. Real reports run to many pages, with tables and charts that this does not read.
- Only two held-out filings, one model and one run.
- MiniLM embeddings are supported (`eval/retrieval_eval.py --minilm ...`), but the results above use BM25 with model-written queries.

Built by Pustak Poudel with AI tools (Claude Code), which wrote much of the code, samples and labels. MIT licence.
