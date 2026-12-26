"""Lightweight bilingual retrieval for the churn knowledge base."""

from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"


def load_documents() -> list[dict]:
    """Load Markdown files and split them into section-based chunks."""
    documents = []

    for path in sorted(DOCS_DIR.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        sections = content.split("\n## ")

        for index, section in enumerate(sections):
            text = section.strip()
            if text:
                documents.append({
                    "source": path.name,
                    "chunk_id": index,
                    "text": text,
                })

    return documents


def retrieve(query: str, top_k: int = 2) -> list[dict]:
    """Return the most relevant document chunks for an English or Arabic query."""
    if not query.strip():
        return []

    documents = load_documents()
    if not documents:
        return []

    texts = [doc["text"] for doc in documents]

    vectorizer = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(2, 5),
        lowercase=True,
    )

    matrix = vectorizer.fit_transform(texts + [query])
    scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()

    ranked_indices = scores.argsort()[::-1][:top_k]

    results = []
    for index in ranked_indices:
        if scores[index] > 0:
            results.append({
                **documents[index],
                "score": round(float(scores[index]), 4),
            })

    return results


def extractive_answer(query: str, documents: list[dict]) -> str | None:
    """Return grounded knowledge directly from the most relevant section."""
    if not documents:
        return None

    best = documents[0]["text"]

    lines = [
        line.strip()
        for line in best.splitlines()[1:]
            if line.strip() and not line.strip().startswith("#")
           ]
    if not lines:
        return None

    content = " ".join(lines)

    if len(content) < 20:
        return None

    return content
