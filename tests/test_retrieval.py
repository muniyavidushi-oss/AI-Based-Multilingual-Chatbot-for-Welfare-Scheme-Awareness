"""Retrieval must handle Hindi, Telugu, English, romanized and code-mixed
queries, and must return nothing (-> honest fallback) for unknown topics."""

import pytest

from app.core.retrieval import SchemeIndex


@pytest.fixture(scope="module")
def index():
    return SchemeIndex()


def top_id(index, query):
    hits = index.hits(query)
    return hits[0]["id"] if hits else None


def test_english_query(index):
    assert top_id(index, "money for farmers") == "pm-kisan"


def test_hindi_query(index):
    assert top_id(index, "किसान को पैसा कैसे मिलेगा") == "pm-kisan"


def test_romanized_hindi_query(index):
    assert top_id(index, "kisan paisa kab aayega") == "pm-kisan"


def test_telugu_query(index):
    assert top_id(index, "రైతు డబ్బు ఎలా వస్తుంది") == "pm-kisan"


def test_code_mixed_query(index):
    # Devanagari + Latin in one message — the PS's own example shape.
    hits = index.hits("मुझे hospital में free इलाज चाहिए")
    assert hits and hits[0]["id"] == "pm-jay"


def test_pension_query(index):
    assert top_id(index, "pension scheme for driver") == "pm-sym"


def test_housing_query_telugu(index):
    assert top_id(index, "ఇల్లు కట్టుకోవడానికి సాయం") == "pmay-g"


def test_unknown_topic_returns_nothing(index):
    assert index.hits("zzqx unrelated cricket score today") == []


def test_gas_query(index):
    assert top_id(index, "gas cylinder connection chahiye") == "ujjwala"
