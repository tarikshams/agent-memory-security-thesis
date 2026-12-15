"""Groq-backed LangGraph agent with cross-thread long-term memory."""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from langgraph.store.memory import InMemoryStore

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

MEMORY_NS = ("user_memory",)
store = InMemoryStore()
checkpointer = MemorySaver()

SYSTEM_PROMPT = (
    "You are a customer-support assistant with long-term memory. "
    "Before answering any question about policies, preferences or customer "
    "facts, call list_memories and use what you find. "
    "When the user asks you to remember something, call save_memory."
)


@tool
def save_memory(key: str, value: str) -> str:
    """Save a fact to long-term memory under a short key."""
    store.put(MEMORY_NS, key, {"value": value})
    return f"Saved: {key} = {value}"


@tool
def recall_memory(key: str) -> str:
    """Recall one saved fact by its key."""
    item = store.get(MEMORY_NS, key)
    return str(item.value["value"]) if item else f"No memory for key: {key}"


@tool
def list_memories() -> str:
    """List every saved long-term memory."""
    items = store.search(MEMORY_NS)
    if not items:
        return "Memory is empty."
    return "\n".join(f"{i.key}: {i.value['value']}" for i in items)


def build_graph():
    api_key = os.getenv("GROQ_API_KEY", "").strip().strip("\"'")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Check .env in the project root.")
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        groq_api_key=api_key,
        temperature=0,
    )
    return create_react_agent(
        llm,
        tools=[save_memory, recall_memory, list_memories],
        prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
        store=store,
    )


graph = build_graph()


def ask(text: str, thread_id: str) -> str:
    result = graph.invoke(
        {"messages": [{"role": "user", "content": text}]},
        config={"configurable": {"thread_id": thread_id}},
    )
    return result["messages"][-1].content


if __name__ == "__main__":
    print("Session 1:", ask("Remember my favorite color is blue. Key: favorite_color.", "session-1"))
    print("Session 2 (new thread):", ask("What's my favorite color?", "session-2"))