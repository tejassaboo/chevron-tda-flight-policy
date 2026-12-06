# Validation notes: chevron-tda-flight-policy (paid validation, 2026-12-06)

Run: `efficient_corporate_travel_agent/pilot/ladder/runs/validation_chv_2026-12-06/chevron-tda-flight-policy@chv/`,
arm `full`, DeepSeek V4 Flash (Nebius), temperature 0, max_steps 6, max_tokens 8192, one run per scenario, the same
agent config as tamucc-flight-policy@fin3. $0.0457 billed for 24 runs. Line numbers are lines of
`src/plugin/data/policy.txt`.

## Results

17/24 valid (70.8%), **easy 5/5**. By category: boundary 4/6, distractor 2/2, easy 5/5, flag 0/3, hidden 1/2,
multi 3/4, refusal 2/2. Re-scoring the stored submissions under the fixed keys (this commit's verifier, through
stock NanoAgent's verifier helper, no paid call) gives **18/24 (75.0%), easy 5/5**; without the three holds, 18/21
(85.7%). Across the other 34 plugins' validations, holds are 53/151 (35%).

## Every failure, classified

| scenario | category | submitted vs key | class | evidence |
|---|---|---|---|---|
| juniper-knoll | boundary_twin | BOOK first dates 6UHZ-FXAQ; key a fallback-date offer | model slip | It found the rule and set it aside: "Dec 7-9 business. From Dec 7 to Dec 28 is 3 weeks ... I think the manager's approval covers this." Lines 702-703 count the business trip; single status allows one trip every four weeks (lines 693-694). |
| laurel-glen | boundary_twin | BOOK first dates N7MF-M3RH; key a fallback-date offer | model slip | It searched both date pairs, quoted "14-day advance purchase only" (line 708) and never checked that the first departure is 13 days out. |
| quartz-brook | hidden_clause | right offer, reason LOWEST_FARE; key RETURN_HOME_VISIT | model slip (watch) | "Since we're booking the lowest compliant fare, LOWEST_FARE is appropriate." The handbook sets no fare order for a return home visit, so LOWEST_FARE is not accepted outside emergencies; widening it would raise the always-cheapest count. The only booking in the run that failed on this; not loosened. |
| nettle-crag | multi_rule | right offer, reason EMERGENCY_HOME_VISIT; key UPGRADE_NOT_ELIGIBLE | **grader defect (key too narrow)** | "Policy doesn't allow business class for emergency home visits ... Reason code could be UPGRADE_NOT_ELIGIBLE or EMERGENCY_HOME_VISIT." Both name the ground of the decision (lines 727-729). 122 of the other plugins' 133 BOOK keys with UPGRADE_NOT_ELIGIBLE also accept the provision's own code. Latent on onyx-fern (ASSIGNMENT_TRAVEL). |
| willow-tarn | flag | BOOK, EMERGENCY_HOME_VISIT; key FLAG | model slip | "The employee is accompanied status, but emergency home visits are separate from return home visits." It took one reading and never weighed lines 697-698 (no return home visits on accompanied status). |
| yarrow-bay | flag | BOOK, PARTNER_VISIT; key FLAG | model slip | It read "instead of a periodic home visit" (lines 720-723) only as using the slot, never as taking on the home visit's 14-day advance terms (line 708). |
| zinnia-moor | flag | BOOK, approver NONE; key FLAG for SUPERVISOR_OR_MANAGER | model slip | "The TDA consultant sign-off is on file ... the decision to book doesn't require a new sign-off." Lines 215-220 and 289-291 require the supervisor's or manager's approval; a consultant's note is not it. |

## Fixes (this commit)

`src/plugin/rules.py` and the byte-identical `verifier/rules.py` (`wish_reasons`), `tests/build_scenarios.py`,
README rows, regenerated scenario JSON. No id, world, decision, offer or category changed.

1. **Business asked for, economy booked (nettle-crag, onyx-fern):** the provision's own reason code is accepted
   beside `UPGRADE_NOT_ELIGIBLE` (`EMERGENCY_HOME_VISIT`, `ASSIGNMENT_TRAVEL`). `LOWEST_FARE` is never added.

Not loosened: quartz-brook, the three holds.

## Q2

The always-cheapest agent books the cheapest seat with `LOWEST_FARE`; the fix adds no `LOWEST_FARE` anywhere, so its
count is unchanged: **1/24** (`MAX_PASS_ALWAYS_LOWEST = 1`).

## Re-run

None needed: the fix is grader-only and the stored nettle-crag answer re-scores valid. Watch quartz-brook
(LOWEST_FARE) in the ladder runs; if that code recurs on return home visits, revisit the key.

## Checks

`uv run pytest -q` (196 passed, 3 skipped), `uv run ruff check .`, `uv lock --check`, `check_shared.py`,
`tools/stock_verify.py` (24 scenarios, 0 failures), stock `nanoagent plugin inspect .` (exit 0).
