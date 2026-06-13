"""Checklist generation, SMS chunking, and the HTTP surface."""

import pytest
from fastapi.testclient import TestClient

from app.core.checklist import chunk_for_sms
from app.main import app

client = TestClient(app)


# ----------------------------- SMS chunking ----------------------------- #

def test_chunks_fit_sms_limit():
    text = "word " * 200
    parts = chunk_for_sms(text)
    assert len(parts) > 1
    for p in parts:
        assert len(p) <= 160


def test_chunks_are_numbered_and_lossless():
    text = "alpha beta gamma " * 40
    parts = chunk_for_sms(text)
    assert parts[0].startswith("(1/")
    joined = " ".join(p.split(") ", 1)[1] for p in parts)
    assert joined.split() == text.split()


def test_short_text_is_single_unprefixed_message():
    parts = chunk_for_sms("short message")
    assert parts == ["short message"]


# ----------------------------- HTTP surface ----------------------------- #

def test_healthz():
    data = client.get("/healthz").json()
    assert data["status"] == "ok"
    assert data["schemes"] == 10
    assert data["languages"] == ["en", "hi", "te"]


def test_chat_endpoint_round_trip():
    r = client.post("/chat", json={"session_id": "t1", "message": "hi"})
    assert r.status_code == 200
    body = r.json()
    assert "English" in body["reply"]
    assert body["payload_bytes"] == len(body["reply"].encode("utf-8"))

    r2 = client.post("/chat", json={"session_id": "t1", "message": "3"})
    assert r2.json()["lang"] == "te"  # picked Telugu


def test_whatsapp_webhook_returns_twiml():
    r = client.post(
        "/webhook/whatsapp",
        data={"From": "whatsapp:+919999999999", "Body": "hi"},
    )
    assert r.status_code == 200
    assert r.text.startswith('<?xml version="1.0"')
    assert "<Message>" in r.text


def test_sms_webhook_chunks_long_replies():
    # Walk an SMS user to a checklist; reply must be valid multi-part TwiML.
    phone = {"From": "+918888888888"}
    for body in ["hi", "2", "2", "1"]:  # lang prompt -> hindi -> browse -> first scheme
        r = client.post("/webhook/sms", data={**phone, "Body": body})
        assert r.status_code == 200
    r = client.post("/webhook/sms", data={**phone, "Body": "1"})  # docs checklist
    assert r.text.count("<Message>") >= 1


def test_checklist_download_in_each_language():
    for lang, marker in [("en", "Aadhaar"), ("hi", "आधार"), ("te", "ఆధార్")]:
        r = client.get(f"/checklist/pm-kisan.txt?lang={lang}")
        assert r.status_code == 200
        assert marker in r.text
        assert "pmkisan.gov.in" in r.text


def test_checklist_unknown_scheme_404():
    assert client.get("/checklist/not-a-scheme.txt").status_code == 404


def test_sms_preview_endpoint():
    data = client.get("/checklist/pm-kisan/sms?lang=hi").json()
    assert data["count"] >= 1
    assert all(len(seg) <= 160 for seg in data["segments"])
