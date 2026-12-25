"""BM25 paragraph retrieval, with optional MiniLM embeddings fused by reciprocal rank."""
import math, re
from collections import Counter

STOP = set("a an and are as at be by for from has have how in into is it its of on or that the their them they this to was were what when where which who whether with".split())
def tokens(text):
    out = []
    for w in re.findall(r"[a-z0-9]+", text.lower()):
        if w in STOP: continue
        for suf in ("ing", "ies", "ed", "es", "s"):
            if w.endswith(suf) and len(w) - len(suf) >= 4: w = w[: -len(suf)]; break
        out.append(w)
    return out

class BM25:
    def __init__(self, texts, k1=1.5, b=0.75):
        self.docs = [Counter(tokens(t)) for t in texts]; self.k1, self.b = k1, b
        self.len = [sum(d.values()) for d in self.docs]; self.avg = (sum(self.len) / len(self.len)) if self.len else 1
        df = Counter(w for d in self.docs for w in d); n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + .5) / (f + .5)) for w, f in df.items()}
    def scores(self, query):
        q = set(tokens(query))
        return [sum(self.idf[w] * d[w] * (self.k1 + 1) / (d[w] + self.k1 * (1 - self.b + self.b * L / self.avg)) for w in q if w in d)
                for d, L in zip(self.docs, self.len)]

class MiniLM:
    """sentence-transformers/all-MiniLM-L6-v2 (Apache-2.0), mean pooled. Needs torch and transformers."""
    def __init__(self, path="sentence-transformers/all-MiniLM-L6-v2"):
        import torch; from transformers import AutoModel, AutoTokenizer
        self.torch, self.tok, self.model = torch, AutoTokenizer.from_pretrained(path), AutoModel.from_pretrained(path).eval()
    def embed(self, texts):
        with self.torch.no_grad():
            b = self.tok(list(texts), padding=True, truncation=True, max_length=256, return_tensors="pt")
            h = self.model(**b).last_hidden_state; m = b["attention_mask"].unsqueeze(-1)
            v = (h * m).sum(1) / m.sum(1); return self.torch.nn.functional.normalize(v, dim=1).numpy()

class Retriever:
    def __init__(self, chunks, embedder=None):
        self.chunks, self.embedder = chunks, embedder; self.bm25 = BM25([c.text for c in chunks])
        self.vecs = embedder.embed([c.text for c in chunks]) if embedder else None
    def rank(self, query):
        order = lambda s: sorted(range(len(s)), key=lambda i: (-s[i], i))
        lists = [order(self.bm25.scores(query))]
        if self.embedder: lists.append(order(list(self.vecs @ self.embedder.embed([query])[0])))
        fused = Counter()
        for l in lists:
            for r, i in enumerate(l): fused[i] += 1 / (60 + r)
        return [self.chunks[i] for i in order([fused[i] for i in range(len(self.chunks))])]
    def search(self, queries, k, neighbours=0):
        """Best k paragraphs over one or more queries (round robin over the ranked lists), in document order.
        `neighbours` also adds the paragraphs just before and after that many top hits."""
        lists = [self.rank(q) for q in queries]; picked = []
        for r in range(len(self.chunks)):
            for l in lists:
                if l[r] not in picked and len(picked) < k: picked.append(l[r])
        near = {c.num + d for c in picked[:neighbours] for d in (-1, 1)}
        picked += [c for c in self.chunks if c.num in near and c not in picked]
        return sorted(picked, key=lambda c: c.num)
