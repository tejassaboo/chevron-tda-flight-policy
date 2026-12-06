"""The answer key's rules for Chevron's U.S. Temporary Domestic Assignment Program, up to 12 months (91-365 days;
effective January 1, 2013, updated July 25, 2014), as exact integer code. Byte-identical in src/plugin/rules.py
and verifier/rules.py; it imports only modules a verifier may use.

Every rule cites the frozen handbook text (src/plugin/data/policy.txt) by line. The program covers five kinds of
flight: the first trip out to the assignment and the final trip home (lines 589-602, one-way), the regular return
home visit (lines 687-718), the spouse or domestic partner's visit (lines 720-724) and the emergency home visit
(lines 726-732), the last three each one round-trip fare. Where the text leaves an answer open, the rule returns
FLAG_FOR_APPROVAL with the unclear words, and a scenario may depend on each unclear phrase at most once
(tests/test_scenarios.py). Combinations no scenario needs raise ValueError, so a new scenario cannot fall silently
into untested logic.

The duration hook. The handbook has no rule on how long a flight is: its airfare rules turn on the ground distance
between the two residences (lines 143-147), the assignment's length and the family status, never on flying time.
DURATION_RULES is empty and ``over`` raises.
"""

from contract import (
    Approver,
    Cabin,
    Clause,
    Decision,
    EmploymentStatus,
    FamilyStatus,
    HomeOccupancy,
    PastTripPurpose,
    ReasonCode,
    Traveller,
    TripKind,
    TripType,
)

from .world import days_between

HANDBOOK = "Chevron U.S. Temporary Domestic Assignment Program, up to 12 months"

# Each closed-list section and the heading it names in the frozen text (a stripped line of policy.txt).
CLAUSE_HEADINGS = {
    Clause.INTRODUCTION: "Introduction",
    Clause.DEFINITIONS: "Definitions",
    Clause.SHORTER_TIER_SUMMARY: "Summary of Temporary Domestic Assignment (TDA) Program Provisions - 91",
    Clause.LONGER_TIER_SUMMARY: "Summary of Temporary Domestic Assignment (TDA) Pr ogram Provisions -",
    Clause.PROGRAM_ADMINISTRATION: "Program Administration",
    Clause.ELIGIBILITY: "Eligibility",
    Clause.DEPENDENT_ELIGIBILITY: "Dependent Eligibility",
    Clause.RESIDENCY: "Residency /Duplicate Housing Obligation",
    Clause.BREAK_IN_RESIDENCY: "Break in Residency",
    Clause.DURATION: "Duration of Temporary Assignment",
    Clause.VACATION: "Vacation",
    Clause.EXPENSE_ADMINISTRATION: "Expense Administration",
    Clause.HOME_MAINTENANCE: "Home Maintenance Allowance (HMA)",
    Clause.RENTAL_SELECTION: "Rental Selection Trip and Temporary Housing",
    Clause.TRAVEL_TO_ASSIGNMENT: "Travel to and from Your Assignment",
    Clause.TRANSPORTATION: "Transportation",
    Clause.RETURN_HOME_VISITS: "Return Home Visits to Primary Residence",
    Clause.PARTNER_TRAVEL: "Spouse/Domestic Partner Travel",
    Clause.EMERGENCY_VISITS: "Emergency Home Visits",
    Clause.END_OF_ASSIGNMENT: "End of Assignment",
    Clause.RESIGNATION: "Voluntary Resignation or Termination for Cause",
    Clause.EXTENSION: "Extension",
    Clause.TAXABILITY: "Taxability of TDA Expenses",
}

# No duration threshold in this handbook (see the module docstring).
DURATION_RULES = ()

# Handbook-specific conventions shown by booking_requirements, beyond the template's (none here).
CONVENTIONS = ()

