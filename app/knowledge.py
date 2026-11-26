"""Small file-based retrieval for the offline learning demo."""

from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class LocalReference:
    title: str
    slug: str
    text: str

    @property
    def citation(self) -> str:
        return f"docs/local-architecture-notes.md#{self.slug}"


_NOTES_PATH = Path(__file__).resolve().parent.parent / "docs" / "local-architecture-notes.md"
_STOP_WORDS = {
    "a", "about", "after", "an", "and", "are", "as", "at", "be", "before", "by",
    "can", "for", "from", "has", "in", "is", "it", "its", "keep", "later", "of",
    "on", "or", "such", "that", "the", "their", "this", "to", "use", "with",
}


def _terms(value: str) -> set[str]:
    return {
        term
        for term in re.findall(r"[a-z0-9]+", value.lower())
        if len(term) > 2 and term not in _STOP_WORDS
    }


def _load_references() -> list[LocalReference]:
    text = _NOTES_PATH.read_text(encoding="utf-8")
    references: list[LocalReference] = []
    title: str | None = None
    body: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            if title is not None:
                slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
                references.append(LocalReference(title, slug, " ".join(body).strip()))
            title = line[3:].strip()
            body = []
        elif title is not None and line.strip():
            body.append(line.strip())
    if title is not None:
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
        references.append(LocalReference(title, slug, " ".join(body).strip()))
    return references


def retrieve_local_references(query: str, limit: int = 2) -> list[LocalReference]:
    """Return the locally authored note sections with the most matching words."""
    query_terms = _terms(query)
    ranked = [
        (len(query_terms & _terms(f"{reference.title} {reference.text}")), index, reference)
        for index, reference in enumerate(_load_references())
    ]
    ranked.sort(key=lambda item: (-item[0], item[1]))
    matches = [reference for score, _, reference in ranked if score > 0][:limit]
    return matches or _load_references()[:1]
