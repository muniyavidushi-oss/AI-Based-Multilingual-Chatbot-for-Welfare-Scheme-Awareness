"""Lightweight multilingual retrieval over the scheme database.

A tf-idf style keyword index, not embeddings, on purpose:
  * zero heavy dependencies -> runs on a free-tier server,
  * fully deterministic -> auditable, no surprise matches,
  * curated romanized keywords in schemes.json handle code-mixed queries
    ("मेरा aadhaar खो गया", "kisan paisa", "రైతు డబ్బు") without a
    transliteration model.

The same index powers (a) the deterministic answer path and (b) context
selection for the optional Claude RAG layer. Answers are only ever produced
from schemes this index returns — if nothing clears the threshold, the bot
says "I don't know" instead of guessing.
"""

import json
import math
from pathlib import Path

from .i18n import normalize

_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "schemes.json"

# A query token must share a prefix at least this long with an indexed token
# to count as a fuzzy match ("kisaan" ~ "kisan", "pensions" ~ "pension").
_MIN_PREFIX = 4

# Minimum score for a scheme to be considered a real hit. Below this the
# caller must show the honest "I don't know" fallback.
SCORE_THRESHOLD = 1.0

# Function words in English, romanized Hindi, Devanagari, and Telugu.
# Without this, "how do I get..." matches scheme prose instead of intent.
_STOPWORDS = {
    # English
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "do", "does",
    "did", "how", "what", "when", "where", "which", "who", "why", "will",
    "would", "can", "could", "should", "i", "me", "my", "we", "our", "you",
    "your", "it", "its", "to", "for", "of", "in", "on", "at", "from", "with",
    "and", "or", "not", "no", "yes", "get", "want", "need", "please",
    # Romanized Hindi
    "hai", "hain", "ho", "kya", "kab", "kaise", "kaun", "kahan", "mera",
    "meri", "mere", "mujhe", "main", "mein", "ka", "ki", "ke", "ko", "se",
    "par", "aur", "bhi", "nahi", "haan", "chahiye", "milega", "milegi",
    "kitna", "kitne", "hua", "gaya", "gayi",
    # Devanagari
    "है", "हैं", "हो", "क्या", "कब", "कैसे", "कौन", "कहाँ", "मेरा", "मेरी",
    "मेरे", "मुझे", "मैं", "में", "का", "की", "के", "को", "से", "पर", "और",
    "भी", "नहीं", "हाँ", "चाहिए", "मिलेगा", "मिलेगी", "कितना", "हुआ", "गया", "गयी",
    # Telugu
    "ఎలా", "ఎప్పుడు", "ఏమిటి", "ఎక్కడ", "ఎవరు", "నా", "నాకు", "నేను", "మా",
    "మీ", "లో", "కి", "కు", "మరియు", "కావాలి", "వస్తుంది", "ఎంత", "ఉంది",
}


def _expand(tokens: set[str]) -> set[str]:
    """Add de-pluralized variants of ASCII tokens (farmers -> farmer)."""
    extra = {
        t[:-1]
        for t in tokens
        if len(t) > 3 and t.isascii() and t.endswith("s") and not t.endswith("ss")
    }
    return tokens | extra


def load_db() -> dict:
    with open(_DATA_PATH, encoding="utf-8") as f:
        return json.load(f)


class SchemeIndex:
    def __init__(self, db: dict | None = None):
        self.db = db or load_db()
        self.schemes: list[dict] = self.db["schemes"]
        self.by_id = {s["id"]: s for s in self.schemes}
        self._doc_tokens: list[set[str]] = []
        self._df: dict[str, int] = {}
        for scheme in self.schemes:
            tokens = self._tokens_for(scheme)
            self._doc_tokens.append(tokens)
            for tok in tokens:
                self._df[tok] = self._df.get(tok, 0) + 1

    @staticmethod
    def _tokens_for(scheme: dict) -> set[str]:
        parts: list[str] = list(scheme.get("keywords", []))
        for field in ("name", "summary", "benefit", "how_to_apply"):
            parts.extend(scheme[field].values())
        for doc in scheme.get("documents", []):
            parts.extend(doc.values())
        tokens: set[str] = set()
        for part in parts:
            tokens.update(normalize(part))
        return _expand(tokens)

    def _idf(self, token: str) -> float:
        df = self._df.get(token, 0)
        return math.log(1.0 + len(self.schemes) / (1.0 + df))

    def search(self, query: str, top_k: int = 3) -> list[tuple[dict, float]]:
        raw = [t for t in normalize(query) if len(t) > 1 and t not in _STOPWORDS]
        q_tokens = sorted(_expand(set(raw)))
        if not q_tokens:
            return []
        scores = [0.0] * len(self.schemes)
        for q in q_tokens:
            exact = [i for i, toks in enumerate(self._doc_tokens) if q in toks]
            if exact:
                w = self._idf(q)
                for i in exact:
                    scores[i] += w
                continue
            # Fuzzy prefix match for spelling variants of longer words.
            if len(q) >= _MIN_PREFIX:
                for i, toks in enumerate(self._doc_tokens):
                    hit = any(
                        len(t) >= _MIN_PREFIX
                        and (t.startswith(q[:_MIN_PREFIX]) and q.startswith(t[:_MIN_PREFIX]))
                        for t in toks
                    )
                    if hit:
                        scores[i] += 0.5
        ranked = sorted(
            ((self.schemes[i], s) for i, s in enumerate(scores) if s > 0),
            key=lambda x: x[1],
            reverse=True,
        )
        return ranked[:top_k]

    def hits(self, query: str, top_k: int = 3) -> list[dict]:
        """Schemes clearing the confidence threshold, best first."""
        return [s for s, score in self.search(query, top_k) if score >= SCORE_THRESHOLD]
