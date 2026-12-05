# Requirements: Module 1 - The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token usage data. The function must handle transient failures with automatic retries and report total time taken.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined in `gemini_client.py`)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** The locked test `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are passed.

### FR2: Return the response text
Extract the answer text from the response's `.text` attribute. If the response has no text (empty string), treat it as an error and retry.

**Test:** The locked test `test_it_returns_the_answer` checks that the reply field contains Gemini's text.

### FR3: Return accurate token counts
Read three counts from `response.usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`  
- `total_token_count` → returned as `total_tokens`

Never estimate or invent these numbers: LangSmith calculates API costs from them. If `usage_metadata` is missing or incomplete, return zeros rather than guessing.

**Test:** The locked test `test_it_returns_the_real_token_counts` verifies the exact counts match what Gemini reported.

### FR4: Retry on failures
If `generate_content()` raises any exception, retry up to 3 attempts total with exponential backoff wait times (start at 1 second, increase each retry, max 4 seconds). Use tenacity: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`.

**Test:** The locked test `test_a_failure_is_retried` verifies a single failure is retried, and `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before giving up.

### FR5: Raise GeminiAPIError after final failure
If all 3 attempts fail, raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`. The handler will convert this to a friendly user message.

**Test:** The locked test `test_it_gives_up_after_three_attempts` expects `GeminiAPIError` after 3 failures.

### FR6: Measure total duration
Return the total seconds elapsed from first attempt through all retries to final success or failure. This shows the actual wait time the employee experienced.

**Test:** The locked test `test_it_reports_how_long_the_call_took` verifies the duration field is a non-negative number.

### FR7: Return structured data
Return a dictionary with three keys:
```python
{
    "reply": str,                    # the answer text, or "" if empty
    "usage_metadata": {              # token counts
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float                # total seconds
}
```

**Test:** All locked tests expect this structure. `handler.py` reads these fields to build the chat response.

## Guardrails

### G1: API key security
The API key is read from the `GEMINI_API_KEY` environment variable (loaded by `load_dotenv()` at module import). The key must never be printed to logs, written to files, or exposed in error messages.

**Enforcement:** Code reads from `os.getenv()` only. No print/log statements include the key. The locked test uses a fake key that never reaches the real API.

**Test:** Manual inspection of code and `uv run check.py` verification step. The finish stage runs a grep on staged files to ensure no keys are committed.

### G2: Preserve tracing
The `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith receives the token counts and model name for cost tracking.

**Enforcement:** The existing decorator line is never modified. The returned `usage_metadata` dict is read by LangSmith.

**Test:** The locked tests verify the function still works with the decorator. Manual inspection confirms the decorator line is unchanged.

### G3: Never estimate tokens
Token counts must come from Gemini's `usage_metadata` only. If metadata is missing, return zeros. Never calculate, estimate, or invent counts.

**Enforcement:** Code reads directly from `response.usage_metadata` fields. If the attribute doesn't exist, use 0 for all counts.

**Test:** The locked test `test_it_returns_the_real_token_counts` checks for exact values from the fake response.

## Success Verification

1. **Unit tests pass:** `uv run pytest tests/test_module1.py` runs all non-live tests successfully (the `@pytest.mark.live` test is skipped unless `RUN_LIVE=1`).

2. **CLI test with real API:** `uv run ask.py "What is FinnacleDesk?" --as E012` prints JSON output with a non-empty `reply` and `usage` showing `total_tokens` greater than zero.

3. **Full system check:** `uv run check.py` passes all 7 checks including the Gemini API test and handler integration test.
