"""End-to-end conversation flows through the state machine (no server)."""

import pytest

from app.core.engine import ChatEngine
from app.sessions import Session


@pytest.fixture(scope="module")
def engine():
    return ChatEngine()


def new_session():
    return Session(id="test")


def test_full_eligibility_flow_in_hindi(engine):
    s = new_session()
    assert "1. English" in engine.handle(s, "hi")        # language prompt
    engine.handle(s, "2")                                 # choose Hindi -> menu
    assert s.lang == "hi"
    reply = engine.handle(s, "1")                         # start eligibility
    assert "1/6" in reply
    engine.handle(s, "45")                                # age
    engine.handle(s, "1")                                 # male
    engine.handle(s, "1")                                 # farmer with land
    engine.handle(s, "1")                                 # income < 10k
    engine.handle(s, "1")                                 # kutcha house
    results = engine.handle(s, "2")                       # no tax
    assert s.state == "results"
    assert "पीएम-किसान" in results
    assert "आवास" in results

    detail = engine.handle(s, "1")                        # open first scheme
    assert s.state == "detail"
    assert "₹6,000" in detail

    docs = engine.handle(s, "1")                          # checklist
    assert "आधार कार्ड" in docs
    apply_info = engine.handle(s, "2")                    # how to apply
    assert "pmkisan.gov.in" in apply_info


def test_indic_first_message_skips_language_menu(engine):
    s = new_session()
    reply = engine.handle(s, "నమస్తే")
    assert s.lang == "te"
    assert "పథకాలు" in reply  # Telugu main menu directly


def test_zero_returns_to_menu_from_anywhere(engine):
    s = new_session()
    engine.handle(s, "hi")
    engine.handle(s, "1")     # English
    engine.handle(s, "1")     # eligibility Q1
    reply = engine.handle(s, "0")
    assert s.state == "menu"
    assert "Find schemes" in reply


def test_browse_then_detail(engine):
    s = new_session()
    engine.handle(s, "hi")
    engine.handle(s, "1")             # English
    listing = engine.handle(s, "2")   # browse
    assert "PM-KISAN" in listing
    detail = engine.handle(s, listing.splitlines()[2].split(".")[0])  # pick first item
    assert s.state == "detail"
    assert "📋" in detail


def test_question_mode_grounded_answer(engine):
    s = new_session()
    engine.handle(s, "hi")
    engine.handle(s, "1")             # English
    engine.handle(s, "3")             # ask
    reply = engine.handle(s, "how do farmers get money?")
    assert "PM-KISAN" in reply
    assert "pmkisan.gov.in" in reply  # citation always present


def test_question_mode_honest_fallback(engine):
    s = new_session()
    engine.handle(s, "hi")
    engine.handle(s, "1")
    engine.handle(s, "3")
    reply = engine.handle(s, "what is the cricket score zzqx")
    assert "CSC" in reply  # honest "I don't know" + offline pointer


def test_code_mixed_aadhaar_faq(engine):
    s = new_session()
    reply = engine.handle(s, "मेरा aadhaar खो गया")
    # Devanagari flips the session to Hindi and the curated FAQ answers it.
    assert s.lang == "hi"
    s.state = "ask"
    reply = engine.handle(s, "मेरा aadhaar खो गया")
    assert "1947" in reply
    assert "uidai.gov.in" in reply


def test_free_text_at_menu_is_treated_as_question(engine):
    s = new_session()
    engine.handle(s, "hi")
    engine.handle(s, "1")             # English -> menu
    reply = engine.handle(s, "gas cylinder kaise milega")
    assert "Ujjwala" in reply or "उज्ज्वला" in reply


def test_replies_stay_small_for_2g(engine):
    """Every reply in a full flow must stay under 1.5 KB (2G-friendly)."""
    s = new_session()
    for msg in ["hi", "1", "1", "45", "1", "1", "1", "1", "2", "1", "1", "2"]:
        reply = engine.handle(s, msg)
        assert len(reply.encode("utf-8")) < 1500, f"oversized reply for {msg!r}"
