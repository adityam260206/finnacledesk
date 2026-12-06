# Requirements Verification Questions - Module 3b

## Q1: Staff ID Pattern Matching
When checking for staff IDs in the guard, should we match only the exact pattern of a letter E followed by exactly 3 digits (E012, e012), or should we also catch variations like E12, E0012, or other letter prefixes?

**Options:**
A. Match only E followed by exactly 3 digits (case-insensitive)
B. Match E followed by 2-4 digits to catch slight variations
C. Match any letter followed by digits
D. Other (please describe)

**Recommended:** A
**Reason:** The employee data shows all staff IDs are in E### format, and the tests specifically mention E012/e012 format. Keeping it strict avoids false positives.

[Answer]:A

---

## Q2: Multiple Staff IDs in One Message
If a message mentions multiple different staff IDs (e.g., "Compare E012's claims with E013's claims"), should the guard:

**Options:**
A. Refuse if ANY staff ID mentioned is not the asker's own
B. Refuse only if ALL staff IDs mentioned are not the asker's own
C. Allow if the asker's own ID is among those mentioned
D. Other (please describe)

**Recommended:** A
**Reason:** The security principle is that any reference to another employee's data should be blocked. If E017 asks about E012 and E013, that's asking about other people's data.

[Answer]:A

---

## Q3: LangGraph State Structure
What fields should the LangGraph state TypedDict contain?

**Options:**
A. Only: conversation (list of Contents), ai_calls (int), steps (list), tool_results (list), reply (str), usage counters
B. Add: asker_id, session, tools_list to avoid passing them separately
C. Minimal: just conversation and ai_calls, compute everything else in the final step
D. Other (please describe)

**Recommended:** A
**Reason:** The state needs to track the conversation for Gemini, count AI calls for the limit, accumulate steps and tool_results for the return value, and track usage. Session and asker_id can be passed via closure or node parameters.

[Answer]:A

---

## Q4: Agent Routing Logic
When should the agent stop and return?

**Options:**
A. Stop if: (1) model returns text without tool calls, OR (2) ai_calls reaches MAX_AI_CALLS
B. Stop if: (1) model returns text without tool calls, OR (2) ai_calls exceeds MAX_AI_CALLS, OR (3) same tool called twice in a row
C. Only stop when ai_calls reaches MAX_AI_CALLS or model provides text
D. Other (please describe)

**Recommended:** A
**Reason:** The spec says "after the answer or after 4 AI calls". An answer means the model returned text without requesting tools. The limit is a hard stop regardless of whether there's a final answer.

[Answer]:A

---

## Q5: Tool Call Error Handling
If a tool call fails (returns an error), should the agent:

**Options:**
A. Pass the error back to the model in the tool result, let it see the error and respond or retry
B. Stop immediately and return an error response
C. Skip that tool and continue with other tool calls if any
D. Other (please describe)

**Recommended:** A
**Reason:** The model should see tool failures and can decide whether to try a different tool or tell the user what went wrong. The model_tools.py already has tool_step() that handles errors, and tool_reply() accepts exceptions.

[Answer]:A

---

## Q6: State Update Pattern
How should we update the state in each node?

**Options:**
A. Return a dict with only the fields that changed; LangGraph merges them
B. Return the complete new state dict every time
C. Mutate the state dict directly in the node function
D. Other (please describe)

**Recommended:** A
**Reason:** LangGraph's standard pattern is to return a partial dict that gets merged into the state. This is cleaner and avoids accidentally losing fields.

[Answer]:A

---

## Assumptions

1. **Employee ID format is always E + 3 digits**: The CSV shows all IDs are E012, E013, etc. We'll match this pattern case-insensitively.

2. **Guard runs synchronously**: guard.refusal_for() is a plain function (not async), called before the agent, so it doesn't need MCP or any async operations.

3. **Agent state is scoped to one message**: Each call to agent.answer() is independent. No state is preserved between messages (conversation memory is noted as "not part of this module").

4. **Tool results are JSON-serializable**: The MCP tools return data that can be stored in the state and returned directly (lists, dicts, strings, numbers).

5. **LangGraph version 1.2.16 API**: We'll use the StateGraph API as it existed in version 1.2.16. The key pattern is: define state, add nodes (functions that take and return state), add edges, compile, and invoke.

6. **Steps list ordering**: We append to the steps list as work happens: model step -> tool step -> model step, keeping the chronological order.
