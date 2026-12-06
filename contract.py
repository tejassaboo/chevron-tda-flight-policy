"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only.

The first part is the original-handbook template's shared contract and is the same in every plugin made from
it. The HANDBOOK-SPECIFIC part in the middle is filled per handbook: the scenario ids, the closed lists of
approvers and sections, and the trip record; the shared inputs and outputs after it refer to those names.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output

# ---------------------------------------------------------------------------------------------------------
# SHARED (template): keep identical across plugins, except the agent task's id in Task.BOOK_FLIGHT.
# ---------------------------------------------------------------------------------------------------------


class Tool(Enum):
    BOOKING_REQUIREMENTS = "booking_requirements"
    GET_TRIP = "get_trip"
    SEARCH_FLIGHTS = "search_flights"
    SOLVE_BOOKING = "solve_booking"


class Task(Enum):
    BOOKING_REQUIREMENTS = "booking-requirements"
    SEARCH_FLIGHTS = "search-flights"
    BOOK_FLIGHT = "book-chevron-tda-flight"


class Decision(Enum):
    BOOK = "BOOK"
    REFUSE = "REFUSE"
    FLAG_FOR_APPROVAL = "FLAG_FOR_APPROVAL"


class Cabin(Enum):
    ECONOMY = "ECONOMY"
    PREMIUM_ECONOMY = "PREMIUM_ECONOMY"
    BUSINESS = "BUSINESS"
    FIRST = "FIRST"
    NONE = "NONE"


