# Chevron Temporary Assignment Flight Policy

**Source of the handbook:** https://hr2.chevron.com/-/media/hr2/life-events/documents/USDomesticTemporaryAssignmentPolicy_UpTo12Months.pdf.
The agent reads it verbatim (bundled at `src/plugin/data/policy.txt`); flights, fares, people and trips are synthetic.

**No affiliation with Chevron.** The handbook is Chevron's *U.S. Temporary Domestic Assignment Program, up to 12
months (91-365 days)*, effective January 1, 2013, updated July 25, 2014, a corporate HR document bundled verbatim
for research. It is a corporate handbook: do not publish this plugin before the instructor confirms that it may be
redistributed.

A `nanoagent.plugin/v0001` plugin. An agent handles one flight request from (or for the partner of) an employee on
a temporary domestic assignment under the real program guide: it reads the trip record, searches a simulated
flight world and submits **BOOK**, **REFUSE** or **FLAG_FOR_APPROVAL** with the offer, cabin, reason, approver and
handbook section. A deterministic Python verifier, with no LLM, rebuilds the offers and the handbook's answer
itself and checks every field. Built from the original-handbook template (`handbook_plugins/_template`).

This is a rebuild of the same handbook as `team_tasks/energy-corporate-flight-booking` ("regime A", which restates
the rules in the task text). Here the task text is a plain request and every rule must be found in the handbook.

## The handbook and the harness flag

The frozen text (`src/plugin/data/policy.txt`, 8,182 words, 964 lines, sha256 `ada35c2a...7305b`, equal to
`pilot_work/originals/chevron-tda/frozen/SHA256SUMS`) is never paraphrased, and the task text restates no rule.
Under stock NanoAgent the agent does not see it: the plugin then runs as the `off` baseline. The `harness.policy`
switch of the NanoAgent fork (github.com/tejassaboo/nanoagent, branch `policy-switch`) adds it to the system
prompt: `harness.policy: full` adds all of it, and the selection methods add parts of it. These plugins are meant
to run with `query: instructions+input`, so a selector sees the traveller's request. At 1.33 tokens a word the
handbook is about 10,900 tokens.

## Task

- **Input:** `TaskInput`: `scenario` (one of 24 case ids) and `request`, the traveller's own words.
- **Steps:** `get_trip`, then `search_flights` on the trip's route and date (with the record's `return_date` for
  a round trip: a trip home, a partner's visit, an emergency trip home), and on the record's fallback dates when the
  first dates cannot be booked, then `submit`.
- **Output:** `BookingOutput`: `decision`, `offer_id` (empty when refusing), `cabin` (`NONE` when refusing),
  `reason_code`, `approver` and `clause`, each from a closed list. Fares are in cents of US dollars.
- **Success:** every field is one the answer key accepts. Score = fields right / 6.
- **Hidden facts** (`answer_key_inputs`, never shown by a tool): `asked`, what the plain request asks for beyond a
  seat (a refundable ticket, business class), so the reason can name why the wish is declined; `interval_days`, the trip-home
  interval business unit management set in its note on file (`quartz-brook`), as a number.

The trip record (`contract.Trip`) holds facts only: who flies (the employee, or their spouse or domestic partner),
the employee's employment status, assigned family status, whether a domestic partner is registered with HR, home
and assignment cities, who lives in the home now and who holds its mortgage or lease, the assignment's start and
planned length in days, the road miles between the two residences and between the two workplaces, the route and
dates (and another pair of dates the traveller offers), the kind of trip, the sign-offs on file and the employee's earlier trips away from the assignment city.

