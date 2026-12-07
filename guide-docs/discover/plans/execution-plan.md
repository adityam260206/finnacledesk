# Execution Plan — Module 5

## Files to change

### 1. `links.py` (modify)
Fill in four functions that are currently `raise NotImplementedError(...)`:

1. **`sign(payload: str, key: bytes) -> str`**
   - Use `hmac.new()` with the key, payload (UTF-8 encoded), and SHA256 algorithm
   - Return the hex digest in lowercase (64 characters)

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Join claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on that payload
   - Return the payload with the signature appended: `f"{payload}.{signature}"`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Validate token structure: split by dots, expect exactly 4 parts
   - Validate claim_id matches pattern `EXP-\d+` (regex or manual check)
   - Validate decision is "approve" or "reject"
   - Validate expires_at is 1-12 digits
   - Validate signature is exactly 64 lowercase hex characters
   - Verify the signature using `hmac.compare_digest()` against `sign()` of the first three parts
   - If any check fails, return `("invalid", "", "")`
   - Check expiry: if `now >= int(expires_at)`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use `conn.execute()` with parameters `(new_status, claim_id)`
   - Check the row count: `cursor.rowcount`
   - Return `True` if rowcount is 1, `False` if 0
   - Do not call `conn.commit()`

**Order:** Fill in the functions in this sequence: `sign()`, `make_token()`, `check_token()`, `record_decision()`. Each depends on the previous ones for testing.

## Tests to run

1. **`uv run pytest tests/test_module5.py`** — the locked tests that check all four functions
2. **`uv run pytest`** — verify earlier modules' tests still pass
3. **`uv run approvals.py list`** — manual check that the approval flow works end-to-end
4. **`uv run approvals.py decide "<link>"`** — verify "first click wins" behavior
5. **`uv run check.py`** — code quality and style checks

## What we will not do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging, printing, or error handling beyond what the docstrings specify
- Create extra validation functions or classes — keep it simple, four functions only
- Add any web routes or UI changes — the manager's pages already exist
- Modify the database schema or add indexes