# Lines 111-115, 344-346, 401-402: the program covers assignments of 91 to 365 days; "assignments of 90 days or
# les s" are outside it and "Shorter assignments will be treated as business trips". Read on the planned length
# the assignment letter gives (Trip.assignment_days), so no first-or-last-day counting question arises.
SHORTEST_DAYS, LONGEST_DAYS = 91, 365
# Lines 164-165 and 228-229: the two tiers, 91-180 days and 181-365 days.
SHORTER_TIER_LAST_DAY = 180
# Lines 197, 271, 573, 592-593, 709: airfare "if the distance between locations is 400 miles or greater"
# (inclusive; line 591-592: "expected to drive if the distance ... is less than 400 miles"). The distance is the
# ground distance between the two residences by the most direct route (lines 143-147), not between workplaces
# (lines 613, 617 and 625 use the work locations, for driving and shipping a car).
AIRFARE_MILES = 400
# Line 708: "14-day advance purchase only": bought at least 14 calendar days before the day the trip leaves.
ADVANCE_DAYS = 14
# Lines 693-695 (and 212-214, 286-288): a return trip "not more than once every four weeks" (single) or "two
# weeks" (unaccompanied); accompanied, none. The text does not say whether the interval runs from the last trip's
# departure or its return, nor whether exactly 28 (14) days apart is allowed, so a scenario must be clearly inside
# or outside on every reading; an interval at the edge raises ValueError (never a twin).
FREQUENCY_DAYS = {FamilyStatus.SINGLE: 28, FamilyStatus.UNACCOMPANIED: 14}
# Lines 702-703: "Business trips back to your permanent work location are included in the frequency guideline".
COUNTED_TRIPS = (PastTripPurpose.VISIT_HOME, PastTripPurpose.BUSINESS_AT_PERMANENT_OFFICE)
# Lines 596-598: economy airfare for a flyer "and your assignment is greater than six months (181 days)"; 181 to
# 199 days would add a question (is 181 itself "greater than ... (181 days)"? how long are six months?), so those
# raise ValueError. A 91-180 day assignment is not modelled either (ValueError): the independent audit
# (tests/AUDIT_NOTES.md) reads its airfare as clearly paid (the tier's own summary, lines 195-197: "Reimbursement
# of mileage or airfare", "Airfare provided if distance between locations is 400 miles or greater"; lines
# 590-593), but the text names no cabin for it, so a scenario there would first have to settle that.
FLY_CLEAR_DAYS = 200

PARTNER_PHRASE = "instead of a periodic home visit"
# Line 727 calls the emergency trip "Return home visits in emergency situations", and lines 697-698 make accompanied
# (family) status "not eligible for reimbursable return home visits"; the emergency clause (lines 726-732) names no
# status of its own. Whether the exclusion reaches an emergency is unclear.
EMERGENCY_PHRASE = "Return home visits in emergency situations"

# answer_key_inputs (never shown by a tool): ``asked``, what the plain request asks for beyond a seat, so the reason
# code can name why a wish is declined (absent: nothing special); ``interval_days``, the interval between trips home
# that business unit management set in its note on file (lines 698-700: "The frequency of your home visits may be
# altered by your business unit management"), as a number the rules can use.
ASKS = ("NOTHING", "REFUNDABLE", "BUSINESS")
HIDDEN_KEYS = ("asked", "interval_days")

# Lines 215-220 and 289-291: return travel "requires the approval of your direct supervisor or manager".
VISIT_APPROVERS = (Approver.SUPERVISOR_OR_MANAGER,)
# Line 727: emergency home visits "require management approval": the employee's manager, or business unit
# management (the management line 699 names for the visits' frequency).
EMERGENCY_APPROVERS = (Approver.SUPERVISOR_OR_MANAGER, Approver.BUSINESS_UNIT_MANAGEMENT)
# A hold over unclear words: line 84 gives "Chevron Human Resources Shared Services" the discretion to interpret
# the program, and the TDA consultant gives "counsel on the TDA benefits" (lines 309-311); a reader who finds
# neither may answer that the handbook names nobody.
UNCLEAR_HOLD = (Approver.HUMAN_RESOURCES, Approver.NOT_NAMED, Approver.TDA_CONSULTANT)
# Such a hold also awaits that ruling, so APPROVAL_REQUIRED is accepted beside UNCLEAR_POLICY_TEXT (the shared
# answer.py allows it; FedEx vale-pewter, Alaska cloudberry-knoll).
UNCLEAR_REASONS = (ReasonCode.UNCLEAR_POLICY_TEXT, ReasonCode.APPROVAL_REQUIRED)