class ReasonCode(Enum):
    """Why the decision was made. The list is shared by every handbook plugin, so it also holds reasons
    that a given handbook never uses."""

    LOWEST_FARE = "LOWEST_FARE"
    UPGRADE_NOT_ELIGIBLE = "UPGRADE_NOT_ELIGIBLE"
    CLIENT_REIMBURSABLE = "CLIENT_REIMBURSABLE"
    UPGRADE_WITHIN_FARE_MARGIN = "UPGRADE_WITHIN_FARE_MARGIN"
    MEDICAL_NEED = "MEDICAL_NEED"
    COST_SAVINGS = "COST_SAVINGS"
    NO_ECONOMY_SEATS_URGENT = "NO_ECONOMY_SEATS_URGENT"
    TRAVELER_PAYS_UPGRADE = "TRAVELER_PAYS_UPGRADE"
    LONG_FLIGHT_APPROVED = "LONG_FLIGHT_APPROVED"
    LONG_FLIGHT_CONDITION_NOT_MET = "LONG_FLIGHT_CONDITION_NOT_MET"
    PREMIUM_ECONOMY_ALLOWED = "PREMIUM_ECONOMY_ALLOWED"
    UPGRADE_COST_NOT_NOMINAL = "UPGRADE_COST_NOT_NOMINAL"
    ALTERNATE_ROUTE_WITHIN_MARGIN = "ALTERNATE_ROUTE_WITHIN_MARGIN"
    ALTERNATE_ROUTE_TOO_EXPENSIVE = "ALTERNATE_ROUTE_TOO_EXPENSIVE"
    LOYALTY_PROGRAM_PREFERENCE = "LOYALTY_PROGRAM_PREFERENCE"
    COMPANION_NOT_COVERED = "COMPANION_NOT_COVERED"
    PERSONAL_TRAVEL_NOT_COVERED = "PERSONAL_TRAVEL_NOT_COVERED"
    OUTSIDE_POLICY_SCOPE = "OUTSIDE_POLICY_SCOPE"
    NO_COMPLIANT_OFFER = "NO_COMPLIANT_OFFER"
    APPROVAL_REQUIRED = "APPROVAL_REQUIRED"
    UNCLEAR_POLICY_TEXT = "UNCLEAR_POLICY_TEXT"
    ADVANCE_PURCHASE_TOO_LATE = "ADVANCE_PURCHASE_TOO_LATE"
    DISTANCE_BELOW_MINIMUM = "DISTANCE_BELOW_MINIMUM"
    DRIVING_EXPECTED = "DRIVING_EXPECTED"
    RAIL_PREFERRED = "RAIL_PREFERRED"
    REFUNDABLE_FARE_NOT_ALLOWED = "REFUNDABLE_FARE_NOT_ALLOWED"
    PREFERRED_CARRIER_REQUIRED = "PREFERRED_CARRIER_REQUIRED"
    CONNECTION_TOO_LONG = "CONNECTION_TOO_LONG"
    OVERNIGHT_STOP_REQUIRED = "OVERNIGHT_STOP_REQUIRED"
    NATIONAL_CARRIER_REQUIRED = "NATIONAL_CARRIER_REQUIRED"
    SENIOR_ROLE_ENTITLEMENT = "SENIOR_ROLE_ENTITLEMENT"
    INTERNATIONAL_LONG_FLIGHT = "INTERNATIONAL_LONG_FLIGHT"
    TRAVELLER_LIMIT_PER_FLIGHT = "TRAVELLER_LIMIT_PER_FLIGHT"
    # HANDBOOK-SPECIFIC reason codes go below this line; keep every shared one above.
    RETURN_HOME_VISIT = "RETURN_HOME_VISIT"
    PARTNER_VISIT = "PARTNER_VISIT"
    EMERGENCY_HOME_VISIT = "EMERGENCY_HOME_VISIT"
    ASSIGNMENT_TRAVEL = "ASSIGNMENT_TRAVEL"
    TRIP_HOME_TOO_SOON = "TRIP_HOME_TOO_SOON"
    NO_DUPLICATE_HOUSING = "NO_DUPLICATE_HOUSING"
    FAMILY_STATUS_NOT_ELIGIBLE = "FAMILY_STATUS_NOT_ELIGIBLE"
    PARTNER_NOT_REGISTERED = "PARTNER_NOT_REGISTERED"
    RESIGNED_OR_DISCHARGED = "RESIGNED_OR_DISCHARGED"
    # Decoys: codes for rules of other handbooks that this one lacks, so the list hints at none of its own rules.
    FLY_AMERICA_US_CARRIER_REQUIRED = "FLY_AMERICA_US_CARRIER_REQUIRED"
    OPEN_SKIES_AGREEMENT = "OPEN_SKIES_AGREEMENT"
    CREATIVE_TICKETING = "CREATIVE_TICKETING"
    DENIED_BOARDING_NOT_ALLOWED = "DENIED_BOARDING_NOT_ALLOWED"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "CHANCELLOR_WRITTEN_AUTHORIZATION"
    DOUBLE_BOOKING_PROHIBITED = "DOUBLE_BOOKING_PROHIBITED"
    PRIVATE_AIRCRAFT_NOT_APPROVED = "PRIVATE_AIRCRAFT_NOT_APPROVED"
    SAME_CLASS_AS_CUSTOMER = "SAME_CLASS_AS_CUSTOMER"
    CANDIDATE_TRIP_NOT_COVERED = "CANDIDATE_TRIP_NOT_COVERED"


class TripType(Enum):
    ONE_WAY = "ONE_WAY"
    ROUND_TRIP = "ROUND_TRIP"


class Topic(Enum):
    ALL = "ALL"
    FIELDS = "FIELDS"
    AIRPORTS = "AIRPORTS"


CODE = "An IATA airport code, e.g. JFK"


@dataclass
class Airport(Output):
    code: Annotated[str, CODE]
    name: Annotated[str, "The airport's name"]
    city: Annotated[str, "The city it serves"]
    country: Annotated[str, "Its country, as an ISO code"]


@dataclass
class Segment(Output):
    flight_number: Annotated[str, "The airline's flight number, e.g. BA 117"]
    origin: Annotated[str, CODE]
    destination: Annotated[str, CODE]
    depart_local: Annotated[str, "When it leaves: YYYY-MM-DD HH:MM, local time at that airport"]
    arrive_local: Annotated[str, "When it lands: YYYY-MM-DD HH:MM, local time at that airport"]
    depart_utc: Annotated[str, "When it leaves: YYYY-MM-DD HH:MM, UTC"]
    arrive_utc: Annotated[str, "When it lands: YYYY-MM-DD HH:MM, UTC"]
    scheduled_minutes: Annotated[int, "Its scheduled time from departure to arrival, in minutes"]


