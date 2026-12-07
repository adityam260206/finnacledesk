# Module 4: Code Generation Plan

## Implementation Steps

### Step 1: Create vendor normalization helper function
- [x] Add `_normalize_vendor(vendor: str) -> str` function inside `claim_rules.py`
- [x] Strip leading/trailing whitespace
- [x] Replace multiple consecutive spaces with single space
- [x] Convert to uppercase
- [x] Return normalized string

### Step 2: Parse expense date and build duplicate set
- [x] At start of `decide_claim()`, parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`
- [x] Build set of `(normalized_vendor, expense_date_string)` tuples from `earlier_claims`
- [x] Use set comprehension with `_normalize_vendor()` for each earlier claim

### Step 3: Implement FIN-001 meal limit check
- [x] Get employee grade from `claim["grade"]`
- [x] Look up meal limit in `rules["meal_limit"]` dict
- [x] Handle missing grade (not in dict or empty string): mark as failed
- [x] Compare `claim["amount"]` <= limit (exact match passes)
- [x] Create check dict with rule_id="FIN-001", name, checked string showing "₹amount vs ₹limit for grade X", passed boolean

### Step 4: Implement FIN-003 deadline check
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Check if age <= `rules["max_age_days"]` (30)
- [x] Create check dict with rule_id="FIN-003", name, checked string showing "X days old, limit Y days", passed boolean

### Step 5: Implement FIN-008 duplicate check
- [x] Normalize current claim's vendor with `_normalize_vendor(claim["vendor"])`
- [x] Check if `(normalized_vendor, claim["expense_date"])` exists in duplicate set
- [x] Create check dict with rule_id="FIN-008", name, checked string describing duplicate status, passed boolean

### Step 6: Determine overall decision
- [x] Create checks list containing all three check dicts in order: FIN-001, FIN-003, FIN-008
- [x] If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
- [x] Else if FIN-003 failed (deadline): decision="refused", decided_by="FIN-003"
- [x] Else if FIN-001 failed (over limit or unknown grade): decision="manager_review", decided_by=""
- [x] Else all passed: decision="approved", decided_by="AUTO-001"

### Step 7: Build and return result dictionary
- [x] Return dict with keys: decision, decided_by, checks
- [x] Remove the `raise NotImplementedError` line

### Step 8: Run module 4 tests
- [x] Execute `uv run pytest tests/test_module4.py -v`
- [x] Verify all 12 tests pass
- [x] Fix any failures

### Step 9: Run full test suite
- [x] Execute `uv run pytest`
- [x] Verify all tests pass (including earlier modules)
- [x] Fix any regressions

### Step 10: Run integration test
- [x] Execute `uv run ask.py --receipt receipts/RC-14.png --as E012`
- [x] Execute `uv run ask.py "Yes, file it" --as E012`
- [x] Verify output shows "Approved automatically (AUTO-001)"

### Step 11: Run code quality check
- [x] Execute `uv run check.py`
- [x] Verify all lines PASS
- [x] Fix any style or quality issues

### Step 12: Write test report
- [x] Document all test results with actual command output
- [x] Quote the pytest summary line, check.py output, and integration test result
- [x] Confirm all checklist items pass
