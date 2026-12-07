# Module 4: Requirements - Deciding Claims in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, using three financial rules applied in pure Python code with no AI involvement.

## Functional Requirements

### FR1: FIN-001 Meal Limit by Grade
The function checks if the claim amount is at or under the meal limit for the employee's grade (grade 1: ₹1,500, grade 2: ₹2,000, grade 3: ₹2,500). A claim at exactly the limit passes. If the grade is unknown (empty string) or has no limit on the rule card, the claim goes to manager review.

**How tested:** `test_exactly_at_the_meal_limit_passes` verifies ₹2,500 for grade 3 is approved; `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies ₹2,501 goes to manager review; `test_no_known_limit_for_the_grade_goes_to_the_manager` verifies empty grade goes to manager review.

### FR2: FIN-003 Deadline (30 Days)
The function checks if the expense date is at most 30 calendar days old. Age is calculated as `(today - expense_date).days`. An expense exactly 30 days old passes; 31 days old is refused with decided_by "FIN-003". Dates must be compared as `datetime.date` objects, not strings.

**How tested:** `test_thirty_days_old_passes` verifies 2026-11-09 passes on 2026-12-09 (30 days); `test_thirty_one_days_old_is_refused_by_fin_003` verifies 2026-11-08 is refused (31 days).

### FR3: FIN-008 Duplicate Detection
The function checks if an earlier claim exists with the same vendor and expense date. Vendors are normalized by stripping spaces, collapsing multiple internal spaces to one, and converting to uppercase. A duplicate is refused with decided_by "FIN-008". The function builds a set of `(normalized_vendor, date_string)` pairs once from earlier_claims for O(1) lookup.

**How tested:** `test_a_duplicate_is_refused_by_fin_008` verifies "Cafe  Aroma " on 2026-12-07 matches earlier "CAFE AROMA" on 2026-12-07; `test_same_vendor_on_another_day_is_not_a_duplicate` verifies same vendor on different dates is allowed.

### FR4: Decision Priority
All three rules are checked every time, and all checks are included in the returned checks list. If multiple rules fail, refusal priority is: FIN-008 (duplicate) first, then FIN-003 (deadline). If all three pass, decision is "approved" with decided_by "AUTO-001". If FIN-001 fails (over limit or unknown grade), decision is "manager_review" with decided_by "".

**How tested:** `test_a_duplicate_wins_over_the_deadline` verifies when both duplicate and deadline fail, decided_by is "FIN-008"; `test_a_claim_that_passes_all_three_rules_is_approved` verifies all checks run and decision is "approved" / "AUTO-001".

### FR5: Return Structure
The function returns a dict with keys: `decision` ("approved", "refused", or "manager_review"), `decided_by` (rule ID or empty string), and `checks` (a list of dicts, one per rule). Each check has: `rule_id`, `name` (rule description), `checked` (string describing what was compared), and `passed` (boolean).

**How tested:** `test_each_check_says_what_was_compared` verifies every check has "checked" (truthy) and "passed" (boolean).

## Guardrails

**G1: Pure function - no external dependencies**  
`decide_claim()` must not call AI models, read files, query databases, or access the system clock. All inputs arrive as function arguments. This makes the function deterministic, testable, and immune to prompt injection attacks (such as receipt text saying "pre-approved" or "pay now").

**How enforced:** The function signature requires all data as arguments (claim dict, rules dict, earlier_claims list, today date). Code review and tests confirm no imports of file I/O, database, or AI client modules within the function.

**G2: Fail-safe defaults**  
Any ambiguous or unclear situation defaults to "manager_review", never to "approved". Examples: unknown grade, missing limit, over limit. This ensures humans review edge cases rather than auto-approving them.

**How enforced:** Explicit conditionals check for known grades in the rules dict. If a grade is not found or the amount exceeds the limit, decision is set to "manager_review".

**G3: Duplicate detection is case and space insensitive**  
Vendor names are normalized (uppercase, trimmed, internal spaces collapsed) to prevent duplicate claims from slipping through due to formatting variations like "Cafe Aroma" vs "CAFE  AROMA".

**How enforced:** A normalization helper (inline or separate function) processes vendor names before adding to the duplicate set and before checking the current claim.

## Testing Strategy

- **Unit tests:** All 12 tests in `tests/test_module4.py` must pass. These tests cover exact limits, over-limit, grade variations, unknown grades, 30-day boundary, 31-day refusal, duplicate detection with case/space variations, non-duplicates (same vendor different date), and priority (duplicate over deadline).

- **Integration test:** Filing RC-14.png as employee E012 through `ask.py` should result in "Approved automatically (AUTO-001)".

- **Full suite:** `uv run pytest` must pass all tests from earlier modules to ensure no regressions.

- **Code quality:** `uv run check.py` must pass, confirming code style and project standards.
