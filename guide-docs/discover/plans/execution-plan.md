# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
**What:** Fill in the `decide_claim()` function body (currently raises NotImplementedError).

**Why:** This is the only file that needs modification for Module 4. The function signature and docstring are already complete.

**Changes:**
- Parse the expense_date string to a `datetime.date` object
- Build a set of normalized (vendor, date) tuples from earlier_claims for O(1) duplicate lookup
- Check FIN-001: amount <= meal_limit for the employee's grade
- Check FIN-003: (today - expense_date).days <= 30
- Check FIN-008: (normalized_vendor, expense_date) not in duplicate set
- Determine decision and decided_by based on which checks passed
- Return dict with decision, decided_by, and checks list

## Tests to Write

**No new test files needed.** The locked test file `tests/test_module4.py` contains 12 tests that fully cover the requirements. I will not modify this file.

If I want to add exploratory tests during development, I'll create `tests/test_module4_extra.py` as a separate file, but this is optional.

## Tests to Run

1. **`uv run pytest tests/test_module4.py -v`** - Run the 12 locked tests to verify the implementation
2. **`uv run pytest`** - Run all tests to ensure no regression in earlier modules
3. **`uv run ask.py --receipt receipts/RC-14.png --as E012`** then **`uv run ask.py "Yes, file it" --as E012`** - Integration test through the chat flow
4. **`uv run check.py`** - Verify code quality and project standards

## What We Will Not Do

- **No changes to any other files:** The given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`) remain untouched.
- **No changes to the locked test:** `tests/test_module4.py` stays exactly as is.
- **No additional features:** We implement only the three rules (FIN-001, FIN-003, FIN-008) as specified. Any enhancements (like logging, metrics, or additional validation) can be suggested at the end but not built now.
- **No external dependencies:** The function uses only Python standard library (`datetime` module). No new packages.

## Implementation Order

1. Add helper function to normalize vendor names (strip, collapse spaces, uppercase)
2. Parse expense_date string to date object
3. Build duplicate detection set from earlier_claims
4. Implement FIN-001 check (meal limit)
5. Implement FIN-003 check (deadline)
6. Implement FIN-008 check (duplicate)
7. Determine overall decision and decided_by based on check results
8. Build and return the result dict
9. Run tests and verify
