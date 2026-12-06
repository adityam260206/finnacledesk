# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What changes**: Implement `refusal_for(text, asker_id)` function.

**Current state**: Function raises NotImplementedError.

**Changes**:
- Add regex import: `import re`
- Define pattern: `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')`
- Find all staff IDs in the text using `findall()`
- Compare each found ID against `asker_id` (case-insensitive)
- Return `{"title": "...", "reason": "..."}` if any other employee's ID found
- Return `None` if no IDs found or only the asker's own ID

**Lines affected**: Replace lines 4-13 (the function body).

### 2. `agent.py`
**What changes**: Implement `answer(session, text, asker_id)` function as a LangGraph StateGraph.

**Current state**: Function raises NotImplementedError.

**Changes**:
- Add imports: `from typing import TypedDict, Annotated`, `from operator import add`, `from langgraph.graph import StateGraph, END`
- Define `AgentState` TypedDict with 8 fields: conversation, ai_calls, steps, tool_results, reply, input_tokens, output_tokens, total_tokens
- Define `model_step(state)` async function: calls list_tools and call_model, increments ai_calls, appends ai_step, accumulates tokens, appends model's Content to conversation
- Define `tool_step(state)` async function: for each tool call, calls call_tool with asker_id, appends tool_step, stores result in tool_results, appends tool_reply to conversation
- Define `should_continue(state)` function: returns "tools" if model requested tools AND ai_calls < MAX_AI_CALLS, else END
- Build graph: create StateGraph, add nodes for model_step and tool_step, add conditional edge from model_step, add edge from tool_step back to model_step, set entry point to model_step, compile
- Initialize state with user's message and invoke the graph
- Return dict with reply, steps, ai_calls, tokens, and tool_results

**Lines affected**: Replace lines 15-39 (the entire function body).

## Tests to Write

No new test files needed. The locked tests in `tests/test_module3b.py` already cover:
- Guard: refuses other employee IDs, allows own ID or no ID
- Agent: calls tools, returns ordered steps, accumulates tokens, stops at limit
- Integration: two messages through the chat route

If we want additional tests, they would go in `tests/test_module3b_extra.py` (not required for this module).

## What We Will Not Do

Per the module prompt and checklist:
- **Conversation memory**: Not implemented; each message is independent
- **Questions back to user**: Not implemented; the agent doesn't ask clarifying questions
- **YAML allow-list**: Not implemented; no pre-approved question patterns
- **Multi-turn debugging UI**: The steps list shows what happened, but no interactive debugging
- **Tool retry logic**: If a tool fails, the error goes back to the model; no automatic retry in the agent
- **Parallel tool execution**: Tools requested by the model run sequentially in a for loop

## Order of Work

1. Implement `guard.refusal_for()` in `guard.py`
2. Implement `agent.answer()` in `agent.py`
3. Run tests: `uv run pytest tests/test_module3b.py`
4. Run CLI scenarios from success criteria
5. Run `uv run check.py`
6. Fix any issues that surface

Total: 2 functions in 2 files, testing as we go.
