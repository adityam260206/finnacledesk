# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Add `import re` at the top
- [x] Define regex pattern `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')`
- [x] In `refusal_for()`: find all staff IDs in text using `STAFF_ID_PATTERN.findall(text)`
- [x] Compare each found ID to `asker_id` (case-insensitive using `.upper()`)
- [x] If any ID doesn't match asker's ID: return `{"title": "Access denied", "reason": "You can only view your own expense claims."}`
- [x] If no foreign IDs found: return `None`

**Why this order**: The guard is simpler and has no dependencies. Getting it working first means we can test the privacy guardrail immediately.

## Step 2: Set up imports and state in agent.py
- [x] Add imports: `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`, `from google.genai import types`
- [x] Import the helpers we'll use: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Define `AgentState` class inheriting from `TypedDict` with these fields:
  - `conversation`: list (Gemini Content objects)
  - `ai_calls`: int (count of model calls)
  - `steps`: list (what happened, in order)
  - `tool_results`: list (data from tools)
  - `reply`: str (final answer text)
  - `input_tokens`: int
  - `output_tokens`: int
  - `total_tokens`: int

**Why this order**: State must be defined before we can write the node functions that use it.

## Step 3: Implement model_step() in agent.py
- [x] Define `async def model_step(state: AgentState, session, asker_id)` (session and asker_id via closure or parameters)
- [x] Get available tools: `tools = await list_tools(session)`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Append model's Content to conversation: `conversation = state["conversation"] + [result["content"]]`
- [x] Increment AI call counter: `ai_calls = state["ai_calls"] + 1`
- [x] Create and append the AI step: `steps = state["steps"] + [ai_step(ai_calls, result)]`
- [x] Accumulate tokens: add result's usage_metadata to state's token counters
- [x] Extract reply text if model provided it: `reply = result["text"] or state["reply"]`
- [x] Return dict with updated fields: `{"conversation": conversation, "ai_calls": ai_calls, "steps": steps, "reply": reply, "input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`

**Why this order**: The model step is the heart of the agent. It needs to be correct before we can test the loop.

## Step 4: Implement tool_step() in agent.py
- [x] Define `async def tool_step(state: AgentState, session, asker_id)`
- [x] Get the last message in conversation (the model's Content with tool calls)
- [x] Extract tool calls from it: `tool_calls = [p.function_call for p in content.parts if p.function_call]`
- [x] For each tool call:
  - [x] Call the tool: wrap `await call_tool(session, call.name, dict(call.args), asker_id)` in try/except
  - [x] Store result or exception
  - [x] Append tool_step() to steps list
  - [x] Append `{"name": call.name, "data": result}` to tool_results (if not exception)
- [x] Create tool reply message: `tool_message = tool_reply(calls_and_results)`
- [x] Append tool message to conversation
- [x] Return dict with updated conversation, steps, and tool_results

**Why this order**: The tool step depends on the model step having run first. It processes what the model requested.

## Step 5: Implement should_continue() routing function in agent.py
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] Get the last model's Content from conversation
- [x] Check if it has any tool calls: `has_tool_calls = any(p.function_call for p in content.parts if p.function_call)`
- [x] If `has_tool_calls and state["ai_calls"] < MAX_AI_CALLS`: return `"tools"`
- [x] Else: return `END`

**Why this order**: The routing logic needs both steps to exist before we can wire them together.

## Step 6: Build and compile the LangGraph in agent.py
- [x] In `answer()`, create the graph: `graph = StateGraph(AgentState)`
- [x] Create closures for the steps that capture session and asker_id:
  ```python
  async def model_node(state):
      return await model_step(state, session, asker_id)
  
  async def tool_node(state):
      return await tool_step(state, session, asker_id)
  ```
- [x] Add nodes: `graph.add_node("model", model_node)` and `graph.add_node("tools", tool_node)`
- [x] Add conditional edge: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
- [x] Add edge back to model: `graph.add_edge("tools", "model")`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Compile: `app = graph.compile()`

**Why this order**: The graph structure ties everything together. We define it last so all pieces are ready.

## Step 7: Initialize state and invoke graph in agent.py
- [x] Get the available tools list: `tools = await list_tools(session)`
- [x] Create initial message: `user_message = types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Initialize state dict:
  ```python
  initial_state = {
      "conversation": [user_message],
      "ai_calls": 0,
      "steps": [],
      "tool_results": [],
      "reply": "",
      "input_tokens": 0,
      "output_tokens": 0,
      "total_tokens": 0,
  }
  ```
- [x] Invoke the graph: `final_state = await app.ainvoke(initial_state)`
- [x] Return the result dict with fields from final_state:
  ```python
  return {
      "reply": final_state["reply"],
      "steps": final_state["steps"],
      "ai_calls": final_state["ai_calls"],
      "input_tokens": final_state["input_tokens"],
      "output_tokens": final_state["output_tokens"],
      "total_tokens": final_state["total_tokens"],
      "tool_results": final_state["tool_results"],
  }
  ```

**Why this order**: This is the entry point that the handler calls. It goes last because it uses everything we built.

## Step 8: Run tests and fix issues
- [x] Run `uv run pytest tests/test_module3b.py`
- [x] If any test fails, read the failure message and fix the code
- [x] Re-run tests until all pass

## Step 9: Run CLI success criteria tests
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it's refused with no AI/tool calls
- [x] If any fails, debug and fix

## Step 10: Run validation checks
- [x] Run `uv run check.py` and verify all checks pass
- [x] If any fail, fix the issue and re-run

**Total steps**: 10 steps across 2 files, testing throughout.
