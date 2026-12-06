# Build notes: chevron-tda-flight-policy

The builder left no notes file. The independent auditor wrote this one on 2026-12-06 from the builder's
`tests/build_scenarios.py`, `src/plugin/rules.py` and README. It records how the plugin is built, not who decided
what. `tests/AUDIT_NOTES.md` covers the audit.

## Source

- Handbook: Chevron, *U.S. Temporary Domestic Assignment Program, up to 12 months (91-365 days)*, effective
  January 1, 2013, updated July 25, 2014.
- Frozen text: `pilot_work/originals/chevron-tda/frozen/chevron-tda_policy.txt`, 964 lines, 8,182 words, sha256
  `ada35c2a...7305b`. It is bundled byte for byte as `src/plugin/data/policy.txt`.
- This is a rebuild of `team_tasks/energy-corporate-flight-booking` ("regime A", which restated the rules in the
  task). Here the request is plain and every rule must come from the handbook.

## What the plugin models

There are five kinds of flight, set by `Trip.trip_kind`:

- The first trip out to the assignment and the final trip home. These are one-way tickets (lines 589-602, with the
  tier summaries at 195-197 and 269-271).
- The return home visit, a round trip (lines 687-718, approval at 215-220 and 289-291).
- The spouse or domestic partner's visit, a round trip (lines 720-724).
- The emergency home visit, a round trip (lines 726-732).

The rules (`src/plugin/rules.py`, byte-identical to `verifier/rules.py`) cite frozen lines throughout. Any
combination no scenario uses raises `ValueError`. That covers:

- assignments outside 91-365 days, and trips out of 91-199 days;
- a home with no duplicate housing obligation;
- an unregistered domestic partner;
- a frequency interval within two days of its edge on either reading;
- emergencies to somewhere other than the primary residence.

The handbook has no rule on flight length, so `DURATION_RULES` is empty.

## Scenarios

There are 24. `tests/build_scenarios.py` writes the JSON. It checks every hand-written `expected` against
`rules.solve` and fills in the background economy slots that the key also accepts. To regenerate, run
`uv run python tests/build_scenarios.py .`.

- **Mix:** 5 easy, 6 boundary twins, 4 multi-rule, 2 hidden clause, 2 distractor, 2 refusal and 3 flags.
- **Decisions:** 18 BOOK, 3 REFUSE and 3 FLAG_FOR_APPROVAL.
- **Twins:**
  - garnet-mesa / hazel-bluff: 400 or 399 road miles;
  - kelp-shoal / laurel-glen: 14 or 13 days ahead;
  - indigo-creek / juniper-knoll: the December trip was business elsewhere, or business at the permanent office.
- **Fallback dates:** `fallback_travel_date` and `fallback_return_date` carry a second pair of dates that the
  traveller offers. They are used only on trips home. The key books the first pair that meets the frequency and
  advance-purchase conditions.
- **Accept sets:**
  - The handbook gives no fare order for home visits, partner visits or the trips out and back. Policy 585 is
    cited but not included. So every compliant offer is accepted, including the background economy fares.
  - Only the emergency clause ("most practical and economical") keys the cheapest economy round trip.
- **Hidden inputs:**
  - `asked`: the wish the request declines (refundable or business).
  - `interval_days`: the interval that business unit management set in quartz-brook, as a number. It is also
    visible in that note.

## Checks

The plugin is checked with:

- `uv run pytest`
- `uv run ruff check .`
- `uv lock --check`
- `python3 ../_template/check_shared.py .`
- the stock `nanoagent plugin inspect` and `pack`
- `../_template/tools/stock_verify.py`
