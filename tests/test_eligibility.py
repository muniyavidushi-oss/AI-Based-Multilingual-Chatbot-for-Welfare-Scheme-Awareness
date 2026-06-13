"""Eligibility rules tested against the three personas required by the PS:
farmer, gig worker, woman head-of-household."""

from app.core.eligibility import LIKELY, evaluate


def ids(matches):
    return [m.scheme_id for m in matches]


def conf(matches, scheme_id):
    return next(m.confidence for m in matches if m.scheme_id == scheme_id)


def test_farmer_persona():
    """Ramesh, 45, owns 2 acres, kutcha house, no tax."""
    matches = evaluate(
        {
            "age": 45,
            "gender": "male",
            "occupation": "farmer_land",
            "income_band": 1,
            "household": {"kutcha"},
            "tax_or_govt": False,
        }
    )
    found = ids(matches)
    assert "pm-kisan" in found and conf(matches, "pm-kisan") == LIKELY
    assert "pmay-g" in found and conf(matches, "pmay-g") == LIKELY
    assert "pm-jay" in found  # possible (list-based)
    assert "mgnrega" in found
    # Exclusions: no girl child, not pregnant, not a vendor, over 40.
    assert "ssy" not in found
    assert "pmmvy" not in found
    assert "svanidhi" not in found
    assert "pm-sym" not in found


def test_gig_worker_persona():
    """Arif, 28, delivery rider, income ~12k/month, no bank account."""
    matches = evaluate(
        {
            "age": 28,
            "gender": "male",
            "occupation": "gig",
            "income_band": 2,
            "household": {"no_bank"},
            "tax_or_govt": False,
        }
    )
    found = ids(matches)
    assert "pm-sym" in found and conf(matches, "pm-sym") == LIKELY
    assert "pmjdy" in found and conf(matches, "pmjdy") == LIKELY
    assert "pm-jay" in found
    assert "pm-kisan" not in found
    assert "ujjwala" not in found  # male applicant


def test_woman_head_of_household_persona():
    """Lakshmi, 32, homemaker, no LPG, daughter aged 6, pregnant sister-in-law n/a;
    she herself is pregnant with second child."""
    matches = evaluate(
        {
            "age": 32,
            "gender": "female",
            "occupation": "homemaker",
            "income_band": 1,
            "household": {"no_lpg", "girl_under_10", "pregnancy"},
            "tax_or_govt": False,
        }
    )
    found = ids(matches)
    assert "ujjwala" in found and conf(matches, "ujjwala") == LIKELY
    assert "ssy" in found and conf(matches, "ssy") == LIKELY
    assert "pmmvy" in found and conf(matches, "pmmvy") == LIKELY
    assert "pm-jay" in found
    assert "pm-kisan" not in found
    assert "svanidhi" not in found


def test_tax_payer_is_excluded_from_means_tested_schemes():
    matches = evaluate(
        {
            "age": 45,
            "gender": "male",
            "occupation": "farmer_land",
            "income_band": 1,
            "household": {"kutcha"},
            "tax_or_govt": True,
        }
    )
    found = ids(matches)
    assert "pm-kisan" not in found
    assert "pmay-g" not in found
    assert "pm-jay" not in found
    assert "mgnrega" not in found


def test_street_vendor_gets_svanidhi():
    matches = evaluate(
        {
            "age": 35,
            "gender": "female",
            "occupation": "vendor",
            "income_band": 2,
            "household": set(),
            "tax_or_govt": False,
        }
    )
    found = ids(matches)
    assert "svanidhi" in found and conf(matches, "svanidhi") == LIKELY
    assert "pm-sym" in found  # 18-40, low income, unorganised


def test_likely_results_sort_before_possible():
    matches = evaluate(
        {
            "age": 30,
            "gender": "female",
            "occupation": "homemaker",
            "income_band": 1,
            "household": {"no_lpg"},
            "tax_or_govt": False,
        }
    )
    confidences = [m.confidence for m in matches]
    assert confidences == sorted(confidences, key=lambda c: c != LIKELY)
