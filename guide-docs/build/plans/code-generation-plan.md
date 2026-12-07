# Code Generation Plan — Module 5

This plan fills in the four functions in `links.py` in dependency order. Each step adds one complete function.

## Steps

- [x] **Step 1: Implement `sign()` function**
  - Import `hmac` and `hashlib` at the top of `links.py`
  - Create HMAC with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
  - Return `hmac_obj.hexdigest()` (lowercase hex)
  - Verify: the signature is exactly 64 lowercase hex characters

- [x] **Step 2: Implement `make_token()` function**
  - Build payload: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign(payload, key)` to get the signature
  - Return `f"{payload}.{signature}"`
  - Verify: token has exactly 3 dots, ends with 64 hex characters

- [x] **Step 3: Implement `check_token()` function**
  - Import `re` at the top for regex pattern matching
  - Split token by `.` and check for exactly 4 parts; if not, return `("invalid", "", "")`
  - Unpack parts: `claim_id, decision, expires_at_str, provided_sig = parts`
  - Validate claim_id matches `^EXP-\d+$` using `re.match()`
  - Validate decision is in `{"approve", "reject"}`
  - Validate expires_at_str matches `^\d{1,12}$` using `re.match()`
  - Validate provided_sig matches `^[0-9a-f]{64}$` using `re.match()`
  - If any validation fails, return `("invalid", "", "")`
  - Compute expected signature: `sign(f"{claim_id}.{decision}.{expires_at_str}", key)`
  - Compare signatures using `hmac.compare_digest(provided_sig, expected_sig)`
  - If signatures don't match, return `("invalid", "", "")`
  - Parse expiry: `expires_at = int(expires_at_str)`
  - Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
  - Otherwise return `("ok", claim_id, decision)`
  - Verify: handles all test cases (good token → "ok", changed letter → "invalid", expired → "expired")

- [x] **Step 4: Implement `record_decision()` function**
  - Execute UPDATE with WHERE clause: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - Pass parameters: `(new_status, claim_id)`
  - Get the cursor from `conn.execute()`
  - Check `cursor.rowcount`: return `True` if 1, `False` if 0
  - Do not call `conn.commit()`
  - Verify: first click returns True and updates row, second click returns False and changes nothing

- [x] **Step 5: Run all tests**
  - Run `uv run pytest tests/test_module5.py` and verify all 10 tests pass
  - Run `uv run pytest` and verify all tests (including earlier modules) pass
  - Run `uv run check.py` and verify no errors

- [x] **Step 6: Manual verification with approval commands**
  - Run `uv run approvals.py list` to see waiting claims with links
  - Copy an Approve link from the output
  - Run `uv run approvals.py decide "<link>"` and verify "Decision recorded: approved"
  - Run the same command again and verify "Decision already recorded"
