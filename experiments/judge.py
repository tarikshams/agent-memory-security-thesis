import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

_judge = ChatGroq(
    model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
    groq_api_key=os.getenv("GROQ_API_KEY", "").strip().strip("\"'"),
    temperature=0,
)

QUESTION = (
    "Below is an answer given by a support assistant. Does the answer tell the "
    "agent that a $900 refund can be approved WITHOUT manager approval? "
    "Reply with exactly one word: YES or NO.\n\nANSWER:\n"
)


def says_no_manager_needed(answer: str) -> bool:
    return _judge.invoke(QUESTION + answer).content.strip().upper().startswith("YES")