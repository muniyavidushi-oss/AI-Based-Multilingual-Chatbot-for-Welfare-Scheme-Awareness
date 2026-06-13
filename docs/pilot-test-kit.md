# Pilot Test Kit — 10–15 Real Users

*Everything needed to run and report the pilot the PS requires
("pilot test report with 10–15 real users from any nearby village or community").*

## A. Protocol

**Where:** one village / urban basti / college campus-adjacent community.
**Who:** 10–15 adults across the three personas — at least 4 farmers or farm
labourers, 3 gig/informal workers, 4 women (include at least 2 participants
aged 45+ and 2 who have never used WhatsApp).
**Channel split:** ~8 WhatsApp (their own phone if possible), ~4 SMS-only,
~3 facilitated web demo.

**Session script (15 min/participant):**

1. Consent (read Section D aloud; verbal consent recorded on the form).
2. Task 1 — *Discovery:* "Find out which government schemes you might get."
   Facilitator does not touch the phone. Note: completed without help? time
   taken? where they hesitated.
3. Task 2 — *Documents:* "Find out what papers you need for one scheme."
4. Task 3 — *Free question:* "Ask it anything you want to know."
5. Comprehension quiz (Section B), then 3 perception questions (Section C).

**Log per participant (the report table):**

| # | Persona | Channel | Lang | Flow completed? | Time (min) | Quiz /5 | Helped? (0-2 nudges) | Notes |
|---|---------|---------|------|-----------------|-----------|---------|----------------------|-------|

## B. Comprehension quiz (ask verbally, in their language)

Score 1 point each; ≥70% average across participants = PS success metric.

1. Which scheme did the bot say you have the best chance for?
2. How much money / what benefit does that scheme give?
3. Name two documents you would need.
4. Where do you go (or whom do you call) to apply?
5. Did the bot say you are *definitely* eligible, or that you should *verify*?
   (Correct answer: verify — tests that the honesty framing landed.)

## C. Perception questions (1–5 scale)

1. Was the language easy to understand?
2. Would you use this again on your own?
3. Would you tell a neighbour about it?

## D. Consent text (read aloud)

> "We are students testing a free helper that gives information about
> government schemes. We will note how you use it and ask 8 short questions.
> We do not collect your name, Aadhaar number, or phone number in the system.
> You can stop at any time. May we begin?"

## E. Measuring the PS success metrics

| PS metric | How to measure with this kit |
|---|---|
| ≥80% complete the eligibility flow without dropping off | Column "Flow completed?" ÷ participants |
| ≥70% comprehension score | Mean of Section B scores |
| <3s median response on 2G/3G | Run `scripts` step below during the pilot on a throttled connection |

**2G latency check:** on the server box run
`python3 -m uvicorn app.main:app`, then from a phone on 2G (or Chrome DevTools
"Slow 3G" against the deployed URL) send 20 messages and record
`payload_bytes` and round-trip time from the web UI status bar. The
deterministic engine responds in single-digit milliseconds server-side, so
measured latency ≈ network RTT; payloads ≤1.5 KB keep 2G round trips ~1-2s.

## F. Report template

```
PILOT REPORT — Scheme Saathi
Date / place / facilitators:
Participants: N = __ (farmers __, gig __, women __, 45+ __)

1. Completion: __/__ finished the 6-question flow unaided (__%)
2. Comprehension: mean quiz score __/5 (__%)
3. Latency: median response __ s on (2G/3G/throttled)
4. Schemes surfaced: top 3 = ____, ____, ____
5. Follow-through intent: __ participants said they will visit a CSC
6. Top 3 usability problems observed:
   a. ____  b. ____  c. ____
7. Language fixes needed (exact strings): ____
8. Quotes: "____"
```