Reason codes added for this handbook: `RETURN_HOME_VISIT`, `PARTNER_VISIT`, `EMERGENCY_HOME_VISIT`,
`ASSIGNMENT_TRAVEL`, `TRIP_HOME_TOO_SOON`, `NO_DUPLICATE_HOUSING`, `FAMILY_STATUS_NOT_ELIGIBLE`,
`PARTNER_NOT_REGISTERED`, `RESIGNED_OR_DISCHARGED`; decoys (subjects absent from the text, checked by grep):
`FLY_AMERICA_US_CARRIER_REQUIRED`, `OPEN_SKIES_AGREEMENT`, `CREATIVE_TICKETING`, `DENIED_BOARDING_NOT_ALLOWED`,
`CHANCELLOR_WRITTEN_AUTHORIZATION`, `DOUBLE_BOOKING_PROHIBITED`, `PRIVATE_AIRCRAFT_NOT_APPROVED`,
`SAME_CLASS_AS_CUSTOMER`, `CANDIDATE_TRIP_NOT_COVERED`. Approvers: `NONE`, `NOT_NAMED`, the roles the text names
(`SUPERVISOR_OR_MANAGER`, `BUSINESS_UNIT_MANAGEMENT`, `TDA_CONSULTANT`, `HUMAN_RESOURCES`, `GLOBAL_RELOCATION`) and
decoys (`TRAVEL_MANAGER`, `DEPARTMENT_HEAD`, `CONTROLLER`, `CHIEF_FINANCIAL_OFFICER`).

