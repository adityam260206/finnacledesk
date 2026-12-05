# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill the body of the `call_gemini()` function. The existing imports, constants, error class, and `@traceable` decorator remain unchanged.

**What changes:**
- Replace `raise NotImplementedError(...)` with the implementation
- Add timing measurement around the API call
- Add retry logic with tenacity decorator on an inner helper function
- Call Gemini API with correct parameters
- Extract response text and token counts
- Return the structured dictionary

**What stays the same:**
- All imports at the top
- `MODEL_NAME` constant
- `GeminiAPIError` class definition
- `@traceable` decorator line
- Function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

## Files NOT Changed

The module prompt specifies these files are given and already work:
- `handler.py` - message orchestration
- `main.py` - FastAPI server
- `ask.py` - CLI tool
- `check.py` - verification script
- `ui/` directory - chat page frontend
- `tests/test_module1.py` - locked test file
- `pyproject.toml` - dependencies and versions
- `.env` - API keys (never opened or modified)

## Tests to Write

No new test files required. The locked tests in `tests/test_module1.py` cover all requirements:
- `test_it_returns_the_answer` - FR2: response text extraction
- `test_it_returns_the_real_token_counts` - FR3: accurate token counts
- `test_it_sends_the_question_and_the_instruction` - FR1: correct API call
- `test_it_reports_how_long_the_call_took` - FR6: duration measurement
- `test_a_failure_is_retried` - FR4: retry logic
- `test_it_gives_up_after_three_attempts` - FR4 & FR5: max retries and error handling
- `test_live_gemini_answers` - integration test with real API (skipped by default)

## Implementation Approach

**Strategy:** Use an inner function with tenacity's retry decorator to handle the actual API call, then wrap it in an outer timing measurement.

**Why this approach:**
- Tenacity's decorator naturally handles the retry count and exponential backoff
- Measuring time outside the retry wrapper captures the total duration including wait periods
- The inner function keeps the retry logic clean and testable
- The structure allows the `@traceable` decorator to see the complete operation

**Steps:**
1. Create inner function `_make_call()` that calls Gemini and returns the response
2. Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(...))`
3. In the outer function, capture start time
4. Call the inner function in a try-except block
5. If all retries fail, raise `GeminiAPIError`
6. Extract text and token counts from successful response
7. Calculate duration and return the structured dict

## What We Will NOT Do

- Not adding logging beyond what already exists (the module's logger is configured but not required for the basic implementation)
- Not creating additional test files (the locked tests are sufficient)
- Not modifying any other files in the project
- Not adding input validation for message_text or system_instruction (the caller handles this)
- Not handling response streaming or multi-turn conversations (Module 1 is single-turn only)