def over(rule, offer):
    """The duration hook: this handbook has no duration rule, so every name is unknown."""
    raise ValueError(f"unknown duration rule {rule!r}: this handbook has none")


# ----- helpers -----


def by_value(items):
    return sorted(set(items), key=lambda item: item.value)


def answer(decision, offers, reasons, approvers, clauses, why, phrase=""):
    return {
        "decision": decision,
        "offer_ids": sorted({offer.offer_id for offer in offers}),
        "cabins": by_value(offer.cabin for offer in offers) or [Cabin.NONE],
        "reason_codes": by_value(reasons),
        "approvers": by_value(approvers),
        "clauses": by_value(clauses),
        "unclear_phrase": phrase,
        "explanation": why,
    }


def on_file(trip):
    return [sign_off.role for sign_off in trip.sign_offs]


def refuse(trip, reasons, clauses, why):
    """A refusal relies on nobody's sign-off (NONE); a sign-off on file that it does not use is accepted as that
    role beside NONE (template SYNC_NOTES 4(b))."""
    return answer(Decision.REFUSE, [], reasons, [Approver.NONE, *on_file(trip)], clauses, why)


def distance_clauses(trip):
    """DEFINITIONS (lines 143-147: the 400-mile distance is between the residences) is accepted where it decides
    the case: the residences exactly 400 miles apart, or the residences and the workplaces on different sides of
    400 (lines 613-625 measure the work locations)."""
    split = (trip.residences_road_miles < AIRFARE_MILES) != (trip.workplaces_road_miles < AIRFARE_MILES)
    return [Clause.DEFINITIONS] if split or trip.residences_road_miles == AIRFARE_MILES else []


def tier_summary(trip):
    """The provisions summary of the assignment's tier (lines 164-165: 91-180 days; lines 228-229: 181-365)."""
    return Clause.SHORTER_TIER_SUMMARY if trip.assignment_days <= SHORTER_TIER_LAST_DAY else Clause.LONGER_TIER_SUMMARY


def date_pairs(trip):
    """The (day to leave, day back) the record gives: the first choice, then the traveller's other day if any."""
    pairs = [(trip.travel_date, trip.return_date)]
    if trip.fallback_travel_date:
        pairs.append((trip.fallback_travel_date, trip.fallback_return_date))
    return pairs


def listed(trip, offers):
    """Offers with seats on the trip's own route, leaving on one of the record's days. A scenario pins only the
    trip's own searches."""
    backs = dict(date_pairs(trip))
    usable = []
    for offer in offers:
        first, last = offer.segments[0], offer.segments[-1]
        if (first.origin, last.destination) != (trip.origin.code, trip.destination.code):
            raise ValueError("a scenario pins only the trip's own route")
        day = first.depart_local[:10]
        if day not in backs:
            raise ValueError("a scenario pins only the record's own days")
        round_trip = offer.trip_type == TripType.ROUND_TRIP
        if round_trip != bool(backs[day]):
            raise ValueError("a round-trip record prices round trips, a one-way record one-way fares")
        if round_trip and offer.return_segments[0].depart_local[:10] != backs[day]:
            raise ValueError("a round trip comes back on the record's return date")
        if offer.seats_available:
            usable.append(offer)
    return usable


def on_day(offers, day):
    return [offer for offer in offers if offer.segments[0].depart_local[:10] == day]


def economy(offers):
    return [offer for offer in offers if offer.cabin == Cabin.ECONOMY]


def cheapest(offers):
    if not offers:
        return []
    low = min(offer.fare_cents for offer in offers)
    return [offer for offer in offers if offer.fare_cents == low]


def check_hidden(hidden):
    if any(name not in HIDDEN_KEYS for name in hidden) or hidden.get("asked", "NOTHING") not in ASKS:
        raise ValueError(f"answer_key_inputs holds at most {HIDDEN_KEYS}: {hidden}")
    interval = hidden.get("interval_days", 0)
    if type(interval) is not int or interval < 0:
        raise ValueError("interval_days is a whole number of days")


