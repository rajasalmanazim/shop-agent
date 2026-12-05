import os, json
from dotenv import load_dotenv
from openai import OpenAI
from tools import TOOLS, NEEDS_APPROVAL

load_dotenv()
MODEL = "openai/gpt-oss-120b"
MAX_STEPS = 15

SYSTEM = """You are a shop order assistant. Goal: process every order in orders.txt.
For each order: check stock for each item, save a draft confirmation reply
(mention out-of-stock items), and update stock for items that are available.
Tools:
- read_orders()
- check_stock(item)
- save_draft(customer, message)
- update_stock(item, quantity)
Reply with exactly ONE JSON object per message, never more than one, and no other text:
{"thought": "...", "tool": "tool_name", "args": {...}}
When all orders are done:
{"thought": "...", "tool": "finish", "args": {"summary": "..."}}"""


def get_key():
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return None


def new_state():
    return {
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Start processing orders."},
        ],
        "log": [],
        "steps": 0,
        "pending": None,
        "done": False,
    }


def _ask_llm(messages):
    client = OpenAI(api_key=get_key(), base_url="https://api.groq.com/openai/v1")
    r = client.chat.completions.create(model=MODEL, messages=messages, temperature=0)
    text = r.choices[0].message.content or ""
    start = text.find("{")
    if start == -1:
        raise ValueError("No JSON found in reply")
    obj, _ = json.JSONDecoder().raw_decode(text[start:])
    return obj


def _run_tool(state, tool, args):
    try:
        result = TOOLS[tool](**args)
    except Exception as e:
        result = f"Tool error: {e}"
    state["log"].append({"type": "observe", "text": result})
    state["messages"].append({"role": "user", "content": f"Result: {result}"})


def step(state):
    if state["done"] or state["pending"]:
        return
    if state["steps"] >= MAX_STEPS:
        state["done"] = True
        state["log"].append({"type": "stop", "text": "Step limit reached."})
        return

    state["steps"] += 1
    try:
        action = _ask_llm(state["messages"])
    except Exception as e:
        state["log"].append({"type": "error", "text": f"Bad LLM output: {e}"})
        state["messages"].append(
            {"role": "user", "content": "Invalid JSON. Reply with ONLY one JSON object."}
        )
        return

    tool, args = action.get("tool"), action.get("args", {})
    state["log"].append({"type": "think", "text": action.get("thought", "")})
    state["log"].append({"type": "act", "text": f"{tool}({args})"})
    state["messages"].append({"role": "assistant", "content": json.dumps(action)})

    if tool == "finish":
        state["log"].append({"type": "done", "text": args.get("summary", "Done.")})
        state["done"] = True
    elif tool not in TOOLS:
        state["log"].append({"type": "observe", "text": f"Unknown tool {tool}"})
        state["messages"].append({"role": "user", "content": f"Unknown tool {tool}"})
    elif tool in NEEDS_APPROVAL:
        state["pending"] = {"tool": tool, "args": args}
    else:
        _run_tool(state, tool, args)


def resolve(state, approved):
    p = state["pending"]
    state["pending"] = None
    if approved:
        state["log"].append({"type": "human", "text": "Approved"})
        _run_tool(state, p["tool"], p["args"])
    else:
        state["log"].append({"type": "human", "text": "Rejected"})
        msg = "Human rejected this action."
        state["log"].append({"type": "observe", "text": msg})
        state["messages"].append({"role": "user", "content": f"Result: {msg}"})