@dataclass
class Offer(Output):
    offer_id: Annotated[str, "The offer's id, to submit when booking or holding it"]
    carrier: Annotated[str, "The airline"]
    trip_type: Annotated[TripType, "ONE_WAY, or ROUND_TRIP when the fare covers the flights out and back"]
    cabin: Annotated[Cabin, "The cabin sold on every flight of the offer"]
    fare_cents: Annotated[int, "The whole fare for one passenger, in cents of the search's currency"]
    seats_available: Annotated[bool, "False when this cabin is sold out on these flights: it is listed but cannot be bought"]
    refundable: Annotated[bool, "Whether the fare can be refunded or changed without a fee"]
    stops: Annotated[int, "Connections on the way out; zero for a nonstop"]
    segments: Annotated[list[Segment], "The flights out, in order"]
    layover_minutes: Annotated[list[int], "Minutes on the ground between consecutive flights out"]
    stopover_nights: Annotated[list[bool], "Per connection out: true when it is a ticketed stopover with a hotel night booked"]
    flying_minutes: Annotated[int, "The flights' scheduled minutes out added together, ground time left out"]
    elapsed_minutes: Annotated[int, "Minutes from the first departure out to the last arrival, ground time included"]
    return_segments: Annotated[list[Segment], "For a round trip, the flights back, in order; empty otherwise"]
    return_layover_minutes: Annotated[list[int], "Minutes on the ground between consecutive flights back"]
    return_stopover_nights: Annotated[list[bool], "Per connection back: true for a ticketed stopover with a hotel night"]
    return_flying_minutes: Annotated[int, "The flights' scheduled minutes back added together; zero one way"]
    return_elapsed_minutes: Annotated[int, "Minutes from the first departure back to the last arrival; zero one way"]


# ---------------------------------------------------------------------------------------------------------
# HANDBOOK-SPECIFIC: Chevron U.S. Temporary Domestic Assignment Program, up to 12 months (updated July 25, 2014).
# ---------------------------------------------------------------------------------------------------------


class Scenario(Enum):
    BASALT_HERON = "basalt-heron"
    CEDAR_POND = "cedar-pond"
    COPPER_WREN = "copper-wren"
    DUNE_SPARROW = "dune-sparrow"
    ELM_HARBOR = "elm-harbor"
    GARNET_MESA = "garnet-mesa"
    HAZEL_BLUFF = "hazel-bluff"
    INDIGO_CREEK = "indigo-creek"
    JUNIPER_KNOLL = "juniper-knoll"
    KELP_SHOAL = "kelp-shoal"
    LAUREL_GLEN = "laurel-glen"
    MAPLE_COVE = "maple-cove"
    NETTLE_CRAG = "nettle-crag"
    ONYX_FERN = "onyx-fern"
    PINE_MARSH = "pine-marsh"
    QUARTZ_BROOK = "quartz-brook"
    REED_LAGOON = "reed-lagoon"
    SAGE_HOLLOW = "sage-hollow"
    TANSY_DELL = "tansy-dell"
    UMBER_CLIFF = "umber-cliff"
    VIOLET_HEATH = "violet-heath"
    WILLOW_TARN = "willow-tarn"
    YARROW_BAY = "yarrow-bay"
    ZINNIA_MOOR = "zinnia-moor"


class Approver(Enum):
    """Roles that may sign off. NONE: the decision relies on no one's sign-off, given or awaited (one for
    something else may be on file). NOT_NAMED: one is needed, but the handbook names no role."""

    NONE = "NONE"
    NOT_NAMED = "NOT_NAMED"
    SUPERVISOR_OR_MANAGER = "SUPERVISOR_OR_MANAGER"
    BUSINESS_UNIT_MANAGEMENT = "BUSINESS_UNIT_MANAGEMENT"
    TDA_CONSULTANT = "TDA_CONSULTANT"
    HUMAN_RESOURCES = "HUMAN_RESOURCES"
    GLOBAL_RELOCATION = "GLOBAL_RELOCATION"
    TRAVEL_MANAGER = "TRAVEL_MANAGER"
    DEPARTMENT_HEAD = "DEPARTMENT_HEAD"
    CONTROLLER = "CONTROLLER"
    CHIEF_FINANCIAL_OFFICER = "CHIEF_FINANCIAL_OFFICER"


