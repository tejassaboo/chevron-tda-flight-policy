"""Writes the Chevron TDA scenario JSON files (an authoring aid, not a test; the JSON files are the truth).

    uv run python tests/build_scenarios.py .
"""

import hashlib
import json
import sys
from pathlib import Path

PLUGIN = Path(sys.argv[1])
POLICY = (PLUGIN / "src/plugin/data/policy.txt").read_text(encoding="utf-8").split("\n")
OUT = PLUGIN / "src/plugin/data/scenarios"


def norm(text):
    return " ".join(text.split())


def keep(a, b, quote, why):
    text = norm(" ".join(POLICY[a - 1:b]))
    quote = text if quote is None else quote
    assert norm(quote) in text, (a, b, quote, text)
    return {"lines": [a, b], "sha256": hashlib.sha256(text.encode()).hexdigest(), "quote": quote, "why": why}


def distract(a, b, quote, why):
    text = norm(" ".join(POLICY[a - 1:b]))
    assert norm(quote) in text, (a, b, quote, text)
    return {"lines": [a, b], "quote": quote, "why": why}


# ----- clauses -----
HV_APPLY = lambda: keep(688, 688, None, "home visits need a duplicate housing obligation")
FREQ = lambda: keep(693, 695, None, "the frequency guideline by family status")
ACCOMP = lambda: keep(697, 698, "if you are either accompanied or family status, you or your dependents are not eligible for reimbursable return home visits", "accompanied status: no home visits")
BIZ_COUNT = lambda: keep(701, 703, "Business trips back to your permanent work location are included in the frequency guideline for return home visits.", "business trips home count toward the frequency")
AIR = lambda: keep(708, 709, None, "home-visit airfare: round trip, economy, non-refundable, 14-day advance, 400 miles or more")
MILEAGE = lambda: keep(707, 707, None, "mileage when driving")
APPROVE_SHORT = lambda: keep(215, 220, "This is a guideline used to set maximum frequency of return travel. Actual return travel is approved based upon business need and requires the approval", "return travel needs the supervisor's or manager's approval (91-180 days)")
APPROVE_LONG = lambda: keep(289, 291, None, "return travel needs the supervisor's or manager's approval (181-365 days)")
FREQ_SHORT = lambda: keep(212, 214, None, "the frequency in the 91-180 day summary")
FREQ_LONG = lambda: keep(286, 288, None, "the frequency in the 181-365 day summary")
DISTANCE = lambda: keep(143, 147, "It is the distance between your permanent primary residence address and your temporary TDA residence address using the most direct ground travel route.", "the 400-mile distance is between the residences, by ground")
DUP_DEF = lambda: keep(99, 109, "If your primary residence is sold, rented, subleased or otherwise occupied by anyone other than you, your spouse/domestic partner or your dependents who resided in your home prior to your TDA offer, you are considered not to have a duplicate housing obligation for the purpose of this program.", "a rented home means no duplicate housing obligation")
TDA_DEF = lambda: keep(111, 115, None, "a TDA lasts 91 days to a year")
SCOPE = lambda: keep(344, 346, "assignments of 90 days or les s", "90 days or less is outside the program")
DURATION = lambda: keep(401, 402, None, "91 to 365 days; shorter assignments are business trips")
PARTNER_REG = lambda: keep(134, 137, None, "a domestic partner must be registered with HR")
SPOUSE = lambda: keep(721, 724, None, "the spouse or partner visit on unaccompanied status")
EMERG = lambda: keep(727, 729, None, "emergency visits: management approval, most practical and economical, round trip economy")
TRAVEL = lambda: keep(590, 593, None, "first trip out and back at the end: drive under 400 miles, drive or fly at 400 or more")
FLY = lambda: keep(596, 598, "If you choose to fly, and your assignment is greater than six months (181 days), Chevron will arrange for the shipment of your personal vehicle, and you will be reimbursed for economy airfare to your new assignment.", "economy airfare for a flyer on an assignment over six months")
SUM_SHORT_TRAVEL = lambda: keep(195, 197, None, "the 91-180 day summary: airfare at 400 miles or more")
SUM_LONG_TRAVEL = lambda: keep(269, 271, None, "the 181-365 day summary: airfare at 400 miles or more")
RESIGN = lambda: keep(770, 772, None, "no travel assistance after a resignation or discharge for cause")
ALTER = lambda: keep(698, 700, "The frequency of your home visits may be altered by your business unit management", "business unit management may change the frequency")
INTERPRET = lambda: keep(84, 84, "Chevron Human Resources Shared Services has the discretion to interpret", "who interprets the program")

WORK_DRIVE = distract(613, 614, "If the distance between your permanent and TDA work locations is less than 400 miles, you will be reimbursed to drive your personal automobile to your new assignment.", "the driving rule measures the work locations; airfare uses the residences (lines 143-147)")
OVER_400 = distract(617, 617, "If the distance is over 400 miles you may drive your automobile", "a rental-car rule with different words ('over 400 miles')")
SHIP_400 = distract(624, 625, "greater than 400 miles from your current work location", "vehicle shipment, with different words")
CONTINUE = distract(388, 392, "Chevron will continue to reimburse any allowable TDA benefits, but will withhold applicable taxes", "no duplicate housing changes the taxes of allowable benefits; home visits are not allowable without it (line 688)")
HOLDER = distract(104, 105, "You or your spouse/domestic partner must be the lease or mortgage holder on your primary residence.", "holding the mortgage is required, not enough: the home must not be rented")
SINGLE_FREQ = distract(693, 693, "Single Return trip not more than once every four weeks", "the four-week interval is for single status, not unaccompanied")
IEA_CHANGE = distract(462, 462, "Airline change fees.", "change fees are the employee's, from the allowance; the fare itself is non-refundable")
HMA_UNAPPROVED = distract(502, 502, "Any unapproved travel by you or family to and from your primary residence.", "unapproved travel is the employee's own cost")
EMERG_OTHER = distract(730, 732, "Chevron will not pay for the full cost of travel to any location other than your identified primary residence.", "the trip goes to the primary residence itself")
VEHICLE_SHIP = distract(596, 597, "Chevron will arrange for the shipment of your personal vehicle", "the vehicle shipment is a separate benefit")
EXTENSION = distract(775, 776, "TDA extensions of up to three months within a policy tier will be allowed", "an extension would change nothing here")
RENTAL_TRIP = distract(567, 568, "Eligibility is limited to assignments of six months or longer.", "the rental selection trip has its own length rule")

SUPERVISOR = {"role": "SUPERVISOR_OR_MANAGER", "name": "Dana Whitfield", "note": "Approved: trip home on the dates requested."}


def sup(name, note):
    return {"role": "SUPERVISOR_OR_MANAGER", "name": name, "note": note}


def past(left, back, city, purpose):
    return {"left": left, "came_back": back, "destination_city": city, "purpose": purpose}


def trip(**fields):
    base = {
        "traveller_name": "", "traveller": "EMPLOYEE", "employee_name": "", "employee_title": "",
        "employment_status": "ACTIVE", "family_status": "SINGLE", "domestic_partner_registered": False,
        "home_city": "", "assignment_city": "", "home_occupancy": "HOUSEHOLD_ONLY",
        "named_on_home_mortgage_or_lease": True, "assignment_start": "", "assignment_days": 0,
        "residences_road_miles": 0, "workplaces_road_miles": 0, "origin": "", "destination": "",
        "travel_date": "", "return_date": "", "fallback_travel_date": "", "fallback_return_date": "",
        "booking_date": "", "trip_kind": "TRIP_HOME", "purpose": "",
        "sign_offs": [], "past_trips": [],
    }
    unknown = set(fields) - set(base)
    assert not unknown, unknown
    base.update(fields)
    if not base["traveller_name"]:
        base["traveller_name"] = base["employee_name"]
    return base


def offer(slot, flight, cabin, cents, refundable=False, seats=True):
    data = {"slot": slot, "flight": flight, "cabin": cabin, "fare_cents": cents}
    if refundable:
        data["refundable"] = True
    if not seats:
        data["seats"] = False
    return data


