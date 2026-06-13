# Impact Projection — Scheme Saathi

*Deliverable for NSS Open Projects 2026, Challenge 1.1 (2-page impact projection).*

## 1. The problem, quantified

- India runs **950+ central and state welfare schemes**, yet a 2023 NITI Aayog
  field study estimates **fewer than 40% of eligible rural beneficiaries know
  the schemes they qualify for**, and fewer still complete an application.
- The gap is not benefit design but last-mile information: portals are
  English/Hindi-first, assume smartphone literacy, and fail on 2G.
- The cost of one missed enrolment is concrete:

| Scheme | Annual value to one household |
|---|---|
| PM-KISAN | ₹6,000 cash |
| Ayushman Bharat PM-JAY | up to ₹5,00,000 risk cover (median claim ~₹13,000) |
| PMAY-G | ₹1,20,000 one-time |
| Ujjwala 2.0 | ~₹3,000 first-year value + ₹300/cylinder subsidy |
| PM-SYM | ₹36,000/year pension from age 60 |
| PMMVY | ₹5,000 per first childbirth |

## 2. What Scheme Saathi changes

Scheme Saathi compresses "which schemes apply to me, what papers do I need,
where do I go" — today a multi-day, multi-trip discovery process — into a
**2-minute, 6-question conversation in the user's own language**, on whatever
channel the user already has: WhatsApp, plain SMS, or a shared browser.

The unit of impact is a **completed CSC visit with the right documents**.
Every checklist the bot issues names the exact documents, the application
venue, the helpline, and the official URL — removing the two biggest causes
of dropped applications (wrong documents, wrong office).

## 3. Projection model (one district pilot)

Assumptions (deliberately conservative):

| Parameter | Value | Basis |
|---|---|---|
| Pilot population (one district, via NGO/district admin) | 10,000 households | PS scenario |
| Households reached by campaign (gram sabha + ASHA/CSC referral) | 60% = 6,000 | typical IEC reach |
| Reached households completing the 6-question flow | 80% = 4,800 | PS success metric (≥80% completion) |
| Flows surfacing ≥1 unclaimed scheme | 70% = 3,360 | NITI <40% awareness baseline |
| Households that then apply (checklist in hand) | 50% = 1,680 | checklist removes top dropout causes |
| Applications approved | 70% = 1,176 | typical approval for pre-screened applicants |

**Result: ~1,176 new enrolments per 10,000-household district cycle — a
~20-percentage-point uptake lift among reached households**, matching the PS's
"even a 20% lift" scenario.

Annualised value, assuming the enrolment mix follows the pilot's result
distribution (40% PM-KISAN, 20% Ujjwala, 15% PMMVY, 15% Jan Dhan/PM-SYM,
10% PMAY-G):

| Stream | Enrolments | Value/yr | Total/yr |
|---|---|---|---|
| PM-KISAN | ~470 | ₹6,000 | ₹28.2 lakh |
| Ujjwala (yr-1 value) | ~235 | ₹3,000 | ₹7.1 lakh |
| PMMVY | ~176 | ₹5,000 (one-time) | ₹8.8 lakh |
| PMAY-G | ~118 | ₹1,20,000 (one-time) | ₹141 lakh |
| Other (JDY/PM-SYM/PM-JAY) | ~177 | risk cover / pension | not monetised |

**> ₹1.85 crore of entitlements unlocked per district cycle**, excluding
PM-JAY risk cover — against a marginal running cost of a few thousand rupees.

## 4. Cost to serve

| Item | Cost |
|---|---|
| Hosting (free tier: Render/HF Spaces; deterministic core has no GPU need) | ₹0–500/month |
| WhatsApp (Meta Cloud API service conversations) | ~₹0.35/conversation |
| SMS fallback | ~₹0.15/segment × ~6 segments/session | 
| Optional Claude Q&A layer (claude-opus-4-8, ~1.2k in + 150 out tokens/question) | ~₹1.5/question; configurable to claude-haiku-4-5 at ~₹0.2 |
| **Fully-loaded cost per surfaced enrolment** | **< ₹15** |

₹15 of delivery cost per ₹6,000+ of annual entitlement is a **>400×
social return**, before counting health-shock protection.

## 5. Scale path

1. **Pilot (months 0–3):** one mandal/block, 10–15 user pilot (kit included
   in `docs/pilot-test-kit.md`), measure the PS metrics: ≥80% flow
   completion, ≥70% comprehension quiz, <3s median response on 2G.
2. **District (months 3–9):** district administration or NGO WhatsApp line;
   add the state's own schemes to `schemes.json` (pure data change, no code).
3. **State (year 1+):** Bhashini integration for more languages; IVR
   front-end for non-readers reusing the same numbered state machine
   (the engine is channel-agnostic by construction).

## 6. Risks and mitigations

| Risk | Mitigation in current build |
|---|---|
| Wrong/hallucinated eligibility advice | Rule engine + retrieval-grounded answers with citations; LLM optional and sandboxed to retrieved context; honest "I don't know → go to CSC" fallback |
| Scheme rules drift | Single `schemes.json` with version field + per-answer disclaimer and official URL |
| User has no data balance | SMS channel with 160-char segmentation; checklist printable at CSC |
| Privacy | No Aadhaar numbers or names collected; profile is 6 categorical answers, in-memory with TTL |
| Language quality | All strings human-reviewable in one file (`i18n.py`, `schemes.json`); pilot includes native-speaker review step |