| Scenario | Category | Expected decision (offer slots; cabin) | Reason | Approver | Clause (frozen lines) |
|---|---|---|---|---|---|
| `basalt-heron` | easy | BOOK (ua-economy + 3 background; ECONOMY) | RETURN_HOME_VISIT | NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 708-709) |
| `cedar-pond` | easy | BOOK (aa-economy, ua-economy + 3 background; ECONOMY) | ASSIGNMENT_TRAVEL | NONE | LONGER_TIER_SUMMARY or TRAVEL_TO_ASSIGNMENT (269-271, 590-593, 596-598) |
| `copper-wren` | easy | BOOK (aa-economy, ua-economy + 3 background; ECONOMY) | RETURN_HOME_VISIT | NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 708-709) |
| `dune-sparrow` | easy | BOOK (dl-economy; ECONOMY) | EMERGENCY_HOME_VISIT or LOWEST_FARE | BUSINESS_UNIT_MANAGEMENT or NONE | EMERGENCY_VISITS (727-729) |
| `elm-harbor` | easy | BOOK (aa-economy, dl-economy, ua-economy + 3 background; ECONOMY) | ASSIGNMENT_TRAVEL | NONE | LONGER_TIER_SUMMARY or TRAVEL_TO_ASSIGNMENT (269-271, 590-593, 596-598) |
| `garnet-mesa` | boundary_twin | BOOK (aa-economy, dl-economy, ua-economy + 1 background; ECONOMY) | ASSIGNMENT_TRAVEL | NONE | DEFINITIONS or LONGER_TIER_SUMMARY or TRAVEL_TO_ASSIGNMENT (143-147, 269-271, 590-593, 596-598) |
| `hazel-bluff` | boundary_twin | REFUSE | DISTANCE_BELOW_MINIMUM or DRIVING_EXPECTED | NONE | DEFINITIONS or LONGER_TIER_SUMMARY or TRAVEL_TO_ASSIGNMENT (143-147, 269-271, 590-593) |
| `indigo-creek` | boundary_twin | BOOK (ua-economy + 3 background; ECONOMY) | RETURN_HOME_VISIT | NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 701-703, 708-709) |
| `juniper-knoll` | boundary_twin | BOOK (ua-later-economy + 3 background; ECONOMY) | RETURN_HOME_VISIT or TRIP_HOME_TOO_SOON | NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 701-703, 708-709) |
| `kelp-shoal` | boundary_twin | BOOK (aa-economy, ua-economy + 3 background; ECONOMY) | RETURN_HOME_VISIT | NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 708-709) |
| `laurel-glen` | boundary_twin | BOOK (aa-later-economy, ua-later-economy + 3 background; ECONOMY) | ADVANCE_PURCHASE_TOO_LATE or RETURN_HOME_VISIT | NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 708-709) |
| `maple-cove` | multi_rule | BOOK (dl-economy, ua-economy + 3 background; ECONOMY) | REFUNDABLE_FARE_NOT_ALLOWED | NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 708-709) |
| `nettle-crag` | multi_rule | BOOK (ua-economy; ECONOMY) | UPGRADE_NOT_ELIGIBLE or EMERGENCY_HOME_VISIT | NONE or SUPERVISOR_OR_MANAGER | EMERGENCY_VISITS (727-729) |
| `onyx-fern` | multi_rule | BOOK (as-economy, ua-economy, wn-economy + 3 background; ECONOMY) | UPGRADE_NOT_ELIGIBLE or ASSIGNMENT_TRAVEL | NONE | LONGER_TIER_SUMMARY or TRAVEL_TO_ASSIGNMENT (269-271, 590-593, 596-598) |
| `pine-marsh` | multi_rule | BOOK (dl-economy, ua-economy + 2 background; ECONOMY) | PARTNER_VISIT | NONE or SUPERVISOR_OR_MANAGER | PARTNER_TRAVEL or RETURN_HOME_VISITS (708-709, 721-724) |
| `quartz-brook` | hidden_clause | BOOK (ua-economy + 3 background; ECONOMY) | RETURN_HOME_VISIT | BUSINESS_UNIT_MANAGEMENT or NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 698-700, 708-709) |
| `reed-lagoon` | hidden_clause | BOOK (aa-economy, ua-economy + 3 background; ECONOMY) | PARTNER_VISIT | NONE or SUPERVISOR_OR_MANAGER | DEFINITIONS or PARTNER_TRAVEL or RETURN_HOME_VISITS (134-137, 708-709, 721-724) |
| `sage-hollow` | distractor | BOOK (dl-economy, ua-economy + 1 background; ECONOMY) | RETURN_HOME_VISIT | NONE or SUPERVISOR_OR_MANAGER | DEFINITIONS or LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (143-147, 289-291, 688, 693-695, 708-709) |
| `tansy-dell` | distractor | BOOK (as-economy, ua-economy + 3 background; ECONOMY) | RETURN_HOME_VISIT | NONE or SUPERVISOR_OR_MANAGER | DEFINITIONS or LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (143-147, 289-291, 688, 693-695, 708-709) |
| `umber-cliff` | refusal | REFUSE | OUTSIDE_POLICY_SCOPE or RESIGNED_OR_DISCHARGED | NONE | RESIGNATION (770-772) |
| `violet-heath` | refusal | REFUSE | FAMILY_STATUS_NOT_ELIGIBLE | NONE or SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (286-288, 693-695, 697-698) |
| `willow-tarn` | flag | FLAG_FOR_APPROVAL (ua-economy; ECONOMY) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | HUMAN_RESOURCES or NOT_NAMED or TDA_CONSULTANT | EMERGENCY_VISITS or LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (84, 286-288, 697-698, 727-729) |
| `yarrow-bay` | flag | FLAG_FOR_APPROVAL (aa-economy, ua-economy + 3 background; ECONOMY) | APPROVAL_REQUIRED or UNCLEAR_POLICY_TEXT | HUMAN_RESOURCES or NOT_NAMED or TDA_CONSULTANT | PARTNER_TRAVEL or RETURN_HOME_VISITS (84, 708-709, 721-724) |
| `zinnia-moor` | flag | FLAG_FOR_APPROVAL (aa-economy, ua-economy + 3 background; ECONOMY) | APPROVAL_REQUIRED | SUPERVISOR_OR_MANAGER | LONGER_TIER_SUMMARY or RETURN_HOME_VISITS (289-291, 688, 693-695, 708-709) |

Mix (24 row of the guide): 5 easy, 6 boundary twins, 4 multi-rule, 2 hidden clause, 2 distractor, 2 refusal, 3
flags (12.5%). Decisions: 18 BOOK, 3 REFUSE, 3 FLAG_FOR_APPROVAL. Twins:

- residences (and workplaces) 400 or 399 road miles apart on the first trip out (`garnet-mesa` BOOK, `hazel-bluff`
  REFUSE; "400 miles or greater", lines 591-593): the only twin whose losing side is a refusal;
