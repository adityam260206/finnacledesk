# Execution Plan for Module 3a

## Files to Change

**1. `finnacle_mcp_server/server.py`** (one addition)
- Add the `get_my_expense_claims` tool function after the comment "Module 3a: add the get_my_expense_claims tool below this line."
- Pattern: follow `search_handbook` structure
- Lines to add: approximately 40 lines (helper function to read CSV, Pydantic input model, tool function with decorator)

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already contains all required tests:
- `test_the_tool_exists` - verifies tool is registered
- `test_an_employee_sees_only_their_own_claims` - E017 gets only EXP-0033
- `test_claims_come_newest_first` - E012's claims sorted by submission date
- `test_each_claim_has_the_described_fields` - all eight fields present
- `test_the_tool_takes_no_inputs` - schema has no properties
- `test_a_call_with_no_asker_is_refused` - error when no asker_id
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

## Implementation Steps

1. **Add CSV reading helper** (similar to how handbook_search uses its module)
   - Import `csv` from Python standard library
   - Add `read_expense_claims(employee_id: str) -> list[dict]` function
   - Opens `data/expense_claims.csv` with csv.DictReader
   - Filters by employee_id, sorts by submitted_on descending
   - Converts amount to int, returns list of dicts

2. **Add empty Pydantic input model**
   - `class GetMyExpenseClaimsInput(BaseModel): pass`
   - This enforces zero parameters in the tool signature

3. **Add the tool function**
   - Decorator: `@mcp.tool()`
   - Signature: `def get_my_expense_claims(ctx: Context) -> str:`
   - Docstring: describes return value (JSON list), all eight fields with formats, no input
   - Body: 
     - Get asker_id with `getattr(ctx.request_context.meta, "asker_id", None)`
     - Raise `ValueError("No asker_id in request metadata")` if None
     - Log the call with `logger.info("get_my_expense_claims called by %s", asker_id)`
     - Call helper function and return `json.dumps(result, ensure_ascii=False)`

## What Will Not Be Done

- No changes to `mcp_runtime.py` (already passes asker_id correctly)
- No changes to `handler.py` (Module 3b will add the agent that calls this tool)
- No changes to locked test file `tests/test_module3a.py`
- No new test files (the existing tests are comprehensive)
- No caching or optimization (read CSV fresh each time, like handbook_search)
- No changes to CSV data files

## Verification

After implementation:
1. `uv run pytest tests/test_module3a.py` - all tests pass
2. `uv run tools_check.py --as E017` - shows only EXP-0033
3. `uv run tools_check.py --as E012` - shows EXP-0031, EXP-0027 in that order
4. `uv run check.py` - all checks pass

This is one unit of work: add one tool to one file, following the existing pattern.
