# Requirements for Module 3a: get_my_expense_claims Tool

## Goal
Add a secure MCP tool that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another's, because the system provides the asker's identity, not the AI model.

## Functional Requirements

**FR1: Return only the asker's claims**  
The tool returns all expense claims where `employee_id` matches the asker, sorted by `submitted_on` descending (newest submission first).  
*Test:* `test_an_employee_sees_only_their_own_claims` and `test_claims_come_newest_first` verify E017 sees only EXP-0033, and E012 sees EXP-0031 before EXP-0027.

**FR2: Include all claim fields**  
Each claim includes all eight CSV fields: claim_id, employee_id, expense_date, vendor, category, amount (as a number), status, decided_by (empty string if blank), and submitted_on. Dates use YYYY-MM-DD format.  
*Test:* `test_each_claim_has_the_described_fields` checks all eight fields are present and expense_date is "2026-12-07".

**FR3: No inputs**  
The tool accepts no parameters. The model cannot specify an employee_id. A Pydantic model with no fields enforces this.  
*Test:* `test_the_tool_takes_no_inputs` verifies the tool's input schema has no properties.

**FR4: Clear tool description**  
The docstring describes what the tool returns (a JSON list of claims), each field and its format (dates as YYYY-MM-DD, amounts in rupees as numbers), and that it takes no input.  
*Test:* Manual review of the docstring; the AI model reads this to decide when to use the tool.

**FR5: Handle unknown employees gracefully**  
If the asker_id is not in the CSV or has no claims, return an empty JSON list `[]`.  
*Test:* `test_an_unknown_employee_gets_no_claims` verifies E999 gets `[]`.

## Guardrails

**G1: Asker from system only**  
The asker_id comes from `ctx.request_context.meta.asker_id`, read with `getattr()`. This is set by `mcp_runtime.py`, never by the model. If `asker_id` is missing, the tool raises an error: `"No asker_id in request metadata"`.  
*Test:* `test_a_call_with_no_asker_is_refused` verifies a call with no metadata fails with an error mentioning "asker".  
*Enforcement:* The tool reads `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` and immediately raises `ValueError` if it's None.

**G2: No output to stdout**  
The MCP server communicates over stdout. Any print statement breaks the connection. All logging uses `logger.info()` to stderr.  
*Test:* `test_the_tool_exists` and all tests pass, proving the server stays connected.  
*Enforcement:* Use `logger.info()` for diagnostics, never `print()`.

**G3: Input validation**  
A Pydantic model with zero fields (`class GetMyExpenseClaimsInput(BaseModel): pass`) ensures the tool signature enforces no arguments.  
*Test:* `test_the_tool_takes_no_inputs` checks the schema has no properties.  
*Enforcement:* The function signature has only `ctx: Context` as a parameter.

## How Requirements Are Tested

| Requirement | Test Method |
|---|---|
| FR1 | `test_an_employee_sees_only_their_own_claims`, `test_claims_come_newest_first` |
| FR2 | `test_each_claim_has_the_described_fields` |
| FR3 | `test_the_tool_takes_no_inputs` |
| FR4 | Manual review of docstring in code |
| FR5 | `test_an_unknown_employee_gets_no_claims` |
| G1 | `test_a_call_with_no_asker_is_refused` |
| G2 | All tests pass (server stays connected) |
| G3 | `test_the_tool_takes_no_inputs` |

Additional integration tests: `tools_check.py --as E017` and `--as E012` verify correct filtering in a realistic call. `check.py` confirms code quality.
