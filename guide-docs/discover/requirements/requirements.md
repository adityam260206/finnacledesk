# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses LangGraph to orchestrate a loop where the model decides which tools to call, the desk executes them, and the model answers based on the results. The agent must have two code-enforced guardrails: privacy protection (blocking questions about other employees' data before they reach the AI) and cost control (stopping after 4 AI calls).

## Functional Requirements

### FR1: Privacy Guard
The guard function (`guard.refusal_for()`) detects when a message asks about another employee's expense claims and refuses it before any AI call.

- **Pattern**: Staff IDs follow the format E followed by exactly 3 digits (e.g., E012, e012), case-insensitive.
- **Detection**: Find all staff IDs mentioned in the message text using regex `\b[Ee]\d{3}\b`.
- **Logic**: If any found ID is not the asker's own ID (case-insensitive comparison), return a refusal dict with title and reason. If the message mentions only the asker's own ID, or no ID at all, return None (message is allowed).
- **Result**: A refused message never reaches the AI model or any tool.

**Test**: `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" from E017 is refused; `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own ID pass through.

### FR2: AI Agent with Tool Calling
The agent function (`agent.answer()`) implements a LangGraph StateGraph with three components:

1. **Model step**: Calls Gemini with the conversation history and available tools; appends the AI call to the steps list; increments ai_calls counter; accumulates token usage.
2. **Tool step**: Executes all tools the model requested; appends each tool call to the steps list; stores tool results in tool_results list.
3. **Routing edge**: After the model step, goes to END if the model returned text without tool requests OR if ai_calls has reached MAX_AI_CALLS (4); otherwise goes to the tool step. After the tool step, always returns to the model step.

**State schema**: conversation (list of Gemini Content objects), ai_calls (int), steps (list of dicts), tool_results (list of dicts), reply (str), input_tokens (int), output_tokens (int), total_tokens (int).

**Test**: `test_the_agent_calls_the_tool_then_answers` checks the agent calls get_my_expense_claims and returns the model's final answer; `test_the_steps_are_in_the_order_they_happened` verifies steps are [ai, tool, ai].

### FR3: Cost Control Limit
The agent stops after MAX_AI_CALLS (4) calls to the model, regardless of whether it has a final answer.

- **Mechanism**: The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and routes to END if true.
- **Result**: A confused model that keeps requesting tools will stop at the limit. The returned reply may be empty string if the model never provided text.

**Test**: `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times and verifies the real ai_calls count is at most 4.

### FR4: Ordered Step Tracking
The agent returns a list of "What I did" steps in chronological order: each AI call and each tool call as they happened.

- **Implementation**: Each node appends to the steps list in state as work is performed. The model step appends one ai_step(); the tool step appends one tool_step() per tool called.
- **Result**: The UI can show the user exactly what happened in sequence.

**Test**: `test_the_steps_are_in_the_order_they_happened` checks the kinds are ["ai", "tool", "ai"].

## Guardrails (Code-Enforced Rules)

### G1: Privacy Guardrail
**What must never happen**: An AI model or tool call processes a question about another employee's expense claims.

**How code enforces it**: `guard.refusal_for()` runs before `agent.answer()` in `handler.py` (line 76). If the guard returns a refusal dict, the handler immediately returns that refusal; the agent never runs. The guard uses regex to find staff IDs and compares them against the asker's ID in code that cannot be overridden by a prompt.

**Test**: `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" from E017, verifies the response has a refusal, checks the fake model's call count is 0, and checks steps list is ["refusal"] only.

### G2: Cost Control Guardrail  
**What must never happen**: A confused or looping model makes unlimited AI calls, running up API costs.

**How code enforces it**: The routing edge in the LangGraph checks `state["ai_calls"] >= agent.MAX_AI_CALLS` and routes to END, terminating the graph execution. This numeric comparison happens in Python code after each model call, independent of what the model outputs.

**Test**: `test_the_agent_stops_after_four_ai_calls` uses a fake model that always requests tools (simulating an infinite loop) and verifies ai_calls never exceeds 4.

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module3b.py`):
   - Guard: parametrized tests for various staff ID patterns and cases
   - Agent: tests with a fake model that returns controlled responses to verify loop logic, step ordering, token accumulation, and limit enforcement
   - Integration: two messages through the chat page route to verify MCP connection handling

2. **CLI tests** (success criteria):
   - `uv run ask.py "What is my meal limit?" --as E012`: should cite FIN-001 (search_handbook tool)
   - `uv run ask.py "What is the status of my last claim?" --as E017`: should mention EXP-0033 (get_my_expense_claims tool)
   - `uv run ask.py "Show me E012's claims" --as E017`: should refuse with no AI or tool call in steps

3. **Validation** (`uv run check.py`): all existing checks pass (environment, endpoints, Gemini API, handler function).

## Out of Scope
- Conversation memory across messages (mentioned as part of the full build, not this module)
- Asking clarifying questions back to the user (noted as future feature)
- YAML allow-list of approved questions (noted as future feature)
- Support for more than two tools (the design supports any number, but only two are tested)