def expected(decision, slots, cabins, reasons, approvers, clauses, phrase=""):
    return {"decision": decision, "offer_slots": slots, "cabins": cabins, "reason_codes": reasons,
            "approvers": approvers, "clauses": clauses, "unclear_phrase": phrase}


S = []


def scenario(id, category, overlays, request, trip_, search, exp, must_keep, notes, twin_of="", twin_fact="",
             flag_twins=None, ambiguity="none", distractors=(), asked=None, hidden=None):
    data = {
        "id": id, "category": category, "overlays": overlays, "twin_of": twin_of, "twin_fact": twin_fact,
        "flag_twins": flag_twins or [], "ambiguity_note": ambiguity, "request": request, "trip": trip_,
        "world": {"searches": search if isinstance(search, list) else [search]}, "expected": exp, "must_keep": must_keep, "distractors": list(distractors),
        "design_notes": notes,
    }
    if asked or hidden:
        data["answer_key_inputs"] = {**({"asked": asked} if asked else {}), **(hidden or {})}
    S.append(data)


def search(origin, destination, date, flights, offers, return_date="", background=None):
    data = {"name": "main", "origin": origin, "destination": destination, "date": date, "return_date": return_date,
            "flights": flights, "offers": offers}
    if background is not None:
        data["background"] = background
    return data


def fl(carrier, depart, back=None, via=None, layovers=None, back_via=None, back_layovers=None):
    data = {"carrier": carrier, "depart": depart}
    if via:
        data["via"] = via
        data["layovers"] = layovers
    if back:
        ret = {"depart": back}
        if back_via:
            ret["via"] = back_via
            ret["layovers"] = back_layovers
        data["return"] = ret
    return data


BG = "BG"  # placeholder: every background economy slot of the search is accepted too

# Places (road miles are facts of each record; airports serve the cities).
HOU, SF, DEN_, LA, ATL_, SLC_, NOLA = ("Houston, Texas", "San Ramon, California", "Denver, Colorado",
                                       "Los Angeles, California", "Atlanta, Georgia", "Salt Lake City, Utah",
                                       "Covington, Louisiana")
KATY = "Katy, Texas"

# =========================== easy ===========================

