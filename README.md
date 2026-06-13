# Scheme Saathi 🇮🇳

**A low-bandwidth, multilingual welfare-scheme assistant for rural India.**
Built for NSS Open Projects 2026 — Track 1, Challenge 1.1 (*AI-Based
Multilingual Chatbot for Welfare Scheme Awareness*).

A user on a ₹500 keypad phone or a shared smartphone can, in their own
language (English / हिन्दी / తెలుగు):

1. answer **6 simple questions** and get a personalised shortlist of schemes
   they may be eligible for,
2. get a **document checklist** they can download or receive as plain SMS,
3. **ask free-form questions** — including code-mixed ones like
   *"मेरा aadhaar खो गया"* — and get answers grounded in the official scheme
   database, with the source URL cited every time.

Works over **WhatsApp (Twilio webhook), plain SMS, and a web demo**, all
driven by one channel-agnostic conversation engine.

---

## Quick start

```bash
pip install -r requirements.txt
python3 -m uvicorn app.main:app --port 8800
# open http://127.0.0.1:8800  ← WhatsApp-style demo UI
```

No API key needed — the core product (eligibility flow, browsing, checklists,
retrieval-grounded Q&A) is fully deterministic.

**Optional Claude layer** for more natural free-form answers:

```bash
cp .env.example .env       # add ANTHROPIC_API_KEY
```

Scripted demo without a server (nice for the video):

```bash
python3 run_demo.py        # Hindi farmer persona
python3 run_demo.py te     # Telugu woman head-of-household persona
```

Tests:

```bash
python3 -m pytest tests/ -q     # 34 tests
```

## How it answers the hard questions in the PS

| PS question | Answer in this build |
|---|---|
| *Lowest-friction channel for a ₹500 keypad phone?* | Numbered-menu protocol that is identical on SMS, WhatsApp, and web. SMS replies are chunked into ≤160-char `(i/n)` segments ([app/channels/sms.py](app/channels/sms.py)). IVR can reuse the same state machine later because every screen is a digit choice. |
| *How do you handle code-mixing?* | Script-based language detection + a retrieval index that carries curated romanized keywords for every scheme in all three languages ([app/core/retrieval.py](app/core/retrieval.py)), plus curated FAQs for high-frequency out-of-DB intents like a lost Aadhaar ([app/core/faq.py](app/core/faq.py)). |
| *How do you keep the model honest?* | Three layers: (1) eligibility is a deterministic rule engine, never an LLM ([app/core/eligibility.py](app/core/eligibility.py)); (2) the optional Claude layer only sees retrieved scheme records and is instructed to refuse beyond them — and the engine appends the official source URL itself ([app/core/llm.py](app/core/llm.py)); (3) if retrieval finds nothing, the bot says "I don't have verified information" and routes the user to a CSC. Results are phrased "high chance / check", never "you are eligible". |
| *Offline fallback when there's no data balance?* | The SMS channel (no data needed), SMS-segmented checklists, and every answer carrying an offline venue (CSC / Gram Panchayat / Anganwadi) and a toll-free helpline. |

## Scheme catalogue (10 high-impact schemes)

PM-KISAN · Ayushman Bharat PM-JAY · PM Awas Yojana-Gramin · Ujjwala 2.0 ·
MGNREGA · Sukanya Samriddhi · PM Jan Dhan · PM-SYM (pension) ·
PM Matru Vandana · PM SVANidhi — each with summary, benefit, exclusions,
documents, application steps, helpline, and official URL in en/hi/te:
[app/data/schemes.json](app/data/schemes.json). Adding a state scheme is a
pure data change.

## Architecture

```
WhatsApp ─┐                       ┌─ i18n: script detect, 3-lang strings
SMS ──────┼─ FastAPI ─ ChatEngine ┼─ eligibility: 6-Q rule engine
Web UI ───┘   (app/main.py)       ├─ retrieval: multilingual tf-idf + stopwords
                                  ├─ faq: curated official answers
                                  ├─ checklist: downloadable / SMS-chunked
                                  └─ llm (optional): Claude, RAG-grounded,
                                     citations enforced, graceful fallback
```

- **Sessions** are 6 categorical answers + a state string, in-memory with TTL —
  no PII, no Aadhaar numbers ([app/sessions.py](app/sessions.py)).
- **Low bandwidth by contract:** a test asserts every reply in a full flow is
  under 1.5 KB; a complete discovery session measures ~3 KB.
- **Claude integration** (when enabled): `claude-opus-4-8` (configurable to
  `claude-haiku-4-5` for lowest cost), adaptive thinking with `effort: low`,
  prompt-cached system prompt, `refusal` stop-reason handled, any API failure
  falls back to the deterministic answer.

## Connecting WhatsApp (Twilio Sandbox)

1. Run the server publicly (Render/HF Spaces free tier, or `ngrok http 8800`).
2. In Twilio Console → Messaging → WhatsApp Sandbox, set
   *"When a message comes in"* to `POST https://<your-host>/webhook/whatsapp`.
3. Join the sandbox from any phone and say `hi`. SMS works the same way via
   `/webhook/sms` on a Twilio number.

## Deliverables map (per the PS)

| Required deliverable | Location |
|---|---|
| Functional chatbot prototype | this repo — `uvicorn app.main:app` + web UI / webhooks |
| User-flow diagram, 3 personas | [docs/user-flows.md](docs/user-flows.md) |
| Pilot test report (10–15 users) | protocol, quiz, consent & report template: [docs/pilot-test-kit.md](docs/pilot-test-kit.md) |
| 2-page impact projection | [docs/impact-projection.md](docs/impact-projection.md) |

## Project structure

```
app/
  main.py            FastAPI: /chat, webhooks, checklist download, health
  sessions.py        in-memory session store (TTL, no PII)
  config.py          env settings (+ tiny .env loader)
  data/schemes.json  the trilingual scheme knowledge base (single source of truth)
  core/
    engine.py        conversation state machine (channel-agnostic)
    eligibility.py   deterministic rule engine (6-question profile)
    retrieval.py     multilingual keyword index with honesty threshold
    faq.py           curated official answers (Aadhaar lost, what is a CSC)
    checklist.py     checklist builder + SMS segmentation
    llm.py           optional Claude RAG layer
    i18n.py          language detection + all UI strings (en/hi/te)
  channels/          Twilio WhatsApp & SMS adapters (TwiML)
web/index.html       WhatsApp-style demo UI with per-message byte counter
tests/               34 tests: personas, flows, code-mixing, chunking, HTTP
docs/                user flows, impact projection, pilot kit
run_demo.py          scripted demo conversations (hi / te)
```
