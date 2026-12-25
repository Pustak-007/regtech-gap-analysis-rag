"""Builds rules/clauses.json. Summaries and element wording are our own paraphrases, not rule text.
`anchor` is a few words found in the official paragraph, used by scripts/verify_sources.py."""
import json, pathlib
HKEX = "https://www.hkex.com.hk/-/media/HKEX-Market/News/Market-Consultations/2016-Present/April-2023-Climate-related-Disclosures/Conclusions-Apr-2024/cp202304cc.pdf"
HKMA = "https://brdr.hkma.gov.hk/eng/doc-ldg/docId/getPdf/20211230-2-EN/GS-1.pdf"
SFC = "https://apps.sfc.hk/edistributionWeb/api/circular/openFile?lang=EN&refNo=21EC31"
M, CE, G, B = "mandatory", "comply-or-explain", "supervisory guidance", "conduct requirement"
C = []
def add(reg, ref, title, ob, anchor, summary, **el):
    inst = {"HKEX": "Listing Rules Appendix C2 (ESG Reporting Code)", "HKMA": "SPM GS-1 Climate Risk Management, V.1 (30.12.2021)", "SFC": "Circular 21EC31 (20 Aug 2021), climate risk under the FMCC"}[reg]
    pre = {"HKEX": "HKEX-C2", "HKMA": "HKMA-GS1", "SFC": "SFC-21EC31"}[reg]
    C.append(dict(id=f"{pre}-{ref}", regulator=reg, instrument=inst, ref=ref, title=title, obligation=ob, summary=summary, elements=el, anchor=anchor, url={"HKEX": HKEX, "HKMA": HKMA, "SFC": SFC}[reg]))
h = lambda *a, **k: add("HKEX", *a, **k)
h("13", "Board statement on ESG", M, "A statement from the board", "The board must say how it oversees ESG, how it ranks material issues, and how it tracks progress.",
  a="Board oversight of ESG is stated", b="How material ESG issues are evaluated or prioritised", c="How the board reviews progress against ESG goals")
h("14", "Reporting principles applied", M, "application of the following Reporting", "The report must show how materiality, quantitative and consistency principles were applied.",
  a="Process used to identify material ESG factors", b="Standards or conversion-factor sources used for emissions or energy figures", c="Changes in methods or KPIs, or a statement that there were none")
h("15", "Reporting boundary", M, "reporting boundaries of the ESG report", "The report must describe what is inside its scope and how that scope was chosen.",
  a="Which entities or operations are covered", b="How the entities or operations were chosen")
h("A2.1", "Energy use", CE, "energy consumption by type", "Energy use by type, in total and as an intensity.",
  a="Total energy use by type", b="Energy intensity (per unit, employee or similar)")
h("B2.1", "Work-related deaths", CE, "work-related fatalities", "Number and rate of work-related deaths over three years.",
  a="Number of work-related deaths for each of the past three years", b="Rate of work-related deaths")
h("B7.2", "Anti-corruption controls", CE, "whistle-blowing", "Preventive and whistle-blowing measures and how they are run and checked.",
  a="Preventive anti-corruption measures or whistle-blowing procedures", b="How those measures are implemented or monitored")
h("19(a)", "Climate governance body", CE, "governance body(s)", "Who oversees climate matters, how they are informed, and whether they have the skills.",
  a="Named body or person responsible for climate oversight", b="How and how often that body is informed about climate matters", c="How the body makes sure it has suitable climate skills")
h("19(b)", "Management's climate role", CE, "management-level committee", "Management's delegated role and the controls that support oversight.",
  a="Climate role delegated to a management position or committee", b="Climate controls or procedures built into other internal functions")
h("20", "Climate risks and time horizons", CE, "climate-related physical risk or climate-related", "Climate risks and opportunities, their type, and when they are expected to bite.",
  a="Specific climate risks or opportunities described", b="Risks classified as physical or transition", c="Short, medium and long term defined or applied to the risks")
