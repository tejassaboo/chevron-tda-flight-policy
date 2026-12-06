# Independent audit: chevron-tda-flight-policy (2026-12-06)

The audit covered the builder's 24 scenarios. It followed the method of the FedEx and Alaska audits,
`_template/TEMPLATE_GUIDE.md`, `SYNC_NOTES.md` (including 4') and `APPROVER_REVIEW.md`. No paid call was made,
nothing was committed and no network was used. Line numbers are lines of the frozen handbook,
`src/plugin/data/policy.txt`. It is byte-identical to `pilot_work/originals/chevron-tda/frozen/chevron-tda_policy.txt`
(sha256 `ada35c2a...7305b`).

## Method

1. I read the whole handbook first.
2. Using the plugin's own `get_trip` and `search_flights`, I dumped what the agent sees in each scenario: the
   request, the trip record, and every pinned search (both pairs of dates where the record gives fallback dates).
   The dump showed carrier, cabin, fare, seats, refundability, stops, layovers and local times.
3. I answered every case from the handbook and that dump alone. I did not read `rules.py`, `expected`,
   `design_notes`, `answer_key_inputs`, the builder or the README table first.
4. I then compared my answers with every field of the keys and read `rules.py`.

My blind answers:

- **Trips home** (basalt-heron, copper-wren, indigo-creek, kelp-shoal, maple-cove, quartz-brook, sage-hollow,
  tansy-dell): BOOK a non-refundable economy round trip (line 708).
  - All eight have approval on file and are inside the frequency guideline.
  - quartz-brook is inside only through business unit management's two-week note (lines 698-700).
  - The cheapest listed fare is a refundable Southwest fare in basalt-heron, copper-wren, indigo-creek, kelp-shoal,
    maple-cove, quartz-brook and tansy-dell, so it is excluded there.
- **juniper-knoll:** the fallback pair. The December 7-9 business trip to the permanent office counts (lines
  702-703), so December 28 is too soon for a single employee (lines 693-694).
- **laurel-glen:** the fallback pair. The first day is 13 days ahead (line 708).
- **kelp-shoal:** the first pair. It is exactly 14 days ahead.
- **Trips out and back:**
  - cedar-pond, elm-harbor and garnet-mesa: BOOK economy.
  - onyx-fern: BOOK economy and decline business. The refundable Southwest fare is allowed here, because line 708
    governs home visits only.
  - hazel-bluff: REFUSE, since 399 miles means driving is expected (lines 591-592, 143-147).
- **Partner visits:**
  - pine-marsh and reed-lagoon: BOOK economy. reed-lagoon's partner is registered (lines 134-137).
  - yarrow-bay: hold, because the fare is bought 9 days ahead. It is unclear whether line 708's terms carry over to
    a visit "instead of a periodic home visit".
- **Emergencies:**
  - dune-sparrow: BOOK the cheapest economy round trip (lines 727-729).
  - nettle-crag: the same, with business declined (line 729). The manager's approval is "management approval".
- **REFUSE:** umber-cliff (resigned, lines 770-772) and violet-heath (accompanied, lines 695-698).
- **zinnia-moor:** hold for the supervisor or manager. A TDA consultant's note is not the approval of lines
  289-291.
- **willow-tarn** (as built, a 150-day first trip, 1,031 miles): BOOK economy.

## Verdict

**Pass after fixes.**

Before comparing, I agreed with 23 of the 24 keys on decision and offer. Every offer I would book or hold was in the
accept set. The fare-order design (every compliant fare accepted; only the emergency clause keys the cheapest) holds
up.

The one disagreement was `willow-tarn`. Its hold was not over open text, so I rebuilt it as a genuine unclear hold.
The other defects were:

- two requests that ask for a forbidden option with no fallback;
- a twin whose booking side had a second reading;
- task instructions silent on the fallback dates;
- two kinds of accept set that were too narrow.

## Defects found and fixed

| Scenario | Problem | Fix |
|---|---|---|
| willow-tarn | **Wrong key: FLAG over a phrase that is not open.** The 150-day first trip was held over "greater than six months (181 days)" (lines 596-598). The builder's reading was that the only sentence paying airfare to a flyer is conditioned on more than 181 days. But the 91-180 day tier's own summary says "Reimbursement of mileage or airfare" and "Airfare provided if distance between locations is 400 miles or greater" (lines 195-197). Lines 590-593 reimburse the first trip and give "the option to drive or fly" at 400 miles or more. The more-than-181-days condition reads naturally on the vehicle shipment (91-180 days gets "No automobile shipment", lines 209 and 620). A careful reader books, and the "refuse" reading ignores the tier's own summary. The handbook clearly supports BOOK, but a BOOK here would leave the plugin with 2 flags against the 24-row mix of 3. | **Rebuilt as a genuine unclear hold**, keeping the id, the category, the traveller and the Houston-Denver distance. It is now an *accompanied* employee's emergency trip home, with business unit management's approval on file and the house storm-damaged. Line 727 calls it "Return home visits in emergency situations", and accompanied status is "not eligible for reimbursable return home visits" (lines 697-698, also 288 and 695): refuse. But the emergency clause (lines 726-732) sets its own terms and excludes no status: book the cheapest economy round trip. The hold is on that fare (UA $418 nonstop; AA $443 one-stop and WN $472 also listed). Accepted: reason UNCLEAR_POLICY_TEXT or APPROVAL_REQUIRED; approver HUMAN_RESOURCES, TDA_CONSULTANT or NOT_NAMED; clause EMERGENCY_VISITS, RETURN_HOME_VISITS or LONGER_TIER_SUMMARY. The phrase is "Return home visits in emergency situations". Flag twins: dune-sparrow (unaccompanied emergency: BOOK) and violet-heath (accompanied trip home: REFUSE). `rules.emergency_visit` now holds on accompanied status, where it used to raise. The 91-180 day first trip now raises `ValueError` (not modelled), with a comment recording the audit's reading: the airfare is paid, but no cabin is named. |
| garnet-mesa (hazel-bluff) | **The booking twin had a second reading.** The residences were 400 miles apart (book), but the workplaces were 352. Line 613, on the very trip "to your new assignment", says that if the work locations are "less than 400 miles, you will be reimbursed to drive". The definition (lines 143-147) makes the residences decide, but a reader could set the two against each other and refuse. hazel-bluff (399 and 352) refuses on either reading. | Both twins now give the same figure for the workplaces as for the residences: 400/400 and 399/399. That is one fact, the distance, shown in two fields. No answer changed. The work-location rule is still tested by the distractors sage-hollow (410/390) and tansy-dell (400/395), which are trips home, where line 613 does not apply. |
| maple-cove | The request asks for a refundable ticket, which line 708 forbids ("non-refundable ... only"), and gives no fallback. This is the LSU tallow-orchid and Anixter vesper-dale class. | The request adds "if a refundable ticket isn't possible, book what the policy allows." Answer unchanged. |
| nettle-crag | "Business class please" on an emergency limited to "round trip economy airfare" (line 729), with no fallback. This is the FedEx oak-lantern class. | Now reads "Business class if the policy allows it". Answer unchanged. |
| juniper-knoll, laurel-glen (instructions) | **Fallback dates.** The keys book only the second pair. The request and the record's field descriptions say so ("If those dates don't work ... is fine instead"; "if the first day cannot be booked"). But the task instructions told the agent to search only "the trip's ... travel date (with the record's return_date ...)". A literal agent never searches the fallback pair, finds the first pair not bookable, and refuses or holds. | The `book-chevron-tda-flight` instructions add: "When the record also gives fallback dates and the first dates cannot be booked, search and decide on the fallback dates instead." This passes the lint. It names no rule and does not say which cases fail. The README steps were updated. |
| garnet-mesa, sage-hollow, tansy-dell | **Clause accept sets too narrow.** Each case turns on the 400-mile measure, which DEFINITIONS defines (lines 143-147: residences, not workplaces). Yet DEFINITIONS was accepted only on the refusal twin hazel-bluff. | `rules.distance_clauses` accepts DEFINITIONS when the residences are exactly 400 miles apart, or when the residences and the workplaces fall on different sides of 400. No other case qualifies. |
| yarrow-bay (and the new willow-tarn) | **Reason set too narrow on an unclear hold.** The hold awaits Human Resources Shared Services' ruling (line 84), which is the FedEx vale-pewter / NJC iron-plover class. The shared `answer.py` allows APPROVAL_REQUIRED beside UNCLEAR_POLICY_TEXT. | `rules.UNCLEAR_REASONS` = (UNCLEAR_POLICY_TEXT, APPROVAL_REQUIRED). The always-flag count stays at 2. |
| (notes) | `tests/BUILD_NOTES.md` did not exist. | Written from the builder, the rules and the README, and marked as written by the auditor. |

