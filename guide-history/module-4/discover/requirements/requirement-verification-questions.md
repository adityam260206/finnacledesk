# Module 4: Requirements Verification Questions

## Question 1: Date comparison for the 30-day deadline
When comparing dates for FIN-003 (30-day deadline), should we:
- **A. Count the expense date as day 0, so 30 days old means (today - expense_date) == 30 days (RECOMMENDED)**
- B. Count the expense date as day 1, so 30 days old means (today - expense_date) == 29 days
- C. Use calendar rules where 30 days ago from Dec 9 is Nov 9
- D. Other (please describe)

**Why A:** The test shows expense_date "2026-11-09" on TODAY date(2026, 12, 9) passes (exactly 30 days), and "2026-11-08" fails (31 days). This means we calculate age as `(today - expense_date).days` and pass if <= 30.

[Answer]: 

## Question 2: Vendor normalization for duplicate detection
When normalizing vendor names for FIN-008 duplicate checks, should we:
- **A. Strip leading/trailing spaces, collapse internal multiple spaces to one, and convert to uppercase (RECOMMENDED)**
- B. Remove all spaces entirely
- C. Use case-insensitive comparison only
- D. Other (please describe)

**Why A:** The test shows "Cafe  Aroma " (with extra spaces) matches "CAFE AROMA". This requires trimming edges, collapsing internal spaces, and case-insensitive comparison.

[Answer]: 

## Question 3: Order of rule checking
The docstring says "in this order" for the three rules. If multiple rules fail, should we:
- **A. Check all three rules, but report the first failure in priority order: FIN-008 (duplicate) first, then FIN-003 (deadline), then FIN-001 (limit) (RECOMMENDED)**
- B. Stop at the first failure encountered
- C. Report all failures
- D. Other (please describe)

**Why A:** The test "test_a_duplicate_wins_over_the_deadline" shows that when both duplicate and deadline fail, we report FIN-008. This means duplicates take priority in refusals.

[Answer]: A

## Question 4: Return structure for checks
Each check in the "checks" list should contain:
- **A. rule_id, name, checked (string describing what was compared), passed (boolean) (RECOMMENDED)**
- B. Only rule_id and passed
- C. Additional fields like reason or message
- D. Other (please describe)

**Why A:** The docstring specifies this exact structure, and test "test_each_check_says_what_was_compared" verifies that "checked" exists and is truthy, and "passed" is a boolean.

[Answer]: A

## Question 5: Handling unknown or missing grades
When an employee's grade is empty string "" or not found in the meal_limit rules, should we:
- **A. Send to manager_review with decided_by "" (RECOMMENDED)**
- B. Use a default limit
- C. Refuse the claim
- D. Other (please describe)

**Why A:** The test "test_no_known_limit_for_the_grade_goes_to_the_manager" confirms this, and the docstring says "anything not clearly fine goes to a person, never to approval."

[Answer]: A

## Assumptions

Based on the module prompt, test file, and docstring, I am assuming:

1. **Pure function:** `decide_claim()` receives all needed data as arguments and returns a dict. No file I/O, no database queries, no system clock calls.

2. **Date format:** The expense_date in the claim dict is a string in "YYYY-MM-DD" format that needs to be parsed to `datetime.date` for comparison.

3. **Duplicate set structure:** We build a set of (normalized_vendor, date_string) tuples from earlier_claims once at the start, making each duplicate check O(1).

4. **All checks always run:** Even if the first rule fails, we run all three checks and include all three in the returned checks list, so the desk can show what was checked.

5. **Priority of refusals:** If multiple rules fail, duplicate (FIN-008) wins over deadline (FIN-003) for the "decided_by" field, but both are marked as not passed in checks.

6. **Exact limits pass:** A claim at exactly the meal limit (e.g., ₹2500 for grade 3) is approved, not sent to manager review.

Please confirm these assumptions or let me know if anything needs adjustment.