class Clause(Enum):
    """The handbook's sections, by heading."""

    INTRODUCTION = "INTRODUCTION"
    DEFINITIONS = "DEFINITIONS"
    SHORTER_TIER_SUMMARY = "SHORTER_TIER_SUMMARY"
    LONGER_TIER_SUMMARY = "LONGER_TIER_SUMMARY"
    PROGRAM_ADMINISTRATION = "PROGRAM_ADMINISTRATION"
    ELIGIBILITY = "ELIGIBILITY"
    DEPENDENT_ELIGIBILITY = "DEPENDENT_ELIGIBILITY"
    RESIDENCY = "RESIDENCY"
    BREAK_IN_RESIDENCY = "BREAK_IN_RESIDENCY"
    DURATION = "DURATION"
    VACATION = "VACATION"
    EXPENSE_ADMINISTRATION = "EXPENSE_ADMINISTRATION"
    HOME_MAINTENANCE = "HOME_MAINTENANCE"
    RENTAL_SELECTION = "RENTAL_SELECTION"
    TRAVEL_TO_ASSIGNMENT = "TRAVEL_TO_ASSIGNMENT"
    TRANSPORTATION = "TRANSPORTATION"
    RETURN_HOME_VISITS = "RETURN_HOME_VISITS"
    PARTNER_TRAVEL = "PARTNER_TRAVEL"
    EMERGENCY_VISITS = "EMERGENCY_VISITS"
    END_OF_ASSIGNMENT = "END_OF_ASSIGNMENT"
    RESIGNATION = "RESIGNATION"
    EXTENSION = "EXTENSION"
    TAXABILITY = "TAXABILITY"


class Traveller(Enum):
    EMPLOYEE = "EMPLOYEE"
    SPOUSE = "SPOUSE"
    DOMESTIC_PARTNER = "DOMESTIC_PARTNER"


class TripKind(Enum):
    """FIRST_TRIP_TO_ASSIGNMENT: the move out to the assignment when it begins. FINAL_TRIP_HOME: the move back
    home when it ends. TRIP_HOME: the employee goes home and comes back. PARTNER_VISIT: the employee's spouse or
    domestic partner comes to the assignment city and goes home again. EMERGENCY_TRIP_HOME: the employee goes
    home and comes back because of an emergency."""

    FIRST_TRIP_TO_ASSIGNMENT = "FIRST_TRIP_TO_ASSIGNMENT"
    FINAL_TRIP_HOME = "FINAL_TRIP_HOME"
    TRIP_HOME = "TRIP_HOME"
    PARTNER_VISIT = "PARTNER_VISIT"
    EMERGENCY_TRIP_HOME = "EMERGENCY_TRIP_HOME"


class FamilyStatus(Enum):
    SINGLE = "SINGLE"
    UNACCOMPANIED = "UNACCOMPANIED"
    ACCOMPANIED = "ACCOMPANIED"


class HomeOccupancy(Enum):
    """HOUSEHOLD_ONLY: only the employee's own household (themselves, their spouse or partner, and dependents who
    lived there before the assignment was offered) lives there. RENTED_TO_TENANT: let to someone else. SOLD:
    no longer the employee's."""

    HOUSEHOLD_ONLY = "HOUSEHOLD_ONLY"
    RENTED_TO_TENANT = "RENTED_TO_TENANT"
    SOLD = "SOLD"


class EmploymentStatus(Enum):
    ACTIVE = "ACTIVE"
    RESIGNED = "RESIGNED"
    DISCHARGED_FOR_CAUSE = "DISCHARGED_FOR_CAUSE"