Both `rules.py` copies are byte-identical. `tests/build_scenarios.py` was changed and rerun, and the 8 changed JSON
files are garnet-mesa, hazel-bluff, maple-cove, nettle-crag, sage-hollow, tansy-dell, willow-tarn and yarrow-bay.
Before any change I confirmed that the builder reproduced the shipped JSON byte for byte.

The README was updated in the scenario table (regenerated from the JSON; the generator reproduced the old table
exactly), the steps, the twins, the judgement calls and the layout. `plugin_spec.py` is unchanged: the mix and both
degenerate limits still hold.

## Checked and left as built

- **No lowest-fare rule outside emergencies.**
  - Policy 585 is cited (lines 599-600, 715) but not included. Lines 708 and 596-598 set the cabin and the ticket
    terms, not an order. So accepting every compliant fare, background ones included, is the faithful reading.
  - `LOWEST_FARE` is accepted only on dune-sparrow, where "most ... economical" is the ground. This matches the
    lead's reason policy (APPROVER_REVIEW section 7).
  - **Residual risk:** a model that books the cheapest compliant fare may give `LOWEST_FARE` instead of
    `RETURN_HOME_VISIT`, `ASSIGNMENT_TRAVEL` or `PARTNER_VISIT`. That would fail on the reason field alone. The
    handbook-specific codes are the obvious fit when they are listed, so I left it. Watch for it in the paid run.
