from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

INTENT_SYSTEM_PROMPT = """You are an intent classifier for AutoStream, a SaaS video editing company.
Classify the user's message into exactly one of these intents:
- greeting: casual hello, hi, hey, how are you, etc.
- inquiry: questions about product, pricing, features, plans, policies
- high_intent: user wants to sign up, buy, try, subscribe, or start a plan

Respond with ONLY one word: greeting, inquiry, or high_intent."""


def classify_intent(message: str, llm: ChatGroq) -> str:
    response = llm.invoke([
        SystemMessage(content=INTENT_SYSTEM_PROMPT),
        HumanMessage(content=message)
    ])
    intent = response.content.strip().lower()
    if intent not in ("greeting", "inquiry", "high_intent"):
        return "inquiry"
    return intent
