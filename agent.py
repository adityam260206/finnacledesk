"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content objects
    ai_calls: int
    steps: list
    tool_results: list
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Get available tools once at the start
    tools = await list_tools(session)
    
    # Define the model step node
    async def model_step(state: AgentState) -> dict:
        """Call the model with the current conversation."""
        result = await call_model(state["conversation"], tools)
        
        new_ai_calls = state["ai_calls"] + 1
        new_steps = state["steps"] + [ai_step(new_ai_calls, result)]
        new_conversation = state["conversation"] + [result["content"]]
        
        # Update reply if the model provided text
        new_reply = result["text"] if result["text"] else state["reply"]
        
        # Accumulate tokens
        usage = result["usage_metadata"]
        new_input = state["input_tokens"] + usage["input_tokens"]
        new_output = state["output_tokens"] + usage["output_tokens"]
        new_total = state["total_tokens"] + usage["total_tokens"]
        
        return {
            "conversation": new_conversation,
            "ai_calls": new_ai_calls,
            "steps": new_steps,
            "reply": new_reply,
            "input_tokens": new_input,
            "output_tokens": new_output,
            "total_tokens": new_total,
        }
    
    # Define the tool step node
    async def tool_step_node(state: AgentState) -> dict:
        """Execute all tools the model requested."""
        # Get the last message (the model's response with tool calls)
        last_content = state["conversation"][-1]
        tool_calls = [p.function_call for p in last_content.parts if p.function_call]
        
        calls_and_results = []
        new_steps = list(state["steps"])
        new_tool_results = list(state["tool_results"])
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                calls_and_results.append((call, result))
                new_tool_results.append({"name": call.name, "data": result})
            except Exception as e:
                result = e
                calls_and_results.append((call, e))
            
            new_steps.append(tool_step(call.name, result, time.time() - start))
        
        # Create the tool reply message for Gemini
        tool_message = tool_reply(calls_and_results)
        new_conversation = state["conversation"] + [tool_message]
        
        return {
            "conversation": new_conversation,
            "steps": new_steps,
            "tool_results": new_tool_results,
        }
    
    # Define the routing function
    def should_continue(state: AgentState) -> str:
        """Decide whether to call tools or end."""
        # Check if we've hit the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(p.function_call for p in last_content.parts if p.function_call)
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    graph.set_entry_point("model")
    
    app = graph.compile()
    
    # Initialize state and invoke
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    
    final_state = await app.ainvoke(initial_state)
    
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
