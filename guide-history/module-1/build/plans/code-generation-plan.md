# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up timing and create Gemini client
- [x] Capture the start time with `time.time()` at the beginning of `call_gemini()`
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why:** We need the start time before any retries begin to measure total duration. The client object is required to call the API.

---

### Step 2: Define the inner retry function
- [x] Create an inner function `_make_call()` that takes no parameters (it will use the client and parameters from the outer scope)
- [x] Add the tenacity retry decorator: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside `_make_call()`, call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object from `_make_call()`

**Why:** The tenacity decorator automatically handles retry count and exponential backoff. Defining it as an inner function keeps the retry logic isolated and allows the outer function to measure total time.

---

### Step 3: Call the API with error handling
- [x] Wrap the call to `_make_call()` in a try-except block
- [x] In the except clause, catch all exceptions and raise `GeminiAPIError("Gemini API unavailable after 3 attempts")`
- [x] Store the response in a variable

**Why:** After 3 failed attempts, tenacity will let the exception bubble up. We catch it and convert it to our custom `GeminiAPIError` that the handler expects.

---

### Step 4: Extract response text and token counts
- [x] Get the reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Check if `response.usage_metadata` exists
- [x] If it exists, read:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] If `usage_metadata` doesn't exist, set all three counts to `0`

**Why:** The tests expect specific field names. We need to handle the case where metadata might be missing (guardrail G3: never estimate tokens, use 0 instead).

---

### Step 5: Calculate duration and return result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Build and return the result dictionary with keys: `reply`, `usage_metadata`, and `duration`
- [x] The `usage_metadata` value should be a dict with keys: `input_tokens`, `output_tokens`, `total_tokens`

**Why:** This matches the structure that `handler.py` and the tests expect. The duration includes all retry waits, giving the true wait time.

---

## Verification After Implementation

After completing all steps:
1. Run `uv run pytest tests/test_module1.py` to verify all locked tests pass
2. Run `uv run check.py` to verify system integration
3. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real API