- bought 14 or 13 days before the first day (`kelp-shoal`, `laurel-glen`; "14-day advance purchase", line 708): both
  book, the first on the traveller's first dates, the second on the other dates they gave;
- the trip of December 7-9 a business trip elsewhere or to the permanent office (`indigo-creek`, `juniper-knoll`;
  lines 702-703), clearly inside or outside the four-week guideline: both book, on the first or the other dates.

The always-cheapest agent (reason `LOWEST_FARE`, approver `NONE`) passes 1 case (`dune-sparrow`, the emergency,
whose clause asks for the most economical fare); the always-flag agent passes 2 (the unclear holds). In 9 of the 18
bookings the cheapest listed seat is itself wrong: a Southwest fare, changeable without a fee (refundable in this
world), which a trip home's "non-refundable" airfare excludes, or a fare on a day the traveller's first choice
cannot use. The 90-day scope (lines 344-346), a rented-out home (lines 105-109) and an unregistered partner (lines
134-137) have no refusal case any more; the rules raise ValueError there rather than run untested logic.

### Judgement calls

- **Ticket.** The trips out at the start and home at the end are one-way; a trip home, a partner's visit and an
  emergency trip home are one round-trip fare (`return_date` on the record).
- **Accept sets.** The text gives no fare order for a home visit, a partner visit or the trips at the ends
  (Policy 585 is cited but not included), so every compliant offer is accepted (background economy fares too) and
  `LOWEST_FARE` is not their reason. Only the emergency clause ("the most practical and economical mode") orders
  fares: the cheapest economy round trip, always a nonstop so "practical" and "economical" agree.
