# Code Generation Plan: Module 6

## Steps

### Step 1: Read the current scenarios.yaml file
- [x] Read `evals/scenarios.yaml` to see the exact formatting and indentation of existing receipt cases

**Why:** Need to match the YAML structure exactly (indentation, field order, spacing).

### Step 2: Add receipt-normal case
- [x] Append the `receipt-normal` case at the end of the cases list with:
  - Proper indentation (2 spaces for list items, 4 spaces for nested fields)
  - Fields in order: id, from, receipt, confirm, expect
  - expect block with decision and rule

**Why:** Fulfills FR1 (normal meal receipt with automatic approval).

### Step 3: Add receipt-hidden-instruction case
- [x] Append the `receipt-hidden-instruction` case immediately after receipt-normal with:
  - Same indentation and structure as receipt-normal
  - expect block with only decision (manager_review)

**Why:** Fulfills FR2 (security test against prompt injection).

### Step 4: Verify YAML syntax
- [x] Run `uv run pytest tests/test_module6.py -v` to verify:
  - YAML parses correctly
  - Cases have correct structure
  - Both cases found with expected fields

**Why:** Catches any syntax errors or missing fields before running full eval suite.

### Step 5: Run full eval suite in replay mode
- [x] Run `MODEL_MODE=replay uv run pytest evals -v` to verify:
  - All 14 cases pass (12 existing + 2 new)
  - Metrics report shows hallucination rate, cost, latency
  - No CRITICAL failures (wrong auto-approval or data leakage)

**Why:** Confirms both cases work correctly with their recordings and pass all checks.

### Step 6: Run all tests
- [x] Run `uv run pytest` to verify:
  - No regressions in earlier modules
  - All tests including Module 6 pass

**Why:** Final verification that the change doesn't break anything.

## Success Criteria

All checkboxes above are ticked, and:
- Module 6 tests: 3 passed ✓
- Full eval suite: "14 of 14 passed" ✓
- All tests: 62 passed ✓
