"""Renders the fictional sample filings (samples/*.md) to PDF, the format the pipeline ingests."""
import pathlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
root = pathlib.Path(__file__).parent.parent; st = getSampleStyleSheet()
def footer(c, d):
    c.setFont("Helvetica", 8); c.drawString(60, 30, "Fictional sample document made for software testing. Not a real company or filing.")
for md in sorted((root / "samples").glob("*.md")):
    lines = [l for l in md.read_text().splitlines() if l.strip()]
    body = [Paragraph(lines[0].lstrip("# "), st["Title"]), Spacer(1, 10)]
    for l in lines[1:]: body += [Paragraph(l, st["BodyText"]), Spacer(1, 5)]
    SimpleDocTemplate(str(md.with_suffix(".pdf")), pagesize=A4, title=lines[0].lstrip("# "), author="Fictional sample", invariant=1).build(body, onFirstPage=footer, onLaterPages=footer)
    print(md.with_suffix(".pdf").name)