h("21", "Business model and value chain", CE, "business model and value chain", "Effects on the business model and value chain and where they are concentrated.",
  a="Effects on the issuer's business model or value chain", b="Where in the business the risks are concentrated")
h("22", "Strategy, transition plan, resourcing", CE, "transition plan", "How the issuer responds, its transition plan (or a statement that it has none), and resourcing.",
  a="Actions taken or planned in response to climate risks", b="A transition plan, or a statement that there is none", c="How the response is resourced")
h("24", "Current financial effects", CE, "carrying amounts of assets and liabilities", "Effect on this year's financial statements and risk of material adjustment next year.",
  a="Effect of climate matters on this period's results, position or cash flows", b="Whether a material adjustment to carrying amounts is likely next year")
h("26", "Climate resilience and scenarios", CE, "climate-related scenario analysis", "Scenario analysis of the issuer's own strategy: scenarios, timing and assumptions, and implications.",
  a="Which climate scenarios were used", b="When the analysis was done, its time horizon or key assumptions", c="What the results mean for strategy or resilience")
h("27", "Climate risk process", CE, "integrated into and", "How climate risks are identified, ranked against other risks and built into overall risk management.",
  a="Process to identify or assess climate risks", b="How climate risks are prioritised relative to other risks", c="Climate risk process is integrated into overall risk management")
h("28(a)", "Scope 1 emissions", M, "Scope 1 greenhouse gas emissions", "Gross Scope 1 emissions in tonnes of CO2 equivalent.", a="Issuer's own Scope 1 (direct) emissions figure")
h("28(b)", "Scope 2 emissions", M, "Scope 2 greenhouse gas emissions", "Gross Scope 2 emissions in tonnes of CO2 equivalent.", a="Issuer's own Scope 2 (purchased energy) emissions figure")
h("28(c)", "Scope 3 emissions", CE, "Scope 3 greenhouse gas emissions", "Gross Scope 3 emissions in tonnes of CO2 equivalent.", a="Issuer's Scope 3 (value chain) emissions figure")
h("29", "Emissions measurement approach", M, "location-based Scope 2", "Measurement standard and approach, and location-based Scope 2.",
  a="Measurement standard or approach for the issuer's own emissions", b="Scope 2 reported on a location (grid average) basis")
h("31", "Assets exposed to physical risk", CE, "vulnerable to climate-related physical risks", "Amount and share of assets or activities exposed to physical climate risk.",
  a="Amount of assets or activities exposed to physical risk", b="Percentage of assets or activities exposed to physical risk")
h("33", "Climate capital deployment", CE, "amount of capital expenditure, financing or investment", "Money put towards climate risks and opportunities.", a="Amount spent, financed or invested for climate risks or opportunities")
h("34", "Internal carbon price", CE, "applying a carbon price", "Whether and how a carbon price is used, and the price, or a statement that none is applied.",
  a="How a carbon price is used, or a statement that none is applied", b="Price per tonne used, or a statement that none is applied")
h("35", "Climate in remuneration", CE, "factored", "Whether climate affects pay, or a negative statement.", a="Whether climate considerations affect remuneration, including a statement that they do not")
h("37", "Climate targets", CE, "metric used to set the target", "Climate targets with metric, period, base period and type.",
  a="Climate target with a stated metric", b="Target period and base period", c="Whether the target is absolute or intensity based")
h("39", "Performance against targets", CE, "performance against each climate-related", "Progress on each target and analysis of the trend.",
  a="Performance against the climate target", b="Analysis of trends or reasons for changes")
k = lambda *a, **e: add("HKMA", *a, **e)
k("3.1.5", "Designated climate risk personnel", G, "designate", "Named people or a committee with authority and know-how for climate risk.",
  a="Personnel or committee designated for climate risk", b="They have sufficient authority or relevant expertise")
