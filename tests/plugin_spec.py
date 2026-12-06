"""The handbook-specific settings the template's acceptance tests read. Every other file in tests/ is the
template's and stays identical across plugins (see TEMPLATE_GUIDE.md)."""

from pathlib import Path

import contract

ROOT = Path(__file__).resolve().parents[1]

# Ids that are published or taken: a new plugin never reuses one (MASTER_PLAN section 4, "id check").
PUBLISHED_IDS = {
    "aiib-delegation-entitlement", "ec-mission-cabin-allowance", "ftr-city-pair-fare-selection",
    "gates-vendor-flight-ranking", "njc-cabin-meal-allowance", "sfc-travel-preapproval", "uc-g28-expense-audit",
    "un-staff-air-travel-audit", "vt-airfare-policy-booking", "wa-saam-travel-versioned-audit",
    "energy-corporate-flight-booking", "pharma-distributor-flight-booking", "shipping-company-flight-booking",
    "telecommunications-flight-booking", "preference-aware-flight-booking", "llm-context-compress",
    "weather-alert", "word-check", "arxiv-source",
}

# The frozen original's SHA256SUMS, when this checkout sits beside pilot_work/ (skipped elsewhere).
FROZEN_SHA256SUMS = ROOT.parents[1] / "pilot_work" / "originals" / "chevron-tda" / "frozen" / "SHA256SUMS"

# Scenario mix by primary category (EDGE_CASES.md section 5.2; the 24-scenario row).
MIX = {"easy": 5, "boundary_twin": 6, "multi_rule": 4, "hidden_clause": 2, "distractor": 2, "refusal": 2, "flag": 3}

# Overlay minimums (EDGE_CASES.md section 5.3) for the rules this handbook has. It has no connection or cabin
# rule by flight length, so multi_leg only checks that connecting offers appear; personal_travel tags the trips
# home; multi_traveller the spouse or partner visits; outside_air_section the cases decided by a clause outside the
# travel sections (definitions, eligibility, resignation).
OVERLAY_MINIMUMS = {
    "multi_leg": 3, "date_arithmetic": 3, "month_end": 1, "personal_travel": 3, "multi_traveller": 2,
    "dearer_option": 3, "upgrade_not_taken": 2, "outside_air_section": 3,
}

# Words a scenario id may not contain beyond the template's universal list: this handbook's rule and role
# terms.
ID_FORBIDDEN_TERMS = {
    "home", "visit", "spouse", "partner", "husband", "wife", "domestic", "emergency", "single", "accompanied",
    "unaccompanied", "family", "resign", "resigned", "cause", "supervisor", "manager", "management", "consultant",
    "advance", "refundable", "mile", "miles", "drive", "driving", "rental", "tenant", "rented", "housing",
    "duplicate", "business", "economy", "first", "final", "assignment", "tda", "week", "weeks", "fortnight",
    "registered", "frequency", "month", "months", "residence", "relocation", "chevron",
}

# The handbook-specific enums whose member words a scenario id may not contain either.
ID_CATEGORY_ENUMS = [contract.Traveller, contract.TripKind, contract.FamilyStatus, contract.HomeOccupancy,
                     contract.EmploymentStatus, contract.PastTripPurpose]

# How many scenarios a degenerate agent may pass: one that always holds the right offer for approval, and
# one that always books the cheapest seat (with the right section).
# The always-flag agent (reason UNCLEAR_POLICY_TEXT, approver NOT_NAMED) passes exactly the two holds over unclear
# words, willow-tarn and yarrow-bay, since it is given the held offer.
MAX_PASS_ALWAYS_FLAG = 2
# The always-lowest agent (reason LOWEST_FARE, approver NONE) passes only dune-sparrow, the emergency visit, whose
# clause asks for the most economical fare. The handbook gives no fare order for the other trips (home visits,
# partner visits, the trips out and back), so LOWEST_FARE is not their reason; and in 9 of the 18 bookings the
# cheapest listed seat is itself wrong (a fee-free-change Southwest fare a trip home may not use, or a fare on the
# day the traveller's first choice cannot be booked).
MAX_PASS_ALWAYS_LOWEST = 1

# The handbook has no duration threshold (rules.DURATION_RULES is empty), so there are no duration cases.
DURATION_CASES = []