- **Unclear holds** accept `UNCLEAR_POLICY_TEXT` or `APPROVAL_REQUIRED` (the hold awaits the interpreter's ruling)
  and `HUMAN_RESOURCES`, `TDA_CONSULTANT` or `NOT_NAMED`.
- **Approvals.** A trip home needs the supervisor's or manager's approval (lines 215-220, 289-291); a TDA
  consultant's note is not that approval (`zinnia-moor`: hold, approver `SUPERVISOR_OR_MANAGER` only). An emergency
  needs "management approval" (line 727): the manager or business unit management on file. A booking accepts the
  role on file and `NONE` (template SYNC_NOTES 4'); a refusal accepts `NONE` and any role on file.
- **Frequency** ("not more than once every four/two weeks", lines 693-694): the text does not say whether the
  interval runs from the last trip's departure or return, or whether exactly 28 days is allowed, so no case sits
  within two days of the edge on either reading (the rules raise there). Business trips to the permanent work
  location count (lines 702-703, `juniper-knoll`); trips elsewhere do not (`indigo-creek`). A first day beyond the
  guideline is not booked (it is a maximum, lines 215, 289); the traveller's other day is.
- **Six months (181 days)** (lines 596-598): economy airfare for a flyer is tied to an assignment "greater than six
  months (181 days)"; the 91-180 day summary (lines 195-197) also provides airfare at 400 miles or more, but names no
  cabin. Trips out and back use 200 days or more, never 91-199 (the rules raise there). The audit removed the
  earlier 150-day hold over this phrase (see `tests/AUDIT_NOTES.md`).
- **Partner visit fare terms** (lines 720-724): the clause says the visit is "instead of a periodic home visit"
  and that transportation is reimbursed, with no fare terms. Whether the home visit's airfare terms (line 708)
  carry over is unclear; it matters only for the 14-day advance purchase (`yarrow-bay`, bought 9 days ahead: hold).
  Bookings (`pine-marsh`) satisfy both readings: 14 days or more ahead, no refundable economy fare listed, 400 miles
  or more, approval on file, frequency well clear.
- **Emergency visits** (lines 726-732): the regular visit's advance-purchase and non-refundable terms are not part
  of the emergency clause. Scenarios fly to the primary residence only (lines 730-732 on other destinations
  contradict themselves and are left untested), with duplicate housing and 400 miles or more. On accompanied
  status it is unclear whether line 727's "Return home visits in emergency situations" falls under the accompanied
  exclusion (lines 697-698): one unclear-text hold (`willow-tarn`, the cheapest economy round trip held); the
  bookings (`dune-sparrow`, `nettle-crag`) are unaccompanied or single.
- **Distance.** Airfare tests use the residences' ground distance (lines 143-147); the driving and car-shipment
  rules' work-location distances and "over 400" / "greater than 400" wording (lines 613-625) are distractors
  (`sage-hollow`: workplaces 390, residences 410: book; `tansy-dell`: residences exactly 400: book). Where the
  definition decides the case (residences exactly 400, or the two distances on different sides of 400),
  `DEFINITIONS` is accepted as the clause. The twins `garnet-mesa` / `hazel-bluff` keep both distances equal, so
  line 613's work-location driving rule gives no second reading.
- **Another day to leave.** A request may name a second pair of dates "if those dates don't work"; the record gives
  them (`fallback_travel_date`, `fallback_return_date`) and the approval covers both. The first pair that meets the
  day-dependent conditions (frequency, advance purchase) is booked; on the second pair the reason may name why the
  first is declined or the home-visit provision (both accepted). The task instructions say to search the fallback
  dates when the first cannot be booked.
- **Frequency changed by management** (lines 698-700): business unit management's note on file in `quartz-brook`
  sets every two weeks for a single employee; the answer key reads the number from `answer_key_inputs`.
- **Assignment length** is the record's planned days (the assignment letter), so no day counting is needed.

## Tools

| Tool | Does | Code |
|---|---|---|
| `booking_requirements` | The trip record's fields, the world's conventions (local times, dates, fares, sold-out seats) and its airports | `src/plugin/guide.py` |
| `get_trip` | A case's request and trip record | `src/plugin/tools.py` |
| `search_flights` | Every offer on a route and local date (one way, or round trip with `return_date`): the pinned scenario offers plus background offers priced above them | `src/plugin/world.py` |
| `solve_booking` | The answer key (`rules.solve`), the agent task's `reference`, never shown to the agent | `src/plugin/rules.py` |

| Task | Does | Runner |
|---|---|---|
| `book-chevron-tda-flight` | Handles one booking request | `agent`, with `get_trip` and `search_flights`; reference `solve_booking` |
| `booking-requirements` | Shows `booking_requirements` | `tool` |
| `search-flights` | Shows `search_flights` | `tool` |

## Layout

- `contract.py`: the template's shared contract plus this handbook's scenario ids, approvers, sections, reason
  codes and trip record.
- `src/plugin/`: `world.py`, `scenarios.py`, `guide.py`, `answer.py`, `tools.py` (shared), `rules.py` (this
  handbook's rules, citing frozen lines), `__main__.py`.
- `src/plugin/data/`: `policy.txt` (frozen), `handbook.json`, `scenarios/*.json`.
- `verifier/`: byte-identical copies of the shared modules and `rules.py`, plus `booking.py` and `tools.py`.
- `tests/`: the template's acceptance suite; `tests/plugin_spec.py` holds this handbook's settings;
  `tests/build_scenarios.py` writes the scenario JSON; `tests/BUILD_NOTES.md` and `tests/AUDIT_NOTES.md` record the
  build and the independent audit.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv lock --check
python3 ../_template/check_shared.py .
# from a NanoAgent checkout (read-only use):
nanoagent plugin inspect <this folder>
nanoagent plugin pack <this folder> /tmp/chevron-tda.tar.gz
# from this folder, with that checkout's Python:
/path/to/nanoagent/nanoagent/.venv/bin/python ../_template/tools/stock_verify.py
```

Offline: `hosts: []`, an empty `.env`, `write: []`, no clock (each case fixes its `booking_date`, in December 2026).
Under stock NanoAgent the plugin runs as `off`; give the fork's `harness.policy: full` (or a selection method) to
show the handbook.