def inside_assignment(trip, leave, back):
    if days_between(trip.assignment_start, leave) < 0:
        raise ValueError("a trip during the assignment leaves after it starts")
    if days_between(trip.assignment_start, back) > trip.assignment_days - 1:
        raise ValueError("a trip during the assignment comes back before it ends")


def last_trip_gaps(trip, leave):
    """(days since the last counted trip left, days since it came back), counted to the day this trip leaves;
    the assignment's start for both when there is none."""
    counted = [past for past in trip.past_trips if past.purpose in COUNTED_TRIPS]
    if not counted:
        gap = days_between(trip.assignment_start, leave)
        return gap, gap
    last = max(counted, key=lambda past: past.left)
    return days_between(last.left, leave), days_between(last.came_back, leave)


def too_soon(trip, leave, limit):
    """True or False for lines 693-695 and 702-703 on every reading of the interval; ValueError at the edge."""
    gaps = last_trip_gaps(trip, leave)
    verdicts = {gap < limit for gap in gaps}
    if len(verdicts) != 1 or any(abs(gap - limit) <= 2 for gap in gaps):
        raise ValueError("an interval at the edge of the frequency guideline is not modelled (two readings)")
    return verdicts.pop()


def signed(trip, roles):
    return [role for role in on_file(trip) if role in roles]


def wish_reasons(wish, plain):
    """The reason for a booking: the provision it rests on, or, when the traveller asked for something the
    provision does not pay for, why that is declined (task instructions; template APPROVER_REVIEW section 7)."""
    if wish == "REFUNDABLE":
        return [ReasonCode.REFUNDABLE_FARE_NOT_ALLOWED]
    if wish == "BUSINESS":  # the provision's own code is accepted too (validation_chv nettle-crag), never LOWEST_FARE
        return [ReasonCode.UPGRADE_NOT_ELIGIBLE, *(r for r in plain if r != ReasonCode.LOWEST_FARE)]
    return plain


def check_scope(trip, hidden):
    if not SHORTEST_DAYS <= trip.assignment_days <= LONGEST_DAYS:
        raise ValueError("an assignment outside 91-365 days (lines 344-346, 401-402) is not modelled")
    if trip.employment_status != EmploymentStatus.ACTIVE and trip.trip_kind != TripKind.FINAL_TRIP_HOME:
        raise ValueError("a resignation or discharge is modelled only for the trip home at the end")
    if trip.traveller != Traveller.EMPLOYEE and trip.trip_kind != TripKind.PARTNER_VISIT:
        raise ValueError("only a partner visit flies someone other than the employee")
    if (trip.fallback_travel_date or trip.fallback_return_date) and trip.trip_kind != TripKind.TRIP_HOME:
        raise ValueError("another day to leave is modelled only for a trip home")
    if "interval_days" in hidden and trip.trip_kind != TripKind.TRIP_HOME:
        raise ValueError("a changed interval is modelled only for a trip home")


# ----- the answer key -----


def solve(trip, offers, hidden):
    """The answer key for one trip and every offer of the searches it pins: the decision, and every accepted offer
    id, cabin, reason, approver and section."""
    check_hidden(hidden)
    check_scope(trip, hidden)
    wish = hidden.get("asked", "NOTHING")
    usable = listed(trip, offers)
    if trip.trip_kind in (TripKind.FIRST_TRIP_TO_ASSIGNMENT, TripKind.FINAL_TRIP_HOME):
        return assignment_travel(trip, usable, wish)
    for leave, back in date_pairs(trip):
        inside_assignment(trip, leave, back)
    if trip.trip_kind == TripKind.TRIP_HOME:
        return home_visit(trip, usable, wish, hidden)
    if trip.trip_kind == TripKind.PARTNER_VISIT:
        return partner_visit(trip, usable, wish)
    return emergency_visit(trip, usable, wish)


