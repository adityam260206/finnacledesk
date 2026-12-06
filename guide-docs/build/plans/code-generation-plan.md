# Code Generation Plan for Module 3a

## Steps

- [x] **Step 1:** Add import for `csv` module at the top of `finnacle_mcp_server/server.py`
  - Add `import csv` after the existing imports

- [x] **Step 2:** Add the CSV reading helper function after `asker_id_from()` and before the Pydantic models
  - Function name: `read_expense_claims(employee_id: str) -> list[dict]`
  - Opens `data/expense_claims.csv` using `csv.DictReader`
  - Filters rows where `row["employee_id"] == employee_id`
  - Converts `row["amount"]` from string to int
  - Sorts by `row["submitted_on"]` descending (newest first)
  - Returns list of claim dictionaries

- [x] **Step 3:** Add empty Pydantic input model after `SearchHandbookInput`
  - Class name: `GetMyExpenseClaimsInput`
  - Inherits from `BaseModel`
  - Body: `pass` (no fields)
  - Docstring: "The checked input of get_my_expense_claims (zero fields)."

- [x] **Step 4:** Add the tool function after the "Module 3a" comment
  - Decorator: `@mcp.tool()`
  - Function signature: `def get_my_expense_claims(ctx: Context) -> str:`
  - Docstring (what the AI model sees):
    - First line: "Get your own expense claims."
    - Blank line
    - Details: What it returns (JSON list of your claims, newest first), no input needed
    - Field descriptions: all eight fields with formats (dates YYYY-MM-DD, amounts in rupees as numbers)
  - Function body:
    - Get asker_id: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
    - Guard clause: `if not asker_id: raise ValueError("No asker_id in request metadata")`
    - Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`
    - Get claims: `claims = read_expense_claims(asker_id)`
    - Return JSON: `return json.dumps(claims, ensure_ascii=False)`

- [x] **Step 8:** Run `uv run check.py` to verify all checks pass

## Notes

- Use `getattr(ctx.request_context.meta, "asker_id", None)` exactly as specified (meta is an object, not a dict)
- Use `logger.info()` for logging (never `print()` which breaks MCP communication)
- Follow the pattern of `search_handbook`: return JSON as string with `ensure_ascii=False`
- The CSV path is `data/expense_claims.csv` relative to the project root (where the server runs)