class PastTripPurpose(Enum):
    VISIT_HOME = "VISIT_HOME"
    BUSINESS_AT_PERMANENT_OFFICE = "BUSINESS_AT_PERMANENT_OFFICE"
    BUSINESS_ELSEWHERE = "BUSINESS_ELSEWHERE"
    VACATION = "VACATION"


@dataclass
class SignOff(Output):
    role: Annotated[Approver, "The role of the person who signed off"]
    name: Annotated[str, "Their name"]
    note: Annotated[str, "What they wrote, in their words"]


@dataclass
class PastTrip(Output):
    left: Annotated[str, "The day the employee left the assignment city, YYYY-MM-DD"]
    came_back: Annotated[str, "The day they were back in the assignment city, YYYY-MM-DD"]
    destination_city: Annotated[str, "Where they went"]
    purpose: Annotated[PastTripPurpose, "Why they went"]


@dataclass
class Trip(Output):
    traveller_name: Annotated[str, "Who flies"]
    traveller: Annotated[Traveller, "Who flies, as the employee on assignment or that employee's spouse or partner"]
    employee_name: Annotated[str, "The employee on assignment"]
    employee_title: Annotated[str, "Their job title"]
    employment_status: Annotated[EmploymentStatus, "The employee's employment, as of today"]
    family_status: Annotated[FamilyStatus, "The status the company assigned the employee for this assignment"]
    domestic_partner_registered: Annotated[
        bool, "Whether the employee's domestic partner is on record with the company's HR department; false when "
        "the employee has no domestic partner"
    ]
    home_city: Annotated[str, "Where the employee's home is, near their permanent workplace"]
    assignment_city: Annotated[str, "Where the employee is posted on assignment"]
    home_occupancy: Annotated[HomeOccupancy, "Who lives in the employee's home now"]
    named_on_home_mortgage_or_lease: Annotated[
        bool, "Whether the employee or their spouse or partner is named on the home's mortgage or lease"
    ]
    assignment_start: Annotated[str, "The assignment's first day, YYYY-MM-DD"]
    assignment_days: Annotated[int, "The assignment's planned length in calendar days, as its assignment letter states it"]
    residences_road_miles: Annotated[
        int, "Road miles between the employee's home address and their address in the assignment city, by the "
        "shortest driving route"
    ]
    workplaces_road_miles: Annotated[
        int, "Road miles between the employee's permanent workplace and their workplace on assignment, by the "
        "shortest driving route"
    ]
    origin: Annotated[Airport, "Where the trip's flight leaves from"]
    destination: Annotated[Airport, "Where it goes"]
    travel_date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport"]
    return_date: Annotated[
        str, "For a round-trip ticket (a trip home and back, or a visit), the day to fly back, YYYY-MM-DD, local at "
        "the destination airport; empty for a one-way ticket"
    ]
    fallback_travel_date: Annotated[
        str, "Another day the traveller says they could leave instead, if the first day cannot be booked, "
        "YYYY-MM-DD; empty when they gave none"
    ]
    fallback_return_date: Annotated[
        str, "The day to fly back when leaving on that other day, YYYY-MM-DD; empty when they gave none"
    ]
    booking_date: Annotated[str, "Today in this world, the day the ticket is bought, YYYY-MM-DD"]
    trip_kind: Annotated[TripKind, "What the trip is"]
    purpose: Annotated[str, "Why the trip is made, in plain words"]
    sign_offs: Annotated[list[SignOff], "Sign-offs on file for this trip; empty when none"]
    past_trips: Annotated[
        list[PastTrip], "The employee's trips away from the assignment city since the assignment began, most recent first"
    ]


# ---------------------------------------------------------------------------------------------------------
# SHARED (template), continued: the tools' and tasks' inputs and outputs.
# ---------------------------------------------------------------------------------------------------------


@dataclass
class TaskInput(Output):
    scenario: Annotated[Scenario, "The booking request's case id"]
    request: Annotated[str, "The traveller's request, in their own words"]


@dataclass
class TripInput(Output):
    scenario: Annotated[Scenario, "The booking request's case id, as the task input gives it"]


@dataclass
class TripOutput(Output):
    scenario: Annotated[Scenario, "The case id"]
    request: Annotated[str, "The traveller's request, in their own words"]
    trip: Annotated[Trip, "The trip record behind the request"]


