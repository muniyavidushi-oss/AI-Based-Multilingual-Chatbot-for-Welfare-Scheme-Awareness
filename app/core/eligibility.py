"""Rule-based eligibility engine.

Deliberately NOT an LLM: eligibility answers must be deterministic,
explainable, and impossible to hallucinate. Rules are simplified from the
official criteria; schemes whose final selection is list-based (PM-JAY,
PMAY-G) are returned as "possible" rather than "likely", and the chat layer
always tells the user to verify at a CSC.

Profile fields collected by the 6-question flow:
    age          int
    gender       "male" | "female" | "other"
    occupation   "farmer_land" | "farm_labour" | "vendor" | "gig"
                 | "homemaker" | "other"
    income_band  1 (<10k) | 2 (10-15k) | 3 (15-25k) | 4 (>25k)
    household    set of: "kutcha", "no_lpg", "no_bank",
                 "girl_under_10", "pregnancy"
    tax_or_govt  bool  (anyone in family pays income tax / has a govt job)
"""

from dataclasses import dataclass

LIKELY = "likely"
POSSIBLE = "possible"


@dataclass
class Match:
    scheme_id: str
    confidence: str  # LIKELY | POSSIBLE


def evaluate(profile: dict) -> list[Match]:
    age = int(profile.get("age", 0))
    gender = profile.get("gender", "other")
    occupation = profile.get("occupation", "other")
    income = int(profile.get("income_band", 4))
    household = set(profile.get("household", set()))
    tax = bool(profile.get("tax_or_govt", False))

    likely: list[Match] = []
    possible: list[Match] = []

    def add(scheme_id: str, confidence: str) -> None:
        (likely if confidence == LIKELY else possible).append(
            Match(scheme_id, confidence)
        )

    # PM-KISAN: land-owning farmer families; tax payers / govt employees excluded.
    if occupation == "farmer_land" and not tax:
        add("pm-kisan", LIKELY)

    # PM-JAY: SECC/state-list based -> never more than "possible" from a quiz.
    if income <= 2 and not tax:
        add("pm-jay", POSSIBLE)

    # PMAY-G: kutcha/no house, rural, Awaas+ list based.
    if "kutcha" in household and not tax:
        add("pmay-g", LIKELY if income == 1 else POSSIBLE)

    # Ujjwala: adult woman, household without LPG.
    if gender == "female" and age >= 18 and "no_lpg" in household:
        add("ujjwala", LIKELY if income <= 2 else POSSIBLE)

    # MGNREGA: any rural adult willing to do unskilled work.
    if age >= 18 and not tax:
        if occupation == "farm_labour":
            add("mgnrega", LIKELY)
        elif occupation in ("farmer_land", "homemaker", "other", "gig"):
            add("mgnrega", POSSIBLE)

    # Sukanya Samriddhi: daughter below 10.
    if "girl_under_10" in household:
        add("ssy", LIKELY)

    # Jan Dhan: anyone 10+ without a bank account.
    if "no_bank" in household and age >= 10:
        add("pmjdy", LIKELY)

    # PM-SYM pension: unorganised worker, 18-40, income <= ~15k/month.
    if 18 <= age <= 40 and income <= 2 and not tax:
        if occupation in ("farm_labour", "vendor", "gig", "other"):
            add("pm-sym", LIKELY)
        elif occupation == "homemaker":
            add("pm-sym", POSSIBLE)

    # PMMVY: pregnant woman / infant at home; govt-employed mothers excluded.
    if "pregnancy" in household and not tax:
        add("pmmvy", LIKELY)

    # PM SVANidhi: street vendors.
    if occupation == "vendor":
        add("svanidhi", LIKELY)

    return likely + possible