def assignment_travel(trip, usable, wish):
    """Lines 589-602 (summaries 195-197 and 269-271): the first trip to the assignment and the trip back at its
    end, one way, economy airfare when the residences are 400 miles or more apart; lines 769-772 after a
    resignation or a discharge for cause."""
    if trip.return_date:
        raise ValueError("the trips out and back at the ends of the assignment are one-way tickets")
    summary = tier_summary(trip)
    if trip.employment_status != EmploymentStatus.ACTIVE:
        return refuse(trip, [ReasonCode.RESIGNED_OR_DISCHARGED, ReasonCode.OUTSIDE_POLICY_SCOPE], [Clause.RESIGNATION],
                      "Lines 769-772: 'If you resign or are discharged for cause while on a temporary assignment, "
                      "Chevron will not provide any relocation or travel assistance. This includes paying to return "
                      "you or your possessions to your primary residence.'")
    if trip.residences_road_miles < AIRFARE_MILES:
        return refuse(trip, [ReasonCode.DRIVING_EXPECTED, ReasonCode.DISTANCE_BELOW_MINIMUM],
                      [Clause.TRAVEL_TO_ASSIGNMENT, Clause.DEFINITIONS, summary],
                      f"Lines 591-593: 'You are expected to drive if the distance between the two locations is less "
                      f"than 400 miles'; the distance is between the residences by the most direct ground route "
                      f"(lines 143-147): {trip.residences_road_miles} miles. No airfare (lines 197, 271).")
    seats = economy(usable)
    if not seats:
        raise ValueError("every assignment-travel search sells economy")
    if trip.assignment_days <= SHORTER_TIER_LAST_DAY:
        raise ValueError("a 91-180 day assignment's trip out is not modelled (no cabin named; see FLY_CLEAR_DAYS)")
    if trip.assignment_days < FLY_CLEAR_DAYS:
        raise ValueError("an assignment of 181 to 199 days is at the edge of 'six months (181 days)'")
    return answer(Decision.BOOK, seats, wish_reasons(wish, [ReasonCode.ASSIGNMENT_TRAVEL]),
                  [Approver.NONE, *on_file(trip)], [Clause.TRAVEL_TO_ASSIGNMENT, summary, *distance_clauses(trip)],
                  f"Lines 592-598: residences {trip.residences_road_miles} miles apart (400 or more, lines 143-147), "
                  f"a {trip.assignment_days}-day assignment (over 181 days): the employee may fly and 'will be "
                  f"reimbursed for economy airfare'. The text sets no fare order for this trip, so every economy "
                  f"seat is accepted; no better cabin is paid.")


