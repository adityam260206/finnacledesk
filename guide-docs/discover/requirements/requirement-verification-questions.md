# Requirements Verification Questions - Module 1

## Question 1: Timing measurement scope
When measuring the `duration` returned by `call_gemini()`, should we include only the actual API call time, or the total time including all retry waits?

**Options:**
- A. Only the final successful API call's time
- B. Total time from first attempt through all retries until success or final failure ✓ **(recommended)**
- C. Sum of all individual API call times, excluding wait periods
- D. Other (please describe)

**Reasoning:** The desk needs to know the real wait an employee experienced. If Gemini was busy and we retried twice with exponential backoff, the total duration tells the desk (and monitoring tools) about the actual service quality the user received.

[Answer]: B

---

## Question 2: Empty response handling
If Gemini returns a response but with no text (empty string), should we:

**Options:**
- A. Treat it as an error and retry ✓ **(recommended)**
- B. Return empty string as a valid reply
- C. Raise GeminiAPIError immediately
- D. Other (please describe)

**Reasoning:** An empty response from Gemini likely indicates a problem. Retrying gives Gemini another chance to provide a proper answer. The tests expect a text response.

[Answer]: A

---

## Question 3: Token count missing or zero
If Gemini's response doesn't include `usage_metadata` or returns zero for token counts, should we:

**Options:**
- A. Set all counts to 0 and return the response ✓ **(recommended)**
- B. Raise an error and retry
- C. Estimate based on message length
- D. Other (please describe)

**Reasoning:** Missing metadata is rare but possible. Since LangSmith relies on accurate counts for cost tracking, returning zeros is safer than inventing numbers. The monitoring will show zeros and alert you that something's wrong with the API response format.

[Answer]: A

---

## Question 4: Retry on which errors
Which types of errors should trigger a retry?

**Options:**
- A. All exceptions from `generate_content()` ✓ **(recommended)**
- B. Only network-related errors (timeouts, connection failures)
- C. Only specific HTTP status codes (503, 429)
- D. Other (please describe)

**Reasoning:** Gemini might be overloaded (503), rate-limited (429), or have temporary network issues. Retrying on all exceptions is simpler and handles unknown transient errors. If it's a permanent failure (like invalid API key), three quick attempts will fail and raise `GeminiAPIError`.

[Answer]: A

---

## Question 5: Final error message content
When all 3 retry attempts fail, what should the `GeminiAPIError` message contain?

**Options:**
- A. Generic message: "Gemini API unavailable after 3 attempts" ✓ **(recommended)**
- B. The last exception's full message
- C. A list of all failures encountered
- D. Other (please describe)

**Reasoning:** The error message goes into logs, but `handler.py` already shows the user a friendly message ("having trouble connecting"). A short, generic error is enough for debugging without exposing implementation details or potentially sensitive API error messages.

[Answer]: A

---

## Assumptions
1. The `GEMINI_API_KEY` environment variable is always set when `call_gemini()` runs (the calling code and tests ensure this).
2. The `MODEL_NAME` constant and `@traceable` decorator are already correctly configured in the given code.
3. The response from `generate_content()` has a `.text` attribute for the reply and `.usage_metadata` with the token count fields.
4. Tenacity's retry decorator will wrap the entire function call, so duration measurement needs to happen outside the retried section.
