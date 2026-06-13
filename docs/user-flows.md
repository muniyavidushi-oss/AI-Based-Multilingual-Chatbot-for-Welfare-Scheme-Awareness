# User Flows — Three Personas

Deliverable for NSS Open Projects 2026, Challenge 1.1 ("user-flow diagram
covering at least 3 personas"). All three personas use the same numbered-menu
protocol, so the flows below are real transcripts of the shipped engine, not
aspirational mockups.

---

## Persona 1 — Ramesh, 45 · small farmer (Telugu, WhatsApp)

Owns 2 acres, lives in a kutcha house, household income < ₹10,000/month.
Has WhatsApp on a shared family smartphone with patchy 2G.

```mermaid
flowchart TD
    A["sends 'నమస్తే'"] --> B["script detected → Telugu menu\n(no language menu needed)"]
    B --> C["1 — find schemes for me"]
    C --> D["Q1 age: 45 → Q2 gender: 1\n→ Q3 work: 1 farmer (own land)\n→ Q4 income: 1 (<₹10k)\n→ Q5 household: 1 kutcha house\n→ Q6 tax/govt job: 2 no"]
    D --> E["RESULTS\n✅ PM-KISAN (high chance)\n✅ PM Awas Yojana-G (high chance)\n🔍 PM-JAY (check)\n🔍 MGNREGA (check)"]
    E --> F["1 — PM-KISAN detail\n₹6,000/yr, exclusions shown"]
    F --> G["1 — document checklist\nAadhaar, pattadar passbook,\nbank passbook, mobile"]
    G --> H["carries checklist to CSC\nhelpline 155261 if stuck"]
```

Outcome: Ramesh discovers two high-value entitlements (₹6,000/yr + ₹1.2 lakh
housing) in **8 messages, ~2.7 KB of data**.

## Persona 2 — Arif, 28 · delivery rider (romanized Hindi, SMS — no data pack)

Gig worker earning ~₹12,000/month, no bank account, keypad phone.
Interacts purely over SMS; replies arrive as numbered segments.

```mermaid
flowchart TD
    A["SMS: 'hi'"] --> B["language menu → replies 2 (हिन्दी)"]
    B --> C["1 — find schemes for me"]
    C --> D["age 28 → male → work: 4 gig\n→ income: 2 (₹10-15k)\n→ household: 3 no bank account\n→ tax: 2 no"]
    D --> E["RESULTS\n✅ PM-SYM pension (high chance)\n✅ Jan Dhan account (high chance)\n🔍 PM-JAY (check)\n🔍 MGNREGA (check)"]
    E --> F["2 — Jan Dhan detail"]
    F --> G["1 — checklist arrives as\n(1/3)(2/3)(3/3) SMS segments"]
    G --> H["opens zero-balance account →\nbecomes payment rail for\nevery other scheme (DBT)"]
```

Key design point: the Jan Dhan account is sequenced first because **every
other benefit is paid through it** — the bot surfaces the enabling scheme,
not just the headline ones.

## Persona 3 — Lakshmi, 32 · woman head-of-household (Hindi, WhatsApp)

Homemaker; pregnant with her second child, daughter aged 6, cooks on
firewood, husband is a seasonal migrant. Asks questions in her own words.

```mermaid
flowchart TD
    A["sends 'गैस कनेक्शन कैसे मिलेगा?'\n(free text, not a menu number)"] --> B["treated as question →\nUjjwala 2.0 answer with\nsource pmuy.gov.in"]
    B --> C["0 — menu → 1 eligibility flow"]
    C --> D["age 32 → female → homemaker\n→ income: 1 → household: 2,4,5\n(no LPG + daughter<10 + pregnant)\n→ tax: 2"]
    D --> E["RESULTS\n✅ Ujjwala (free LPG)\n✅ Sukanya Samriddhi (daughter)\n✅ Matru Vandana (₹5,000 maternity)\n🔍 PM-JAY 🔍 MGNREGA"]
    E --> F["3 — PMMVY detail →\nregister at Anganwadi/ASHA"]
    F --> G["later asks 'मेरा aadhaar खो गया'\n→ curated FAQ: 1947 helpline,\nmyaadhaar.uidai.gov.in"]
```

Outcome: three women-centric entitlements surfaced from one 6-question pass,
plus a blocking problem (lost Aadhaar) resolved with the official remedy.

---

## Conversation protocol (all personas)

```mermaid
stateDiagram-v2
    [*] --> lang
    lang --> menu: 1/2/3 or Indic script detected
    menu --> elig: 1
    menu --> browse: 2
    menu --> ask: 3
    menu --> lang: 4
    elig --> results: 6 answers
    results --> detail: pick number
    browse --> detail: pick number
    detail --> detail: 1 docs / 2 apply
    detail --> results: 9
    ask --> ask: free text (FAQ → retrieval → honest fallback)
    results --> menu: 0
    detail --> menu: 0
    ask --> menu: 0
```

Design rules the flows obey:

1. **Every screen is answerable with one keypad digit.** Free text is always
   allowed but never required (except the Q&A mode the user opts into).
2. **`0` always rescues.** No dead ends; invalid input re-prompts in-language.
3. **Replies stay under ~1.5 KB** (test-enforced) so a full session fits in
   well under 50 KB — usable on 2G and cheap on metered data.
4. **The bot never asserts eligibility** — results are "high chance / check",
   and every detail screen names the excluded groups and the offline
   verification path (CSC / Gram Panchayat).