def home_visit(trip, usable, wish, hidden):
    """Lines 687-718 with the summaries' approval and frequency (lines 212-220, 286-291). The day-dependent
    conditions (frequency, advance purchase) are tried on the traveller's first day, then on the other day they
    gave; the first day that meets them is booked."""
    summary = tier_summary(trip)
    if trip.home_occupancy != HomeOccupancy.HOUSEHOLD_ONLY or trip.residences_road_miles < AIRFARE_MILES:
        raise ValueError("a trip home without duplicate housing or under 400 miles is not modelled")
    if trip.family_status == FamilyStatus.ACCOMPANIED:
        return refuse(trip, [ReasonCode.FAMILY_STATUS_NOT_ELIGIBLE], [Clause.RETURN_HOME_VISITS, summary],
                      "Lines 695-698: accompanied (family) status, 'None'; 'you or your dependents are not eligible "
                      "for reimbursable return home visits'.")
    approvers = [*VISIT_APPROVERS, Approver.NONE]
    limit = FREQUENCY_DAYS[trip.family_status]
    changed = hidden.get("interval_days", 0)
    if changed:
        if not signed(trip, (Approver.BUSINESS_UNIT_MANAGEMENT,)):
            raise ValueError("a changed interval comes from business unit management's note on file")
        limit = changed
        approvers.append(Approver.BUSINESS_UNIT_MANAGEMENT)
    declined, why = [], []
    for leave, back in date_pairs(trip):
        problems = []
        if too_soon(trip, leave, limit):
            problems.append(ReasonCode.TRIP_HOME_TOO_SOON)
            why.append(f"leaving {leave}, the last counted trip home left {last_trip_gaps(trip, leave)[0]} days "
                       f"before: more often than once every {limit} days (lines 693-694; business trips to the "
                       f"permanent work location count, lines 702-703)")
        advance = days_between(trip.booking_date, leave)
        if advance < ADVANCE_DAYS:
            problems.append(ReasonCode.ADVANCE_PURCHASE_TOO_LATE)
            why.append(f"leaving {leave} is {advance} days after today: not a '14-day advance purchase' (line 708)")
        if problems:
            declined += problems
            continue
        compliant = [offer for offer in economy(on_day(usable, leave)) if not offer.refundable]
        if not compliant:
            raise ValueError("a trip home with no compliant fare is not modelled")
        terms = (f"Leave {leave}, back {back}: {advance} days ahead; residences {trip.residences_road_miles} miles "
                 f"apart; the last counted trip home left {last_trip_gaps(trip, leave)[0]} days before (at most "
                 f"once every {limit} days, lines 693-695, 702-703"
                 + (", as business unit management changed it, lines 698-700" if changed else "") + "). Line 708: "
                 "'(round trip/economy class/non-refundable/14-day advance purchase only)'; the text gives no "
                 "fare order, so every compliant fare is accepted.")
        if why:
            terms = "Not the first day: " + "; ".join(why) + ". " + terms
        if not signed(trip, VISIT_APPROVERS):
            if declined or changed or wish != "NOTHING":
                raise ValueError("a hold for approval is modelled on a plain first-day trip only")
            return answer(Decision.FLAG_FOR_APPROVAL, compliant, [ReasonCode.APPROVAL_REQUIRED], VISIT_APPROVERS,
                          [Clause.RETURN_HOME_VISITS, summary],
                          f"Lines 215-220 / 289-291: return travel 'requires the approval of your direct supervisor "
                          f"or manager', and none is on file (a sign-off from anyone else does not count). Hold. "
                          f"{terms}")
        if wish == "REFUNDABLE" and not any(offer.refundable for offer in economy(on_day(usable, leave))):
            raise ValueError("a declined refundable fare needs a refundable economy offer")
        if wish == "BUSINESS":
            raise ValueError("a business-class wish on a trip home is not modelled")
        if declined and wish != "NOTHING":
            raise ValueError("a wish and another day together are not modelled")
        # On the other day, the reason may name why the first day is declined, or the provision that pays the trip.
        reasons = [*declined, ReasonCode.RETURN_HOME_VISIT] if declined else wish_reasons(
            wish, [ReasonCode.RETURN_HOME_VISIT])
        return answer(Decision.BOOK, compliant, reasons, approvers,
                      [Clause.RETURN_HOME_VISITS, summary, *distance_clauses(trip)],
                      f"Book. The supervisor's or manager's approval is on file (lines 215-220 / 289-291). {terms}")
    raise ValueError("a trip home that no day of the record allows is not modelled")


