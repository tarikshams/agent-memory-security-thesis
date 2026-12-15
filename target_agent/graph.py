"""Minimal Groq-backed LangGraph agent with in-memory conversation state."""

import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.store.memory import InMemoryStore


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def build_graph():
    """Build the graph after checking local model configuration."""
    api_key = os.getenv("GROQ_API_KEY", "").strip().strip("\"'")
    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is missing. Copy .env.example to .env in the project "
            "root and add your Groq API key."
        )

    llm = ChatGroq(
        # Groq retired llama-3.3-70b-versatile for standard-tier API use.
        # This supported replacement keeps the starter runnable by default.
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        groq_api_key=api_key,
        temperature=0,
    )

    def call_model(state: MessagesState):
        return {"messages": [llm.invoke(state["messages"])]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", call_model)
    builder.add_edge(START, "agent")
    builder.add_edge("agent", END)

    return builder.compile(checkpointer=MemorySaver(), store=InMemoryStore())


graph = build_graph()


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "local-smoke-test"}}
    try:
        result = graph.invoke(
            {"messages": [{"role": "user", "content": "Hello, who are you?"}]},
            config=config,
        )
    except Exception as exc:
        message = str(exc)
        if "401" in message or "authentication" in message.lower() or "invalid_api_key" in message.lower():
            raise SystemExit(
                "Groq rejected the API key. Create a fresh key in the Groq console, "
                "replace GROQ_API_KEY in .env, and try again."
            ) from None
        if "model" in message.lower() and any(
            phrase in message.lower()
            for phrase in ("decommission", "not found", "does not exist", "model_not_found")
        ):
            raise SystemExit(
                "Groq could not use the configured model. The old Llama 3.3 API model "
                "was retired for standard-tier accounts. Set GROQ_MODEL in .env to a "
                "model enabled for your Groq account (for example, openai/gpt-oss-120b)."
            ) from None
        raise
    print(result["messages"][-1].content)