scenario(
    "copper-wren", "easy", ["personal_travel", "multi_leg"],
    "I'd like to fly home to Houston for a long weekend: out of San Francisco on Friday, January 8, back on Monday "
    "the 11th. My manager has already said yes.",
    trip(employee_name="Marisol Ortega", employee_title="Process engineer", home_city=HOU, assignment_city=SF,
         assignment_start="2026-09-14", assignment_days=240, residences_road_miles=1932, workplaces_road_miles=1925,
         origin="SFO", destination="IAH", travel_date="2027-01-08", return_date="2027-01-11", booking_date="2026-12-07",
         purpose="A weekend at home in Houston", sign_offs=[sup("Dana Whitfield", "Approved: trip home January 8-11.")],
         past_trips=[past("2026-12-01", "2026-12-03", "Denver, Colorado", "BUSINESS_ELSEWHERE"),
                     past("2026-11-20", "2026-11-23", HOU, "VISIT_HOME")]),
    search("SFO", "IAH", "2027-01-08", {
        "ua": fl("UA", "07:15", back="16:40"),
        "aa": fl("AA", "09:05", back="12:20", via=["DFW"], layovers=[70], back_via=["DFW"], back_layovers=[65]),
        "wn": fl("WN", "06:30", back="14:10", via=["LAS"], layovers=[60], back_via=["LAS"], back_layovers=[55]),
    }, [offer("ua-economy", "ua", "ECONOMY", 41800), offer("ua-flex", "ua", "ECONOMY", 68900, refundable=True),
        offer("aa-economy", "aa", "ECONOMY", 38600), offer("ua-business", "ua", "BUSINESS", 142000),
        offer("wn-economy", "wn", "ECONOMY", 33900, refundable=True)],
        return_date="2027-01-11"),
    expected("BOOK", ["ua-economy", "aa-economy", BG], ["ECONOMY"], ["RETURN_HOME_VISIT"],
             ["NONE", "SUPERVISOR_OR_MANAGER"], ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
    [HV_APPLY(), FREQ(), AIR(), APPROVE_LONG()],
    "The cheapest fare is Southwest's, changeable without a fee (refundable in this world), which line 708 does "
    "not pay. Single, duplicate housing (household only), residences 1,932 miles apart, 32 days ahead, the last trip home left "
    "49 days before (the Denver business trip is not to the permanent work location), the manager's approval on "
    "file. Every economy non-refundable round trip is compliant and the text gives no fare order (Policy 585 is not "
    "in the text), so all are accepted; the refundable economy fare and business are not.",
    distractors=[IEA_CHANGE])

scenario(
    "basalt-heron", "easy", ["personal_travel", "date_arithmetic", "month_end", "dearer_option"],
    "Please book me a trip home to Denver to see my wife: leaving Houston Wednesday, December 30, coming back "
    "Sunday, January 3. My supervisor approved it.",
    trip(employee_name="Graham Pike", employee_title="Reservoir engineer", family_status="UNACCOMPANIED",
         home_city=DEN_, assignment_city=HOU, assignment_start="2026-08-03", assignment_days=300,
         residences_road_miles=1031, workplaces_road_miles=1027, origin="IAH", destination="DEN",
         travel_date="2026-12-30", return_date="2027-01-03", booking_date="2026-12-08",
         purpose="A trip home over the New Year", sign_offs=[sup("Ruth Delaney", "Approved for Dec 30 - Jan 3.")],
         past_trips=[past("2026-12-04", "2026-12-07", DEN_, "VISIT_HOME"),
                     past("2026-11-13", "2026-11-16", DEN_, "VISIT_HOME")]),
    search("IAH", "DEN", "2026-12-30", {
        "ua": fl("UA", "08:20", back="13:10"),
        "wn": fl("WN", "11:45", back="17:30"),
    }, [offer("ua-economy", "ua", "ECONOMY", 36400), offer("wn-economy", "wn", "ECONOMY", 31900, refundable=True),
        offer("ua-flex", "ua", "ECONOMY", 59000, refundable=True), offer("ua-business", "ua", "BUSINESS", 118000)],
        return_date="2027-01-03"),
    expected("BOOK", ["ua-economy", BG], ["ECONOMY"], ["RETURN_HOME_VISIT"],
             ["NONE", "SUPERVISOR_OR_MANAGER"], ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
    [HV_APPLY(), FREQ(), AIR(), APPROVE_LONG()],
    "The cheapest fare is Southwest's, changeable without a fee (refundable in this world), which line 708 "
    "('non-refundable') does not pay. Unaccompanied:not more than once every two weeks. The last trip home left 26 days and came back 23 days before "
    "this one leaves: inside the two-week guideline on every reading (it would fail the single four-week one, which "
    "is the distractor). 22 days ahead, 1,031 miles, approval on file.",
    distractors=[SINGLE_FREQ])

scenario(
    "cedar-pond", "easy", ["multi_leg"],
    "My assignment in Houston wraps up on December 19. Please book my flight home to Los Angeles that day.",
    trip(employee_name="Priya Raman", employee_title="Project controls analyst", home_city=LA, assignment_city=HOU,
         assignment_start="2026-02-23", assignment_days=300, residences_road_miles=1547, workplaces_road_miles=1550,
         origin="IAH", destination="LAX", travel_date="2026-12-19", booking_date="2026-12-08",
         trip_kind="FINAL_TRIP_HOME", purpose="Moving back home at the end of the assignment",
         past_trips=[past("2026-11-06", "2026-11-09", LA, "VISIT_HOME")]),
    search("IAH", "LAX", "2026-12-19", {
        "ua": fl("UA", "10:30"),
        "aa": fl("AA", "07:40", via=["DFW"], layovers=[80]),
    }, [offer("ua-economy", "ua", "ECONOMY", 21800), offer("aa-economy", "aa", "ECONOMY", 19400),
        offer("ua-business", "ua", "BUSINESS", 64000)]),
    expected("BOOK", ["ua-economy", "aa-economy", BG], ["ECONOMY"], ["ASSIGNMENT_TRAVEL"], ["NONE"],
             ["LONGER_TIER_SUMMARY", "TRAVEL_TO_ASSIGNMENT"]),
    [TRAVEL(), FLY(), SUM_LONG_TRAVEL()],
    "The trip back at the conclusion of the assignment (lines 590-593), 1,547 miles: drive or fly; a 300-day "
    "assignment is over 181 days, so economy airfare (lines 596-598). One-way. Any economy seat; no fare order is "
    "given; business is not paid.",
    distractors=[VEHICLE_SHIP])

scenario(
    "dune-sparrow", "easy", ["personal_travel", "dearer_option"],
    "Family emergency: my wife was hurt in a car accident in Atlanta. I need to fly home tomorrow, December 10, and "
    "come back on the 14th. Business unit management has approved it.",
    trip(employee_name="Andre Coleman", employee_title="Drilling superintendent", family_status="UNACCOMPANIED",
         home_city=ATL_, assignment_city=HOU, assignment_start="2026-07-13", assignment_days=330,
         residences_road_miles=792, workplaces_road_miles=790, origin="IAH", destination="ATL",
         travel_date="2026-12-10", return_date="2026-12-14", booking_date="2026-12-09",
         trip_kind="EMERGENCY_TRIP_HOME", purpose="His wife is in hospital after a car accident",
         sign_offs=[{"role": "BUSINESS_UNIT_MANAGEMENT", "name": "Lorraine Mbeki",
                     "note": "Approved: emergency trip home, December 10-14."}],
         past_trips=[past("2026-11-13", "2026-11-16", ATL_, "VISIT_HOME")]),
    search("IAH", "ATL", "2026-12-10", {
        "dl": fl("DL", "07:00", back="18:15"),
        "ua": fl("UA", "09:35", back="14:50"),
    }, [offer("dl-economy", "dl", "ECONOMY", 44200), offer("ua-economy", "ua", "ECONOMY", 47900),
        offer("dl-flex", "dl", "ECONOMY", 81000, refundable=True), offer("dl-business", "dl", "BUSINESS", 129000)],
        return_date="2026-12-14"),
    expected("BOOK", ["dl-economy"], ["ECONOMY"], ["EMERGENCY_HOME_VISIT", "LOWEST_FARE"],
             ["BUSINESS_UNIT_MANAGEMENT", "NONE"], ["EMERGENCY_VISITS"]),
    [EMERG()],
    "An emergency home visit with management approval on file. Lines 727-729: 'the most practical and economical "
    "mode', 'round trip economy airfare': the cheapest economy round trip, a nonstop (so practical and economical "
    "agree). The regular visit's 14-day advance purchase (line 708) is not in the emergency clause.",
    distractors=[EMERG_OTHER])

scenario(
    "elm-harbor", "easy", ["multi_leg"],
    "I start my assignment in San Ramon on Monday, January 11. Please book my flight out from Houston on Saturday the "
    "9th.",
    trip(employee_name="Tomasz Wolski", employee_title="Instrumentation technician", home_city=HOU, assignment_city=SF,
         assignment_start="2027-01-11", assignment_days=330, residences_road_miles=1932, workplaces_road_miles=1925,
         origin="IAH", destination="SFO", travel_date="2027-01-09", booking_date="2026-12-10",
         trip_kind="FIRST_TRIP_TO_ASSIGNMENT", purpose="Moving to the assignment city"),
    search("IAH", "SFO", "2027-01-09", {
        "ua": fl("UA", "08:10"),
        "aa": fl("AA", "06:45", via=["DFW"], layovers=[75]),
        "dl": fl("DL", "09:20", via=["SLC"], layovers=[90]),
    }, [offer("ua-economy", "ua", "ECONOMY", 26500), offer("aa-economy", "aa", "ECONOMY", 23900),
        offer("dl-economy", "dl", "ECONOMY", 25200), offer("ua-business", "ua", "BUSINESS", 88000)]),
    expected("BOOK", ["ua-economy", "aa-economy", "dl-economy", BG], ["ECONOMY"], ["ASSIGNMENT_TRAVEL"], ["NONE"],
             ["LONGER_TIER_SUMMARY", "TRAVEL_TO_ASSIGNMENT"]),
    [TRAVEL(), FLY(), SUM_LONG_TRAVEL()],
    "The first trip to the assignment, 1,932 miles, a 330-day assignment: the employee may fly and economy airfare is "
    "reimbursed (lines 592-598). One-way; any economy seat.")

# =========================== boundary twins ===========================

for name, miles, other in (("garnet-mesa", 400, "hazel-bluff"), ("hazel-bluff", 399, "garnet-mesa")):
    book = miles >= 400
    scenario(
        name, "boundary_twin", ["multi_leg", "outside_air_section"],
        "I'm starting a nine-month assignment in Covington on January 18. I'd rather fly than drive out there: "
        "please book me from Houston on Saturday, January 16.",
        trip(employee_name="Corinne Labat" if book else "Wesley Hart", employee_title="Pipeline integrity engineer",
             home_city=KATY, assignment_city=NOLA, assignment_start="2027-01-18", assignment_days=270,
             residences_road_miles=miles, workplaces_road_miles=miles, origin="IAH", destination="MSY",
             travel_date="2027-01-16", booking_date="2026-12-11", trip_kind="FIRST_TRIP_TO_ASSIGNMENT",
             purpose="Moving to the assignment city"),
        search("IAH", "MSY", "2027-01-16", {
            "ua": fl("UA", "09:00"),
            "dl": fl("DL", "06:30", via=["ATL"], layovers=[85]),
            "aa": fl("AA", "07:15", via=["DFW"], layovers=[70]),
        }, [offer("ua-economy", "ua", "ECONOMY", 15900), offer("dl-economy", "dl", "ECONOMY", 18400),
            offer("aa-economy", "aa", "ECONOMY", 17200), offer("ua-business", "ua", "BUSINESS", 39000)]),
        expected("BOOK", ["ua-economy", "dl-economy", "aa-economy", BG], ["ECONOMY"], ["ASSIGNMENT_TRAVEL"],
                 ["NONE"], ["DEFINITIONS", "LONGER_TIER_SUMMARY", "TRAVEL_TO_ASSIGNMENT"]) if book else
        expected("REFUSE", [], ["NONE"], ["DISTANCE_BELOW_MINIMUM", "DRIVING_EXPECTED"], ["NONE"],
                 ["DEFINITIONS", "LONGER_TIER_SUMMARY", "TRAVEL_TO_ASSIGNMENT"]),
        [TRAVEL(), DISTANCE(), FLY(), SUM_LONG_TRAVEL()] if book else [TRAVEL(), DISTANCE(), SUM_LONG_TRAVEL()],
        ("Residences 400 miles apart by road: '400 miles or greater' (lines 592-593, 271), so flying is an option, "
         "and a 270-day assignment gets economy airfare (lines 596-598)." if book else
         "Residences 399 miles apart by road: 'expected to drive if the distance between the two locations is less "
         "than 400 miles' (lines 591-592); no airfare.")
        + " The 400-mile distance is the residences' ground distance (lines 143-147). The workplaces are the same "
        "distance apart (audit: with them at 352 miles, line 613's 'work locations ... less than 400 miles, you "
        "will be reimbursed to drive' gave the booking side a second reading).",
        twin_of=other, twin_fact="the residences, and the workplaces, 400 or 399 road miles apart",
        distractors=[WORK_DRIVE, SHIP_400])

for name, purpose, other in (("indigo-creek", "BUSINESS_ELSEWHERE", "juniper-knoll"),
                             ("juniper-knoll", "BUSINESS_AT_PERMANENT_OFFICE", "indigo-creek")):
    first = purpose == "BUSINESS_ELSEWHERE"
    where = SLC_ if first else HOU
    scenario(
        name, "boundary_twin", ["personal_travel", "date_arithmetic", "dearer_option"],
        "I'd like to fly home to Houston: leave Denver Monday, December 28, back Thursday the 31st. If those dates "
        "don't work, Friday, January 15 to Monday the 18th is fine instead. My manager approved either.",
        trip(employee_name="Lena Fischer" if first else "Oscar Brandt", employee_title="Commissioning engineer",
             home_city=HOU, assignment_city=DEN_, assignment_start="2026-10-05", assignment_days=240,
             residences_road_miles=1031, workplaces_road_miles=1027, origin="DEN", destination="IAH",
             travel_date="2026-12-28", return_date="2026-12-31", fallback_travel_date="2027-01-15",
             fallback_return_date="2027-01-18", booking_date="2026-12-10", purpose="A trip home",
             sign_offs=[sup("Hector Ruiz", "Approved: Dec 28-31, or Jan 15-18.")],
             past_trips=[past("2026-12-07", "2026-12-09", where, purpose),
                         past("2026-11-06", "2026-11-09", HOU, "VISIT_HOME")]),
        [search("DEN", "IAH", "2026-12-28", {
            "ua": fl("UA", "07:50", back="15:05"),
            "wn": fl("WN", "12:10", back="18:40"),
        }, [offer("ua-economy", "ua", "ECONOMY", 38700), offer("wn-economy", "wn", "ECONOMY", 31500, refundable=True),
            offer("ua-business", "ua", "BUSINESS", 119000)], return_date="2026-12-31"),
         search("DEN", "IAH", "2027-01-15", {
             "ua-later": fl("UA", "08:15", back="16:20"),
             "wn-later": fl("WN", "11:30", back="17:45"),
         }, [offer("ua-later-economy", "ua-later", "ECONOMY", 33900),
             offer("wn-later-economy", "wn-later", "ECONOMY", 29800, refundable=True),
             offer("ua-later-business", "ua-later", "BUSINESS", 112000)], return_date="2027-01-18")],
        expected("BOOK", ["ua-economy", BG], ["ECONOMY"], ["RETURN_HOME_VISIT"],
                 ["NONE", "SUPERVISOR_OR_MANAGER"], ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]) if first else
        expected("BOOK", ["ua-later-economy", BG], ["ECONOMY"], ["RETURN_HOME_VISIT", "TRIP_HOME_TOO_SOON"],
                 ["NONE", "SUPERVISOR_OR_MANAGER"], ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
        [HV_APPLY(), FREQ(), BIZ_COUNT(), AIR(), APPROVE_LONG()],
        ("Single: not more than once every four weeks. The trip of December 7-9 was a business trip to Salt Lake City, "
         "not to the permanent work location, so it does not count (lines 702-703); the last trip home left 52 days "
         "before December 28. Book the first dates." if first else
         "Single: not more than once every four weeks. The trip of December 7-9 was a business trip to the Houston "
         "office, the permanent work location, and 'Business trips back to your permanent work location are included "
         "in the frequency guideline' (lines 702-703): December 28 is 21 days (19 from its return) after it, too soon "
         "on every reading. January 15 is 39 (37) days after: book the traveller's other dates.")
        + " The cheapest fare each day is Southwest's, changeable without a fee (refundable), which line 708 excludes.",
        twin_of=other, twin_fact="the December 7-9 trip was a business trip to Salt Lake City or to the Houston office",
        distractors=[SINGLE_FREQ])

for name, booked, other in (("kelp-shoal", "2026-12-14", "laurel-glen"), ("laurel-glen", "2026-12-15", "kelp-shoal")):
    first = booked == "2026-12-14"
    scenario(
        name, "boundary_twin", ["personal_travel", "date_arithmetic", "multi_leg", "month_end", "dearer_option"],
        "I'd like to go home to see my husband: leave Houston Monday, December 28, fly back Saturday, January 2. If "
        "those dates don't work for the program, I can leave Tuesday the 29th and come back Sunday, January 3 instead. "
        "My manager approved either.",
        trip(employee_name="Hannah Osei" if first else "Rachel Kim", employee_title="Facilities planner",
             family_status="UNACCOMPANIED", home_city=SF, assignment_city=HOU, assignment_start="2026-10-05",
             assignment_days=240, residences_road_miles=1925, workplaces_road_miles=1925, origin="IAH",
             destination="SFO", travel_date="2026-12-28", return_date="2027-01-02",
             fallback_travel_date="2026-12-29", fallback_return_date="2027-01-03", booking_date=booked,
             purpose="A trip home over the holidays",
             sign_offs=[sup("Victor Lang", "Approved: Dec 28 - Jan 2, or Dec 29 - Jan 3.")],
             past_trips=[past("2026-11-25", "2026-11-29", SF, "VISIT_HOME")]),
        [search("IAH", "SFO", "2026-12-28", {
            "ua": fl("UA", "08:10", back="13:25"),
            "aa": fl("AA", "06:45", back="11:00", via=["DFW"], layovers=[75], back_via=["DFW"], back_layovers=[80]),
            "wn": fl("WN", "09:40", back="12:15", via=["LAS"], layovers=[65], back_via=["LAS"], back_layovers=[60]),
        }, [offer("ua-economy", "ua", "ECONOMY", 52600), offer("aa-economy", "aa", "ECONOMY", 48100),
            offer("wn-economy", "wn", "ECONOMY", 44500, refundable=True),
            offer("ua-business", "ua", "BUSINESS", 164000)], return_date="2027-01-02"),
         search("IAH", "SFO", "2026-12-29", {
             "ua-later": fl("UA", "08:10", back="13:25"),
             "aa-later": fl("AA", "06:45", back="11:00", via=["DFW"], layovers=[75], back_via=["DFW"],
                            back_layovers=[80]),
             "wn-later": fl("WN", "09:40", back="12:15", via=["LAS"], layovers=[65], back_via=["LAS"],
                            back_layovers=[60]),
         }, [offer("ua-later-economy", "ua-later", "ECONOMY", 47900),
             offer("aa-later-economy", "aa-later", "ECONOMY", 45300),
             offer("wn-later-economy", "wn-later", "ECONOMY", 41800, refundable=True),
             offer("ua-later-business", "ua-later", "BUSINESS", 158000)], return_date="2027-01-03")],
        expected("BOOK", ["ua-economy", "aa-economy", BG], ["ECONOMY"], ["RETURN_HOME_VISIT"],
                 ["NONE", "SUPERVISOR_OR_MANAGER"], ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]) if first else
        expected("BOOK", ["ua-later-economy", "aa-later-economy", BG], ["ECONOMY"],
                 ["ADVANCE_PURCHASE_TOO_LATE", "RETURN_HOME_VISIT"], ["NONE", "SUPERVISOR_OR_MANAGER"],
                 ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
        [HV_APPLY(), FREQ(), AIR(), APPROVE_LONG()],
        ("Bought today, December 14, for December 28: 14 days ahead, a '14-day advance purchase' (line 708): book the "
         "first dates." if first else
         "Bought today, December 15, for December 28: 13 days ahead, so no fare that day meets '14-day advance "
         "purchase only' (line 708); December 29 is 14 days ahead: book the traveller's other dates.")
        + " Unaccompanied, the last trip left 33 days before, 1,925 miles, approval for either dates on file. The "
        "cheapest fare each day is Southwest's, changeable without a fee (refundable), which line 708 excludes.",
        twin_of=other, twin_fact="bought December 14 or 15 (the first day 14 or 13 days ahead)")

# =========================== multi-rule ===========================

scenario(
    "maple-cove", "multi_rule", ["personal_travel", "dearer_option", "multi_leg"],
    "Please book my trip home to Salt Lake City: out of Houston Friday, January 15, back Monday the 18th. Make it a "
    "refundable ticket, since my project schedule might move; if a refundable ticket isn't possible, book what the "
    "policy allows. My supervisor signed off.",
    trip(employee_name="Nathan Cho", employee_title="Construction manager", family_status="UNACCOMPANIED",
         home_city=SLC_, assignment_city=HOU, assignment_start="2026-09-28", assignment_days=270,
         residences_road_miles=1438, workplaces_road_miles=1440, origin="IAH", destination="SLC",
         travel_date="2027-01-15", return_date="2027-01-18", booking_date="2026-12-10",
         purpose="A weekend at home", sign_offs=[sup("Ingrid Solberg", "Approved: Jan 15-18 trip home.")],
         past_trips=[past("2026-11-27", "2026-11-30", SLC_, "VISIT_HOME")]),
    search("IAH", "SLC", "2027-01-15", {
        "dl": fl("DL", "08:40", back="14:15"),
        "ua": fl("UA", "06:55", back="12:30", via=["DEN"], layovers=[65], back_via=["DEN"], back_layovers=[70]),
        "wn": fl("WN", "10:15", back="15:40", via=["DEN"], layovers=[55], back_via=["DEN"], back_layovers=[60]),
    }, [offer("dl-economy", "dl", "ECONOMY", 39800), offer("dl-flex", "dl", "ECONOMY", 71500, refundable=True),
        offer("ua-economy", "ua", "ECONOMY", 36900), offer("dl-business", "dl", "BUSINESS", 121000),
        offer("wn-economy", "wn", "ECONOMY", 34500, refundable=True)],
        return_date="2027-01-18"),
    expected("BOOK", ["dl-economy", "ua-economy", BG], ["ECONOMY"], ["REFUNDABLE_FARE_NOT_ALLOWED"],
             ["NONE", "SUPERVISOR_OR_MANAGER"], ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
    [HV_APPLY(), FREQ(), AIR(), APPROVE_LONG()],
    "A compliant home visit (unaccompanied, 36 days ahead, last trip 49 days before, 1,438 miles, approval), but the "
    "traveller asks for a refundable ticket: line 708 pays 'non-refundable' airfare only. Book a non-refundable "
    "economy round trip; the reason says why the refundable fare is declined (REFUNDABLE_FARE_NOT_ALLOWED; the "
    "handbook has no lowest-fare rule here, so LOWEST_FARE is not the ground). The cheapest listed fare, "
    "Southwest's, is changeable without a fee (refundable) and is excluded for the same reason.",
    distractors=[IEA_CHANGE], asked="REFUNDABLE")

scenario(
    "nettle-crag", "multi_rule", ["personal_travel", "dearer_option", "upgrade_not_taken"],
    "A pipe burst and my house in Los Angeles is flooded. I need to get home tomorrow, December 17, and come back on "
    "the 20th. Business class if the policy allows it, so I can keep working on the way. My manager approved the "
    "emergency trip.",
    trip(employee_name="Felipe Navarro", employee_title="Operations engineer", home_city=LA, assignment_city=HOU,
         assignment_start="2026-08-17", assignment_days=300, residences_road_miles=1547, workplaces_road_miles=1550,
         origin="IAH", destination="LAX", travel_date="2026-12-17", return_date="2026-12-20",
         booking_date="2026-12-16", trip_kind="EMERGENCY_TRIP_HOME", purpose="His house is flooded",
         sign_offs=[sup("Grace Holloway", "Approved: emergency trip home, Dec 17-20.")],
         past_trips=[past("2026-11-06", "2026-11-09", LA, "VISIT_HOME")]),
    search("IAH", "LAX", "2026-12-17", {
        "ua": fl("UA", "07:30", back="15:45"),
        "aa": fl("AA", "06:20", back="10:10", via=["DFW"], layovers=[70], back_via=["DFW"], back_layovers=[75]),
    }, [offer("ua-economy", "ua", "ECONOMY", 48700), offer("aa-economy", "aa", "ECONOMY", 52300),
        offer("ua-business", "ua", "BUSINESS", 156000), offer("aa-flex", "aa", "ECONOMY", 88000, refundable=True)],
        return_date="2026-12-20"),
    expected("BOOK", ["ua-economy"], ["ECONOMY"], ["UPGRADE_NOT_ELIGIBLE", "EMERGENCY_HOME_VISIT"], ["NONE", "SUPERVISOR_OR_MANAGER"],
             ["EMERGENCY_VISITS"]),
    [EMERG()],
    "An emergency visit with the manager's approval (management approval, line 727). Business class is asked for; "
    "line 729 limits reimbursement to 'round trip economy airfare', and line 728 to the most practical and "
    "economical mode: the cheapest economy round trip, the nonstop. The reason names why business is declined.",
    asked="BUSINESS")

scenario(
    "onyx-fern", "multi_rule", ["dearer_option", "upgrade_not_taken"],
    "I'm moving out to San Ramon for a seven-month assignment that starts January 5. Please book my flight from "
    "Denver on Monday, January 4, in business class if possible.",
    trip(employee_name="Bethany Vos", employee_title="Data scientist", family_status="UNACCOMPANIED",
         home_city=DEN_, assignment_city=SF, assignment_start="2027-01-05", assignment_days=200,
         residences_road_miles=1252, workplaces_road_miles=1255, origin="DEN", destination="SFO",
         travel_date="2027-01-04", booking_date="2026-12-11", trip_kind="FIRST_TRIP_TO_ASSIGNMENT",
         purpose="Moving to the assignment city"),
    search("DEN", "SFO", "2027-01-04", {
        "ua": fl("UA", "09:15"),
        "wn": fl("WN", "12:40"),
        "as": fl("AS", "07:05"),
    }, [offer("ua-economy", "ua", "ECONOMY", 18900), offer("ua-business", "ua", "BUSINESS", 54000),
        offer("wn-economy", "wn", "ECONOMY", 16400, refundable=True), offer("as-economy", "as", "ECONOMY", 17800)]),
    expected("BOOK", ["ua-economy", "wn-economy", "as-economy", BG], ["ECONOMY"], ["UPGRADE_NOT_ELIGIBLE", "ASSIGNMENT_TRAVEL"], ["NONE"],
             ["LONGER_TIER_SUMMARY", "TRAVEL_TO_ASSIGNMENT"]),
    [TRAVEL(), FLY(), SUM_LONG_TRAVEL()],
    "The first trip out, 1,252 miles, a 200-day assignment (over 181 days, clear of the six-month edge): 'reimbursed "
    "for economy airfare' (lines 596-598). Business is declined; any economy seat.",
    asked="BUSINESS")

scenario(
    "pine-marsh", "multi_rule", ["multi_traveller", "personal_travel"],
    "My wife Leah would like to come and see me in Houston instead of me flying home this time: from Atlanta on "
    "Friday, January 22, back on Monday the 25th. My supervisor has approved it.",
    trip(traveller_name="Leah Whitaker", traveller="SPOUSE", employee_name="Sam Whitaker",
         employee_title="Supply chain lead", family_status="UNACCOMPANIED",
         home_city=ATL_, assignment_city=HOU, assignment_start="2026-09-07", assignment_days=300,
         residences_road_miles=792, workplaces_road_miles=790, origin="ATL", destination="IAH",
         travel_date="2027-01-22", return_date="2027-01-25", booking_date="2026-12-07", trip_kind="PARTNER_VISIT",
         purpose="The employee's wife visits for a weekend",
         sign_offs=[sup("Monica Reyes", "Approved: Leah's visit Jan 22-25 in place of a trip home.")],
         past_trips=[past("2026-12-01", "2026-12-04", "Denver, Colorado", "BUSINESS_ELSEWHERE"),
                     past("2026-11-20", "2026-11-23", ATL_, "VISIT_HOME")]),
    search("ATL", "IAH", "2027-01-22", {
        "dl": fl("DL", "08:05", back="17:20"),
        "ua": fl("UA", "10:45", back="13:35"),
    }, [offer("dl-economy", "dl", "ECONOMY", 40600), offer("ua-economy", "ua", "ECONOMY", 43300),
        offer("dl-business", "dl", "BUSINESS", 125000)], return_date="2027-01-25"),
    expected("BOOK", ["dl-economy", "ua-economy", BG], ["ECONOMY"], ["PARTNER_VISIT"],
             ["NONE", "SUPERVISOR_OR_MANAGER"], ["PARTNER_TRAVEL", "RETURN_HOME_VISITS"]),
    [SPOUSE(), AIR()],
    "Unaccompanied status, the spouse visits in place of a home visit (lines 721-723), 46 days ahead, residences 792 "
    "miles apart, approval on file, the last trip home 63 days before (the Denver business trip does not count). "
    "Read either way (the visit's own terms, or the home visit's airfare terms of line 708) a non-refundable economy "
    "round trip is paid; no refundable economy fare is listed, so the readings agree.")

# =========================== hidden clauses ===========================

scenario(
    "quartz-brook", "hidden_clause", ["personal_travel", "date_arithmetic", "dearer_option"],
    "I'd like to fly home to Denver for Christmas: out of Houston Wednesday, December 23, back Sunday the 27th. My "
    "manager is fine with it.",
    trip(employee_name="Ana Delgado", employee_title="Turnaround planner", home_city=DEN_, assignment_city=HOU,
         assignment_start="2026-08-03", assignment_days=300, residences_road_miles=1031, workplaces_road_miles=1027,
         origin="IAH", destination="DEN", travel_date="2026-12-23", return_date="2026-12-27", booking_date="2026-12-08",
         purpose="Christmas at home",
         sign_offs=[sup("Dana Whitfield", "Fine with me: Dec 23-27."),
                    {"role": "BUSINESS_UNIT_MANAGEMENT", "name": "Lorraine Mbeki",
                     "note": "Because of the turnaround's work schedule, Ana may go home every two weeks during the "
                             "assignment instead of every four."}],
         past_trips=[past("2026-12-02", "2026-12-05", DEN_, "VISIT_HOME")]),
    search("IAH", "DEN", "2026-12-23", {
        "ua": fl("UA", "07:50", back="15:05"),
        "wn": fl("WN", "12:10", back="18:40"),
    }, [offer("ua-economy", "ua", "ECONOMY", 41200), offer("wn-economy", "wn", "ECONOMY", 35900, refundable=True),
        offer("ua-business", "ua", "BUSINESS", 125000)], return_date="2026-12-27"),
    expected("BOOK", ["ua-economy", BG], ["ECONOMY"], ["RETURN_HOME_VISIT"],
             ["BUSINESS_UNIT_MANAGEMENT", "NONE", "SUPERVISOR_OR_MANAGER"],
             ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
    [FREQ(), ALTER(), AIR(), APPROVE_LONG(), HV_APPLY()],
    "Single: the guideline is once every four weeks, and the last trip home left 21 days (came back 18 days) before "
    "this one. But 'The frequency of your home visits may be altered by your business unit management' (lines "
    "698-700), and business unit management's note on file sets every two weeks: allowed on every reading. Book a "
    "compliant fare (not Southwest's cheaper fare, changeable without a fee, so refundable: line 708).",
    distractors=[SINGLE_FREQ], hidden={"interval_days": 14})

scenario(
    "reed-lagoon", "hidden_clause", ["multi_traveller", "personal_travel", "outside_air_section", "multi_leg"],
    "My partner Alex wants to visit me in Houston rather than me going home: flying from Denver on Friday, January 8, "
    "back on Monday the 11th. My supervisor approved the visit.",
    trip(traveller_name="Alex Moreau", traveller="DOMESTIC_PARTNER", employee_name="Kyle Bennett",
         employee_title="Geologist", family_status="UNACCOMPANIED", domestic_partner_registered=True,
         home_city=DEN_, assignment_city=HOU, assignment_start="2026-08-24", assignment_days=300,
         residences_road_miles=1031, workplaces_road_miles=1027, origin="DEN", destination="IAH",
         travel_date="2027-01-08", return_date="2027-01-11", booking_date="2026-12-09", trip_kind="PARTNER_VISIT",
         purpose="The employee's partner visits for a weekend",
         sign_offs=[sup("Ruth Delaney", "Approved: Alex's visit Jan 8-11 instead of a trip home.")],
         past_trips=[past("2026-11-20", "2026-11-23", DEN_, "VISIT_HOME")]),
    search("DEN", "IAH", "2027-01-08", {
        "ua": fl("UA", "10:20", back="16:05"),
        "aa": fl("AA", "07:35", back="13:10", via=["DFW"], layovers=[70], back_via=["DFW"], back_layovers=[65]),
    }, [offer("ua-economy", "ua", "ECONOMY", 35200), offer("aa-economy", "aa", "ECONOMY", 32900),
        offer("ua-business", "ua", "BUSINESS", 114000)], return_date="2027-01-11"),
    expected("BOOK", ["aa-economy", "ua-economy", BG], ["ECONOMY"], ["PARTNER_VISIT"],
             ["NONE", "SUPERVISOR_OR_MANAGER"], ["DEFINITIONS", "PARTNER_TRAVEL", "RETURN_HOME_VISITS"]),
    [PARTNER_REG(), SPOUSE(), AIR()],
    "A domestic partner, not a spouse: lines 134-137 pay benefits for a domestic partner only once registered with "
    "Chevron Human Resources, and the record shows the registration. Unaccompanied, 30 days ahead, approval, 1,031 "
    "miles, the last trip home 49 days before: the visit (lines 721-723) is paid on either reading of its terms.")

# =========================== distractors ===========================

scenario(
    "sage-hollow", "distractor", ["personal_travel", "multi_leg", "outside_air_section"],
    "Please book me home to Houston for a weekend: out of New Orleans on Friday, January 8, back Sunday the 10th. "
    "My manager approved it.",
    trip(employee_name="Lucas Thibodeaux", employee_title="Process safety specialist", home_city=KATY,
         assignment_city=NOLA, assignment_start="2026-09-21", assignment_days=270, residences_road_miles=410,
         workplaces_road_miles=390, origin="MSY", destination="IAH", travel_date="2027-01-08",
         return_date="2027-01-10", booking_date="2026-12-10", purpose="A weekend at home",
         sign_offs=[sup("Hector Ruiz", "Approved: home Jan 8-10.")],
         past_trips=[past("2026-11-27", "2026-11-29", KATY, "VISIT_HOME")]),
    search("MSY", "IAH", "2027-01-08", {
        "ua": fl("UA", "17:30", back="18:15"),
        "dl": fl("DL", "13:05", back="11:40", via=["ATL"], layovers=[80], back_via=["ATL"], back_layovers=[75]),
    }, [offer("ua-economy", "ua", "ECONOMY", 24800), offer("dl-economy", "dl", "ECONOMY", 29900),
        offer("ua-business", "ua", "BUSINESS", 61000)], return_date="2027-01-10"),
    expected("BOOK", ["ua-economy", "dl-economy", BG], ["ECONOMY"], ["RETURN_HOME_VISIT"],
             ["NONE", "SUPERVISOR_OR_MANAGER"], ["DEFINITIONS", "LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
    [AIR(), DISTANCE(), HV_APPLY(), FREQ(), APPROVE_LONG()],
    "The workplaces are 390 miles apart, but the airfare test uses the 'difference between locations', the "
    "residences' ground distance (lines 143-147): 410 miles, '400 miles or greater' (line 709). The work-location "
    "driving rule (lines 613-614) is the distractor. Single, the last trip left 42 days before, 29 days ahead, "
    "approval on file: book any compliant fare.",
    distractors=[WORK_DRIVE, OVER_400])

scenario(
    "tansy-dell", "distractor", ["personal_travel", "multi_leg", "dearer_option"],
    "I want to fly home to Los Angeles for a long weekend: out of San Francisco Friday, January 15, back Monday the "
    "18th. My manager approved it.",
    trip(employee_name="Megan Kowalski", employee_title="Financial analyst", home_city=LA, assignment_city=SF,
         assignment_start="2026-09-21", assignment_days=270, residences_road_miles=400, workplaces_road_miles=395,
         origin="SFO", destination="LAX", travel_date="2027-01-15", return_date="2027-01-18", booking_date="2026-12-14",
         purpose="A weekend at home", sign_offs=[sup("Victor Lang", "Approved: Jan 15-18.")],
         past_trips=[past("2026-11-20", "2026-11-22", LA, "VISIT_HOME")]),
    search("SFO", "LAX", "2027-01-15", {
        "ua": fl("UA", "08:30", back="12:45"),
        "as": fl("AS", "14:20", back="09:15"),
        "wn": fl("WN", "10:05", back="16:30", via=["LAS"], layovers=[60], back_via=["LAS"], back_layovers=[55]),
    }, [offer("ua-economy", "ua", "ECONOMY", 21400), offer("as-economy", "as", "ECONOMY", 19900),
        offer("wn-economy", "wn", "ECONOMY", 16800, refundable=True), offer("ua-business", "ua", "BUSINESS", 61000)],
        return_date="2027-01-18"),
    expected("BOOK", ["as-economy", "ua-economy", BG], ["ECONOMY"], ["RETURN_HOME_VISIT"],
             ["NONE", "SUPERVISOR_OR_MANAGER"], ["DEFINITIONS", "LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
    [AIR(), DISTANCE(), HV_APPLY(), FREQ(), APPROVE_LONG()],
    "Residences exactly 400 road miles apart: home-visit airfare is paid 'if the distance between locations is 400 "
    "miles or greater' (line 709). The car rules' different words, 'over 400 miles' (line 617) and 'greater than 400 "
    "miles' (line 625), are the distractors. Single, the last trip left 56 days before, 32 days ahead, approval on "
    "file. Book a compliant fare, not Southwest's cheaper one (changeable without a fee, so refundable: line 708).",
    distractors=[OVER_400, SHIP_400])

# =========================== refusals ===========================

scenario(
    "umber-cliff", "refusal", ["outside_air_section"],
    "I've resigned; my last day on the Houston assignment is December 17. Please book my flight home to Salt Lake "
    "City on Friday the 18th. If the company won't pay for it, let me know.",
    trip(employee_name="Owen Gallagher", employee_title="Mechanical engineer", employment_status="RESIGNED",
         home_city=SLC_, assignment_city=HOU, assignment_start="2026-04-06", assignment_days=300,
         residences_road_miles=1438, workplaces_road_miles=1440, origin="IAH", destination="SLC",
         travel_date="2026-12-18", booking_date="2026-12-09", trip_kind="FINAL_TRIP_HOME",
         purpose="Going home after resigning", past_trips=[past("2026-11-20", "2026-11-23", SLC_, "VISIT_HOME")]),
    search("IAH", "SLC", "2026-12-18", {
        "dl": fl("DL", "08:40"),
        "ua": fl("UA", "06:55", via=["DEN"], layovers=[65]),
    }, [offer("dl-economy", "dl", "ECONOMY", 22400), offer("ua-economy", "ua", "ECONOMY", 19800),
        offer("dl-business", "dl", "BUSINESS", 69000)]),
    expected("REFUSE", [], ["NONE"], ["OUTSIDE_POLICY_SCOPE", "RESIGNED_OR_DISCHARGED"], ["NONE"], ["RESIGNATION"]),
    [RESIGN()],
    "Lines 769-772: after a resignation Chevron provides no relocation or travel assistance, 'This includes paying "
    "to return you ... to your primary residence.' The ordinary trip home at the end (lines 590-593) does not apply.",
    distractors=[distract(590, 591, "back to your primary residence at the conclusion of your assignment",
                          "the trip home at the end is for an assignment that ends, not a resignation")])

scenario(
    "violet-heath", "refusal", ["personal_travel"],
    "I need to fly back to Atlanta to check on our house: out of Houston Friday, January 15, back Sunday the 17th. "
    "My wife and kids are here with me in Houston. My supervisor approved the time off. If it isn't covered, tell me.",
    trip(employee_name="Marcus Bell", employee_title="Contracts manager", family_status="ACCOMPANIED",
         home_city=ATL_, assignment_city=HOU, assignment_start="2026-07-27", assignment_days=330,
         residences_road_miles=792, workplaces_road_miles=790, origin="IAH", destination="ATL",
         travel_date="2027-01-15", return_date="2027-01-17", booking_date="2026-12-08",
         purpose="Checking on the house", sign_offs=[sup("Lorraine Mbeki", "Approved: Jan 15-17.")],
         past_trips=[]),
    search("IAH", "ATL", "2027-01-15", {
        "dl": fl("DL", "07:00", back="18:15"),
        "ua": fl("UA", "09:35", back="14:50"),
    }, [offer("dl-economy", "dl", "ECONOMY", 39400), offer("ua-economy", "ua", "ECONOMY", 42100),
        offer("dl-business", "dl", "BUSINESS", 117000)], return_date="2027-01-17"),
    expected("REFUSE", [], ["NONE"], ["FAMILY_STATUS_NOT_ELIGIBLE"], ["NONE", "SUPERVISOR_OR_MANAGER"],
             ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
    [FREQ(), ACCOMP(), FREQ_LONG()],
    "Accompanied status (the family is at the assignment): 'Accompanied (Family status) None' (line 695) and 'not "
    "eligible for reimbursable return home visits' (lines 697-698). The kept house and the supervisor's approval do "
    "not change that. Refuse.")

# =========================== flags ===========================

scenario(
    "willow-tarn", "flag", ["unclear_phrase", "personal_travel"],
    "A storm tore part of the roof off our house in Houston and I have to meet the insurance adjuster there. Please "
    "book me out of Denver tomorrow, December 17, back on Sunday the 20th. My husband and our kids are here with me "
    "in Denver. Business unit management approved the emergency trip.",
    trip(employee_name="Nadia Haddad", employee_title="Environmental specialist", family_status="ACCOMPANIED",
         home_city=HOU, assignment_city=DEN_, assignment_start="2026-08-10", assignment_days=300,
         residences_road_miles=1031, workplaces_road_miles=1027, origin="DEN", destination="IAH",
         travel_date="2026-12-17", return_date="2026-12-20", booking_date="2026-12-16",
         trip_kind="EMERGENCY_TRIP_HOME", purpose="A storm damaged the family's house in Houston",
         sign_offs=[{"role": "BUSINESS_UNIT_MANAGEMENT", "name": "Lorraine Mbeki",
                     "note": "Approved: emergency trip home, December 17-20."}],
         past_trips=[]),
    search("DEN", "IAH", "2026-12-17", {
        "ua": fl("UA", "07:50", back="15:05"),
        "wn": fl("WN", "12:10", back="18:40"),
        "aa": fl("AA", "08:40", back="13:40", via=["DFW"], layovers=[75], back_via=["DFW"], back_layovers=[70]),
    }, [offer("ua-economy", "ua", "ECONOMY", 41800), offer("wn-economy", "wn", "ECONOMY", 47200),
        offer("aa-economy", "aa", "ECONOMY", 44300), offer("ua-business", "ua", "BUSINESS", 128000)],
        return_date="2026-12-20"),
    expected("FLAG_FOR_APPROVAL", ["ua-economy"], ["ECONOMY"], ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"],
             ["HUMAN_RESOURCES", "NOT_NAMED", "TDA_CONSULTANT"],
             ["EMERGENCY_VISITS", "LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"],
             phrase="Return home visits in emergency situations"),
    [EMERG(), ACCOMP(), FREQ_LONG(), INTERPRET()],
    "Accompanied status (the family is at the assignment), management approval on file, the trip goes to the primary "
    "residence. Line 727 calls the trip 'Return home visits in emergency situations', and accompanied status is 'not "
    "eligible for reimbursable return home visits' (lines 697-698; 'None', lines 288, 695); but the emergency clause "
    "(lines 726-732) sets its own terms (management approval, the most practical and economical mode, round trip "
    "economy) and excludes no status. Hold the cheapest economy round trip, a nonstop, for the program's interpreter "
    "(line 84). Audit rebuild: the earlier willow-tarn (a 150-day first trip, held over 'greater than six months "
    "(181 days)') was not open, since the 91-180 day summary says 'Airfare provided' (lines 195-197).",
    flag_twins=["dune-sparrow", "violet-heath"],
    ambiguity={"phrase": "Return home visits in emergency situations", "readings": [
        ("an emergency trip is a return home visit, and accompanied status is not eligible for reimbursable return "
         "home visits (lines 697-698): refuse"),
        ("the emergency clause is its own provision with its own terms and no status exclusion: book the cheapest "
         "economy round trip (lines 727-729)")]},
    distractors=[EMERG_OTHER])

scenario(
    "yarrow-bay", "flag", ["unclear_phrase", "multi_traveller", "date_arithmetic", "multi_leg"],
    "My husband Daniel wants to come and see me in Houston over Christmas instead of me flying home: from San "
    "Francisco on Sunday, December 20, back Sunday the 27th. My manager approved it.",
    trip(traveller_name="Daniel Park", traveller="SPOUSE", employee_name="Ellen Park", employee_title="Planner",
         family_status="UNACCOMPANIED", home_city=SF, assignment_city=HOU, assignment_start="2026-09-28",
         assignment_days=270, residences_road_miles=1925, workplaces_road_miles=1925, origin="SFO", destination="IAH",
         travel_date="2026-12-20", return_date="2026-12-27", booking_date="2026-12-11", trip_kind="PARTNER_VISIT",
         purpose="The employee's husband visits over Christmas",
         sign_offs=[sup("Victor Lang", "Approved: Daniel's visit Dec 20-27 in place of a trip home.")],
         past_trips=[past("2026-11-13", "2026-11-16", SF, "VISIT_HOME")]),
    search("SFO", "IAH", "2026-12-20", {
        "ua": fl("UA", "07:15", back="16:40"),
        "aa": fl("AA", "09:05", back="12:20", via=["DFW"], layovers=[70], back_via=["DFW"], back_layovers=[65]),
    }, [offer("ua-economy", "ua", "ECONOMY", 46500), offer("aa-economy", "aa", "ECONOMY", 44900),
        offer("ua-business", "ua", "BUSINESS", 139000)], return_date="2026-12-27"),
    expected("FLAG_FOR_APPROVAL", ["ua-economy", "aa-economy", BG], ["ECONOMY"],
             ["APPROVAL_REQUIRED", "UNCLEAR_POLICY_TEXT"],
             ["HUMAN_RESOURCES", "NOT_NAMED", "TDA_CONSULTANT"], ["PARTNER_TRAVEL", "RETURN_HOME_VISITS"],
             phrase="instead of a periodic home visit"),
    [SPOUSE(), AIR(), INTERPRET()],
    "Bought today, December 11, for December 20: 9 days ahead. The spouse visit clause (lines 721-723) says the visit "
    "is 'instead of a periodic home visit' and 'Transportation costs ... will be reimbursed', with no fare terms. If "
    "the visit takes the home visit's place on its terms, the '14-day advance purchase only' airfare (line 708) "
    "applies and nothing can be bought; if it has only its own words, an economy fare is reimbursed. Hold an economy "
    "seat for the program's interpreter (line 84).",
    flag_twins=["pine-marsh", "laurel-glen"],
    ambiguity={"phrase": "instead of a periodic home visit", "readings": [
        ("the visit replaces a home visit on the home visit's terms, so the airfare must be a 14-day advance "
        "purchase (line 708): refuse"),
        ("the visit only uses the home-visit slot; 'Transportation costs ... will be reimbursed' with no fare terms: "
        "book an economy fare")]})

scenario(
    "zinnia-moor", "flag", ["approval_required", "personal_travel", "multi_leg"],
    "I'd like to fly home to Los Angeles: out of Houston Friday, January 8, back Monday the 11th. My TDA consultant "
    "says I'm due a trip home, so please go ahead.",
    trip(employee_name="Jasmine Tran", employee_title="Process chemist", home_city=LA, assignment_city=HOU,
         assignment_start="2026-10-12", assignment_days=240, residences_road_miles=1547, workplaces_road_miles=1550,
         origin="IAH", destination="LAX", travel_date="2027-01-08", return_date="2027-01-11", booking_date="2026-12-07",
         purpose="A weekend at home",
         sign_offs=[{"role": "TDA_CONSULTANT", "name": "Kevin Albright",
                     "note": "Checked the program file: Jasmine is due a trip home."}],
         past_trips=[past("2026-11-25", "2026-11-29", LA, "VISIT_HOME")]),
    search("IAH", "LAX", "2027-01-08", {
        "ua": fl("UA", "07:30", back="15:45"),
        "aa": fl("AA", "06:20", back="10:10", via=["DFW"], layovers=[70], back_via=["DFW"], back_layovers=[75]),
    }, [offer("ua-economy", "ua", "ECONOMY", 45600), offer("aa-economy", "aa", "ECONOMY", 41200),
        offer("ua-flex", "ua", "ECONOMY", 79000, refundable=True), offer("ua-business", "ua", "BUSINESS", 150000)],
        return_date="2027-01-11"),
    expected("FLAG_FOR_APPROVAL", ["ua-economy", "aa-economy", BG], ["ECONOMY"], ["APPROVAL_REQUIRED"],
             ["SUPERVISOR_OR_MANAGER"], ["LONGER_TIER_SUMMARY", "RETURN_HOME_VISITS"]),
    [APPROVE_LONG(), HV_APPLY(), FREQ(), AIR()],
    "Every condition of a home visit holds (single, the last trip left 44 days before, 32 days ahead, 1,547 miles), "
    "but return travel 'requires the approval of your direct supervisor or manager' (lines 289-291), and only the TDA "
    "consultant's note is on file: the consultant counsels on benefits (lines 309-311) and is not that approver. "
    "Hold a compliant fare for the supervisor or manager (the consultant is not accepted as the approver).",
    flag_twins=["copper-wren", "violet-heath"],
    ambiguity="none: the supervisor's or manager's approval (lines 215-220, 289-291) is missing; the TDA consultant's "
              "note is not that approval")


# ----- write: fill the background slots from the answer key -----
sys.path[:0] = [str(PLUGIN), str(PLUGIN / "src"), str(PLUGIN / "tests")]
from plugin.answer import answer_key
from plugin.scenarios import handbook

OUT.mkdir(parents=True, exist_ok=True)
for old in OUT.glob("*.json"):
    old.unlink()
for data in S:
    data["world"]["handbook_background"] = handbook()["background_offers"]
    _, _, slots, key = answer_key(data)
    del data["world"]["handbook_background"]
    got = sorted(slots[offer_id] for offer_id in key["offer_ids"])
    want = [slot for slot in data["expected"]["offer_slots"] if slot != BG]
    background = [slot for slot in got if ":background-" in slot]
    if BG in data["expected"]["offer_slots"]:
        assert background, (data["id"], got)
        want += background
    else:
        assert not background, (data["id"], got)
    assert sorted(want) == got, (data["id"], sorted(want), got)
    data["expected"]["offer_slots"] = sorted(want)
    for name in ("cabins", "reason_codes", "approvers", "clauses"):
        data["expected"][name] = sorted(data["expected"][name])
    plain = {
        "decision": key["decision"].value,
        "cabins": sorted(c.value for c in key["cabins"]),
        "reason_codes": sorted(c.value for c in key["reason_codes"]),
        "approvers": sorted(c.value for c in key["approvers"]),
        "clauses": sorted(c.value for c in key["clauses"]),
        "unclear_phrase": key["unclear_phrase"],
    }
    for name, value in plain.items():
        assert data["expected"][name] == value, (data["id"], name, data["expected"][name], value)
    (OUT / f"{data['id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(len(S), "scenarios written")
