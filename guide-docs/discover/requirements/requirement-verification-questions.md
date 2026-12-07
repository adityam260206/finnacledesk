# Requirements Verification Questions — Module 5

## Question 1: Token validation order
When `check_token()` finds multiple problems (for example, the token is both malformed and expired), which outcome should it return?

**Options:**
- A. Return "invalid" for any structural problem first, only check expiry if the structure and signature are valid
- B. Return "expired" if the expiry timestamp can be parsed, even if the signature is wrong
- C. Check expiry first, then structure and signature
- D. Other (please describe)

**Recommended:** A — invalid takes precedence. If the signature doesn't match, we shouldn't trust any part of the token, including its expiry timestamp.

[Answer]: 

---

## Question 2: Claim ID pattern strictness
The tests show claim IDs like `EXP-0035`. Should `check_token()` validate that the claim_id part matches this exact pattern (uppercase EXP, hyphen, digits)?

**Options:**
- A. Yes, enforce the pattern `EXP-` followed by digits only
- B. Accept any non-empty string as a claim_id
- C. Accept anything except dots (since dots are the token separator)
- D. Other (please describe)

**Recommended:** A — the tests use this pattern, and enforcing it means a malformed token with garbage in the claim_id position gets caught early as "invalid".

[Answer]: 

---

## Question 3: Expiry boundary behavior
When `now` equals `expires_at` exactly, is the token expired or still valid?

**Options:**
- A. Expired (the test shows `check_token(make_token(..., NOW, KEY), KEY, NOW)[0] == "expired"`)
- B. Still valid (expires only after the timestamp)
- C. Other (please describe)

**Recommended:** A — the test explicitly checks this case and expects "expired" when now equals expires_at.

[Answer]: 

---

## Question 4: Empty or whitespace-only tokens
How should `check_token()` handle an empty string or whitespace-only token?

**Options:**
- A. Return `("invalid", "", "")`
- B. Raise an exception
- C. Return `("expired", "", "")`
- D. Other (please describe)

**Recommended:** A — the test includes empty strings in the "badly formed token" cases, and the expected result is `("invalid", "", "")`.

[Answer]: A

---

## Question 5: Decision word validation
Should `check_token()` validate that the decision part is exactly "approve" or "reject"?

**Options:**
- A. Yes, only accept "approve" or "reject"
- B. Accept any string in the decision position
- C. Accept any string except dots
- D. Other (please describe)

**Recommended:** A — the token form in the docstring specifies "decision (approve or reject)", and the test shows tokens with other decision words should be invalid.

[Answer]: A

---

## Question 6: Row count interpretation in `record_decision()`
If the guarded UPDATE in `record_decision()` changes 0 rows, what does that mean?

**Options:**
- A. Either the claim doesn't exist, or its status wasn't 'manager_review' (someone already decided, or the claim was never sent for manager review)
- B. Only means the claim was already decided
- C. Only means the claim doesn't exist
- D. Other (please describe)

**Recommended:** A — the WHERE clause checks both the claim_id AND status = 'manager_review', so 0 rows means at least one of those conditions wasn't met. The function should return False for any reason the update didn't happen.

[Answer]: A

---

## Assumptions

Based on the given files and tests, I am making these assumptions:

1. **Token separator is always a dot** — the token format is `claim_id.decision.expiry.signature`, using `.` as the delimiter
2. **Signature is always lowercase hex** — the tests check for lowercase hex characters, and `sign()` should produce lowercase output
3. **Expiry timestamps are Unix timestamps** — integer seconds since 1970-01-01 UTC, as shown in the tests with values like `1_800_000_000`
4. **The key is always 32 bytes** — the test uses `b"k" * 32`, matching the 32 bytes that `approvals.py` creates with `secrets.token_bytes(32)`
5. **HMAC-SHA256 produces exactly 64 hex characters** — SHA256 outputs 32 bytes, which becomes 64 hex characters
6. **The payload for signing joins the parts with dots** — `sign("EXP-0035.approve.1800172800", KEY)` in the test shows the first three parts of the token joined with dots
7. **`record_decision()` should not raise exceptions** — it returns a boolean to indicate success or failure, so the caller can handle both cases gracefully

Are these assumptions correct, or should any be changed?
