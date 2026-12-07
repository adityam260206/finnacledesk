# Requirements — Module 5: Signed Manager Approval Links

## Goal

Fill in four functions in `links.py` that create and validate signed approval links, and record the manager's decision exactly once. These functions enforce two critical properties: links cannot be forged or altered (cryptographic signature), and only the first click counts (database-level guard).

## Functional Requirements

### FR1: Create cryptographic signatures (function `sign()`)
Create an HMAC-SHA256 signature of a payload string using a secret key, returned as 64 lowercase hexadecimal characters.

**How it will be tested:** Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns the exact expected signature. Verify that different payloads and different keys produce different signatures.

### FR2: Build signed tokens (function `make_token()`)
Construct a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How it will be tested:** Call `make_token("EXP-0035", "approve", LATER, KEY)` and verify the token starts with `"EXP-0035.approve."` and has exactly 3 dots. Verify the signature portion is 64 hex characters.

### FR3: Validate tokens (function `check_token()`)
Check a token's structure, signature, and expiry. Return `(outcome, claim_id, decision)` where outcome is "ok", "invalid", or "expired".

**Validation rules:**
- Claim ID must match pattern `EXP-` followed by digits
- Decision must be exactly "approve" or "reject"
- Expiry must be digits only (1-12 characters)
- Signature must be exactly 64 lowercase hexadecimal characters
- Signature must match the HMAC-SHA256 of the first three parts (use `hmac.compare_digest` for comparison)
- Token is expired if `now >= expires_at`

**Return values:**
- `("invalid", "", "")` for any structural problem or signature mismatch
- `("expired", claim_id, decision)` for a valid but expired token
- `("ok", claim_id, decision)` for a valid unexpired token

**How it will be tested:** Test good tokens return "ok". Test changed letters (in any part) return "invalid". Test wrong-key signatures return "invalid". Test malformed tokens (empty string, wrong number of parts, invalid decision like "pay", nonsense) return "invalid". Test expired tokens return "expired" with the claim_id and decision extracted.

### FR4: Record decisions with "first click wins" (function `record_decision()`)
Update the claim's status to the new status and set `decided_by` to 'manager', but only if the claim's current status is 'manager_review'. Use a single guarded UPDATE statement. Return True if a row was updated (this click was first), False otherwise (already decided or not waiting for manager).

**How it will be tested:** Test that the first call with a waiting claim updates the row and returns True. Test that a second call returns False and changes nothing. Test that a claim not in 'manager_review' status is never changed and returns False.

## Guardrails

### G1: Timing-safe signature comparison
**What must never happen:** An attacker learns how much of a forged signature was correct by measuring how long the comparison takes.

**How code enforces it:** Use `hmac.compare_digest()` to compare signatures, never `==`. This function takes constant time regardless of where the mismatch occurs.

### G2: Atomic "first click wins"
**What must never happen:** Two clicks at the same moment both record their decision, or the second click overwrites the first.

**How code enforces it:** Use one UPDATE with a WHERE clause that includes `status = 'manager_review'`. The database's row-level locking ensures only one UPDATE succeeds. No separate read-then-write: checking the status and then writing would let two clicks both pass the check.

### G3: No transaction commit
**What must never happen:** `record_decision()` commits the transaction, breaking `approvals.py`'s transaction management.

**How code enforces it:** `record_decision()` does not call `conn.commit()`. The caller (`approvals.py`) runs it inside its own transaction and handles commit or rollback.

### G4: Key confidentiality
**What must never happen:** The secret key appears in logs, error messages, or return values where an attacker could read it.

**How code enforces it:** None of the four functions print, log, or return the key. The key is only used internally for HMAC operations.

## Success Criteria

The module is complete when all five checks pass with real output quoted:

1. `uv run pytest tests/test_module5.py` — all tests pass
2. `uv run pytest` — all tests pass, including earlier modules
3. `uv run approvals.py list` — shows at least one waiting claim with Approve and Reject links
4. `uv run approvals.py decide "<Approve link>"` — prints "Decision recorded: approved", then running it again prints "Decision already recorded"
5. `uv run check.py` — passes every line
