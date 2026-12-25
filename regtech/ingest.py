"""Turns a filing (PDF, .md or .txt) into numbered chunks that can be cited."""
import pathlib, re
from dataclasses import dataclass

@dataclass(frozen=True)
class Chunk:
    num: int      # paragraph number used in citations
    page: int
    text: str

FOOTER = re.compile(r"^(Fictional sample document|Page \d+)")
NUMBERED = re.compile(r"^(\d{1,3})\.\s+(\S.*)")

def _lines(path):
    if path.suffix.lower() == ".pdf":
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                for line in (page.extract_text() or "").splitlines(): yield i, line.strip()
    else:
        for line in path.read_text(encoding="utf-8").splitlines(): yield 1, line.strip()

def load_filing(path):
    """Returns (title, chunks). A paragraph starts at the next number in sequence, so '2028.' inside a
    sentence is not mistaken for a new paragraph. Unnumbered files are split on blank lines."""
    path = pathlib.Path(path); title, chunks, cur = "", [], None
    lines = [(p, l) for p, l in _lines(path) if not FOOTER.match(l)]
    for page, line in lines:
        m = NUMBERED.match(line)
        if m and int(m[1]) == (cur[0] + 1 if cur else 1):
            if cur: chunks.append(Chunk(cur[0], cur[1], " ".join(cur[2])))
            cur = [int(m[1]), page, [m[2]]]
        elif cur and line: cur[2].append(line)
        elif not cur and line: title = f"{title} {line.lstrip('# ')}".strip()
    if cur: chunks.append(Chunk(cur[0], cur[1], " ".join(cur[2])))
    if not chunks:
        blocks = re.split(r"\n\s*\n", "\n".join(l for _, l in lines))
        chunks = [Chunk(i, 1, " ".join(b.split())) for i, b in enumerate((b for b in blocks if b.strip()), 1)]
        title = path.stem
    return title, chunks