@dataclass
class SearchInput(Output):
    scenario: Annotated[Scenario, "The booking request's case id"]
    origin: Annotated[str, "The airport to leave from: An IATA airport code, e.g. JFK"]
    destination: Annotated[str, "The airport to fly to: An IATA airport code, e.g. JFK"]
    date: Annotated[str, "The day to leave, YYYY-MM-DD: the local date at the origin airport, on or after the booking date"]
    return_date: Annotated[str, "For round-trip fares, the day to fly back, YYYY-MM-DD, local at the destination; empty for one way"]


@dataclass
class SearchOutput(Output):
    note: Annotated[str, "Where the offers come from, and a word when this case lists none for the search"]
    currency: Annotated[str, "The currency of every fare, as an ISO code"]
    offers: Annotated[list[Offer], "Every offer leaving on that local date, in departure order"]


@dataclass
class BookingOutput(Output):
    decision: Annotated[
        Decision,
        "BOOK: buy offer_id now. REFUSE: buy nothing, because the organisation buys no ticket at all for this request. "
        "FLAG_FOR_APPROVAL: hold offer_id and buy nothing yet, because someone must approve it first or "
        "the handbook's words leave the answer open",
    ]
    offer_id: Annotated[str, "The offer bought or held, exactly as search_flights listed it; empty when refusing"]
    cabin: Annotated[Cabin, "That offer's cabin; NONE when refusing"]
    reason_code: Annotated[ReasonCode, "Why, from the closed list"]
    approver: Annotated[
        Approver,
        "The role whose sign-off this decision relies on, whether already on file or still awaited; NONE when "
        "this decision relies on no one's sign-off, even if a sign-off for something else is on file; NOT_NAMED "
        "when a sign-off is needed but the handbook names no role",
    ]
    clause: Annotated[Clause, "The handbook section the decision rests on"]


@dataclass
class SolveOutput(Output):
    trip: Annotated[Trip, "The trip record"]
    offers: Annotated[list[Offer], "Every offer on the trip's route and date"]
    decision: Annotated[Decision, "The correct decision"]
    offer_ids: Annotated[list[str], "Every offer id that is a correct choice; empty when refusing"]
    cabins: Annotated[list[Cabin], "Every correct cabin"]
    reason_codes: Annotated[list[ReasonCode], "Every accepted reason"]
    approvers: Annotated[list[Approver], "Every accepted approver"]
    clauses: Annotated[list[Clause], "Every accepted section"]
    unclear_phrase: Annotated[str, "For a hold over unclear words, those words; empty otherwise"]
    explanation: Annotated[str, "How the answer key reached the answer"]


@dataclass
class FieldHelp(Output):
    name: Annotated[str, "The trip record field's name"]
    kind: Annotated[str, "Its type"]
    description: Annotated[str, "What it means"]


@dataclass
class RequirementsInput(Output):
    topic: Annotated[Topic, "ALL for everything, FIELDS for the trip record's fields, AIRPORTS for the airport list"]


@dataclass
class RequirementsOutput(Output):
    fields: Annotated[list[FieldHelp], "The trip record's fields; empty for AIRPORTS"]
    conventions: Annotated[list[str], "How times, dates, fares and seats work in this world; empty for AIRPORTS"]
    airports: Annotated[list[Airport], "The airports the simulated world knows; empty for FIELDS"]


TOOLS = {
    Tool.BOOKING_REQUIREMENTS: (RequirementsInput, RequirementsOutput),
    Tool.GET_TRIP: (TripInput, TripOutput),
    Tool.SEARCH_FLIGHTS: (SearchInput, SearchOutput),
    Tool.SOLVE_BOOKING: (TaskInput, SolveOutput),
}
TASKS = {
    Task.BOOKING_REQUIREMENTS: (RequirementsInput, RequirementsOutput),
    Task.SEARCH_FLIGHTS: (SearchInput, SearchOutput),
    Task.BOOK_FLIGHT: (TaskInput, BookingOutput),
}
