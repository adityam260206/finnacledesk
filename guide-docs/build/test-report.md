# Test Report - Module 2

## Unit Tests
**Command:** `uv run pytest tests/test_module2.py`
**Result:** All tests passed
```
......s                                                                  [100%]
6 passed, 1 skipped in 1.20s
```
- 6 tests passed (rule splitting, search retrieval, citation filtering)
- 1 skipped (live test, only runs with RUN_LIVE=1)

---

## Index Build
**Command:** `uv run build_index.py`
**Result:** Successfully indexed 12 rules
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

---

## CLI Integration Tests

### Test 1: Meal limit question (should cite FIN-001)
**Command:** `uv run ask.py "What is my meal limit?" --as E012`
**Result:** ✓ FIN-001 cited correctly
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "score": 0.72
  }
],
"confidence": {
  "level": "verified",
  "score": 0.72
}
```
Only FIN-001 appears in citations (also mentioned HR-017 in reply text, but that wasn't in search results, so correctly excluded).

### Test 2: Made-up rule (should NOT cite FIN-099)
**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
**Result:** ✓ No citations for FIN-099
```json
"reply": "The handbook passages provided do not cover rule FIN-099...",
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```
No citations field present (correctly omitted when no rules are cited).

---

## Code Quality Check
**Command:** `uv run check.py`
**Result:** All 8 checks passed
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

---

## Summary
All tests pass. The three functions implement RAG correctly:
1. **split_into_rules():** Parses 12 rules with proper boundaries
2. **search():** Returns passages sorted by similarity with scores in [0, 1]
3. **found_rule_ids():** Filters citations to prevent hallucinated sources