k("3.2.3", "Climate information to the board", G, "regularly be provided with relevant management", "The board regularly gets climate information and policy updates.",
  a="Board or its committee regularly receives climate management information", b="Board receives updates on climate policy or regulatory developments")
k("3.2.6", "Climate in risk appetite", G, "reflected explicitly in the RAS", "Climate in the risk appetite statement, moving towards numeric metrics.",
  a="Climate risk is in the risk appetite statement", b="Quantitative climate metric or limit")
k("5.1.3", "Three lines of defence", G, "three lines of defence", "Climate risk duties split over business, risk/compliance and audit.",
  a="First line (business units) climate duties", b="Second line (risk or compliance) climate duties", c="Third line (internal audit) climate duties")
k("5.3.4", "Scenario design", G, "Multiple scenarios", "Several scenarios covering physical and transition risk.",
  a="More than one climate scenario used", b="Both physical and transition risks covered in the scenario work")
k("5.4.3", "Portfolio monitoring", G, "more vulnerable", "Track exposure to transition-sensitive sectors and to collateral exposed to physical risk.",
  a="Exposure to sectors sensitive to transition risk is monitored", b="Collateral exposed to physical risk is monitored")
k("5.5.4", "Counterparty measures", G, "lower loan-to-value limit", "Mitigation for counterparties out of line with climate strategy.", a="Measures applied to counterparties not aligned with climate strategy")
k("6.2.1", "TCFD-aligned disclosure", G, "aligned with TCFD", "Climate disclosure aligned at least with TCFD.", a="Disclosure is aligned with TCFD recommendations")
s = lambda *a, **e: add("SFC", *a, **e)
s("10", "Board role (fund manager)", B, "oversee progress against goals", "Board role in bringing climate into investment and risk processes, tracking goals, and being informed.",
  a="Board or committee role in bringing climate into investment and risk processes", b="Board or committee oversees progress on climate goals", c="How and how often the board or committee is informed")
s("11", "Management role (fund manager)", B, "devote sufficient human and technical resources", "Management roles, resources, and controls for climate risk.",
  a="Climate risk roles assigned to management", b="Staff, training, data or other resources devoted", c="Internal controls and written procedures for climate risk")
s("13", "Climate risk in investment management", B, "factor the material climate-related risks", "Identify material climate risks per fund, use them in investing, and assess performance impact.",
  a="Material climate risks identified for each strategy or fund", b="Climate risks factored into the investment process", c="Impact of climate risks on performance of investments assessed")
s("17", "Tools and metrics", B, "appropriate tools and metrics", "Use tools and metrics to quantify climate risk.", a="Tools or metrics used to quantify climate risk")
s("18(i)", "Scenario analysis (large managers)", B, "relevance and utility of scenario analysis", "Large managers assess whether scenario analysis is useful and plan its rollout.",
  a="Relevance or usefulness of scenario analysis for funds assessed", b="Plan or timetable to implement scenario analysis for funds")
s("22(iii)", "Annual disclosure review", B, "review disclosures at least annually", "Yearly review of disclosures and prompt notice of material changes to investors.",
  a="Climate disclosures reviewed at least yearly", b="Investors told of material changes")
s("25", "Irrelevance exceptions", B, "irrelevant to certain types of investment", "Disclose the funds or strategies where climate risk is judged irrelevant.", a="Funds or strategies where climate risk is judged irrelevant are disclosed")
s("26(ii)", "Portfolio carbon footprint (large managers)", B, "portfolio carbon footprints", "Fund-level footprint, how it was calculated, its limits, and the share of investments covered.",
  a="Portfolio carbon footprint at fund level", b="Calculation method, assumptions and limitations", c="Proportion of investments covered by the footprint")
p = pathlib.Path(__file__).parent.parent / "rules/clauses.json"
p.write_text(json.dumps(C, indent=1)); print(len(C), "clauses", sum(len(c["elements"]) for c in C), "elements")