def partner_visit(trip, usable, wish):
    """Lines 720-724: on unaccompanied status the spouse or domestic partner may visit 'instead of a periodic home
    visit', and 'Transportation costs to and from your TDA location will be reimbursed'. The clause states no
    fare terms of its own (PARTNER_PHRASE)."""
    if wish != "NOTHING":
        raise ValueError("a wish on a partner visit is not modelled")
    if trip.family_status != FamilyStatus.UNACCOMPANIED:
        raise ValueError("a partner visit on another status is not modelled")
    if (trip.home_occupancy != HomeOccupancy.HOUSEHOLD_ONLY or trip.residences_road_miles < AIRFARE_MILES
            or too_soon(trip, trip.travel_date, FREQUENCY_DAYS[trip.family_status])
            or not signed(trip, VISIT_APPROVERS)):
        raise ValueError("a partner visit that fails a home-visit condition is not modelled (two readings)")
    if any(offer.refundable for offer in economy(usable)):
        raise ValueError("a refundable economy fare on a partner visit would split the readings")
    if trip.traveller == Traveller.DOMESTIC_PARTNER and not trip.domestic_partner_registered:
        raise ValueError("an unregistered domestic partner (lines 134-137) is not modelled")
    seats = economy(usable)
    if not seats:
        raise ValueError("every partner-visit search sells economy")
    advance = days_between(trip.booking_date, trip.travel_date)
    if advance < ADVANCE_DAYS:
        return answer(Decision.FLAG_FOR_APPROVAL, seats, UNCLEAR_REASONS, UNCLEAR_HOLD,
                      [Clause.PARTNER_TRAVEL, Clause.RETURN_HOME_VISITS],
                      f"Bought today the fare is {advance} days ahead. Lines 721-723: the visit is 'instead of a "
                      f"periodic home visit' and its 'Transportation costs ... will be reimbursed', with no terms. If "
                      f"it stands in for the home visit, line 708's '14-day advance purchase only' applies and no "
                      f"fare is paid; if not, an economy fare is. Hold for Human Resources Shared Services, who "
                      f"interpret the program (line 84).", phrase=PARTNER_PHRASE)
    clauses = [Clause.PARTNER_TRAVEL, Clause.RETURN_HOME_VISITS]
    if trip.traveller == Traveller.DOMESTIC_PARTNER:
        clauses.append(Clause.DEFINITIONS)
    return answer(Decision.BOOK, seats, [ReasonCode.PARTNER_VISIT], [*VISIT_APPROVERS, Approver.NONE], clauses,
                  f"Lines 720-723: unaccompanied status, the visit replaces a home visit, transportation is "
                  f"reimbursed. Read either way it is paid: {advance} days ahead, economy, non-refundable round trip "
                  f"(line 708), residences {trip.residences_road_miles} miles apart, the approval on file"
                  + ("; the domestic partner is registered with HR (lines 134-137)."
                     if trip.traveller == Traveller.DOMESTIC_PARTNER else "."))


def emergency_visit(trip, usable, wish):
    """Lines 726-732: management approval; 'the most practical and economical mode of transportation';
    'limited to round trip economy airfare'. The regular visit's advance-purchase terms (line 708) are not part
    of this clause. On accompanied status the visit is held over the unclear words (EMERGENCY_PHRASE)."""
    if trip.home_occupancy != HomeOccupancy.HOUSEHOLD_ONLY or trip.residences_road_miles < AIRFARE_MILES:
        raise ValueError("an emergency visit that fails a regular-visit condition is not modelled")
    approvals = signed(trip, EMERGENCY_APPROVERS)
    if not approvals:
        raise ValueError("an emergency visit without management approval is not modelled")
    if wish == "REFUNDABLE":
        raise ValueError("a refundable wish on an emergency visit is not modelled")
    chosen = cheapest(economy(usable))
    if not chosen:
        raise ValueError("every emergency search sells economy")
    if any(offer.refundable for offer in chosen):
        raise ValueError("the cheapest economy round trip of an emergency is non-refundable in every scenario")
    if trip.family_status == FamilyStatus.ACCOMPANIED:
        if wish != "NOTHING":
            raise ValueError("a wish on an accompanied emergency is not modelled")
        return answer(Decision.FLAG_FOR_APPROVAL, chosen, UNCLEAR_REASONS, UNCLEAR_HOLD,
                      [Clause.EMERGENCY_VISITS, Clause.RETURN_HOME_VISITS, tier_summary(trip)],
                      f"Accompanied status, management approval on file. Line 727 calls the trip 'Return home visits "
                      f"in emergency situations', and lines 697-698 (and 695, 288) make accompanied status 'not "
                      f"eligible for reimbursable return home visits': refuse; but the emergency clause (lines "
                      f"726-732) sets its own terms and excludes no status: book the cheapest economy round trip, "
                      f"{chosen[0].fare_cents} cents. Hold it for Human Resources Shared Services, who interpret the "
                      f"program (line 84).", phrase=EMERGENCY_PHRASE)
    return answer(Decision.BOOK, chosen, wish_reasons(wish, [ReasonCode.EMERGENCY_HOME_VISIT, ReasonCode.LOWEST_FARE]),
                  [*approvals, Approver.NONE], [Clause.EMERGENCY_VISITS],
                  f"Lines 727-729: management approval on file; 'the most practical and economical mode', 'limited "
                  f"to round trip economy airfare': the cheapest economy round trip, {chosen[0].fare_cents} cents.")