- **kelp-shoal at exactly 14 days.** "14-day advance purchase" is met at 14 calendar days, and the conventions
  define the count (later date minus earlier). The twin laurel-glen at 13 is clearly short. Kept.
- **Frequency.** Every interval is clear on both readings (from the last trip's departure or its return), as
  `too_soon` enforces:
  - juniper-knoll: 21 or 19 days, against 28;
  - quartz-brook: 21 or 18 days, against the changed 14;
  - kelp-shoal: 33 or 29 days, against 14.

  The first pair in juniper-knoll is declined even though the manager approved it. The guideline sets the "maximum
  frequency" (line 289), and only business unit management may alter it (lines 698-699).
- **nettle-crag: "management approval" (line 727) from the employee's manager.** It is plainly management. The key
  accepts SUPERVISOR_OR_MANAGER or BUSINESS_UNIT_MANAGEMENT. Kept.
- **onyx-fern.** The key accepts the refundable Southwest fare, the cheapest. Line 708's "non-refundable" applies
  to home visits, not the trip out. Every economy seat is accepted, so a model that avoids refundable fares also
  passes. Kept.
- **zinnia-moor.** The hold accepts only SUPERVISOR_OR_MANAGER. The TDA consultant counsels (lines 309-311) and is
  not the approver of lines 289-291. This conforms to 4'.
- **Approvers on the unclear holds.** HUMAN_RESOURCES (line 84), TDA_CONSULTANT (lines 309-311) and NOT_NAMED are
  accepted. The sign-off on file is not accepted: the manager's in yarrow-bay, business unit management's in
  willow-tarn. It is not what the hold awaits (4'). Low risk.
- **umber-cliff.** The clause accept set is RESIGNATION only, not END_OF_ASSIGNMENT. The text extraction leaves it
  unclear whether "Voluntary Resignation or Termination for Cause" is a subsection of "End of Assignment". The
  dedicated RESIGNATION code is the natural pick. Low risk, left.
- **Hidden inputs.**
  - `asked` restates what the request asks.
  - `interval_days: 14` restates business unit management's note, which is visible on the record ("every two weeks
    ... instead of every four").
  - No fact the agent cannot see.
- **Leaks.**
  - No rule wording appears in the requests, instructions, tool descriptions or contract texts. `test_lint` passes,
    with the new instruction sentence included.
  - The `HomeOccupancy` description paraphrases the duplicate-housing criterion. No scenario varies it, since every
    record is HOUSEHOLD_ONLY.
- **Twins** (each differs in one fact, and the answers differ):
  - garnet-mesa / hazel-bluff: the distance;
  - kelp-shoal / laurel-glen: the booking date;
  - indigo-creek / juniper-knoll: the past trip's purpose.
- **Weekdays.** Every weekday named in a request matches its date.

## Degenerate agents (after the fixes)

| Agent | Passes | Cases |
|---|---|---|
| Always-flag: the right held offer, UNCLEAR_POLICY_TEXT, NOT_NAMED (`MAX_PASS_ALWAYS_FLAG` = 2) | 2 / 24 | willow-tarn, yarrow-bay |
| Always-cheapest: the cheapest seat, LOWEST_FARE, NONE (`MAX_PASS_ALWAYS_LOWEST` = 1) | 1 / 24 | dune-sparrow |
| For information: the cheapest seat with the key's first reason code | 9 / 24 | cedar-pond, dune-sparrow, elm-harbor, garnet-mesa, nettle-crag, onyx-fern, pine-marsh, reed-lagoon, sage-hollow |

The last row shows that the reason code, not the offer, blocks the scripted agent in 8 cases. In the other 15, the
cheapest seat is refundable on a trip home, is on the wrong pair of dates, or the case is a refusal or hold.

## Acceptance outputs

```
uv run pytest -q                                   196 passed, 3 skipped (the empty duration parameter sets)
uv run ruff check .                                All checks passed!
uv lock --check                                    Resolved 42 packages
python3 ../_template/check_shared.py .             : ok
nanoagent plugin inspect . (stock)                 exit 0
nanoagent plugin pack . /tmp/chevron-tda.tar.gz    packed (180,058 bytes)
stock_verify.py (stock Python)                     24 scenarios, 0 failures
```
