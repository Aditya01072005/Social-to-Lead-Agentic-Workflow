import os
from typing import TypedDict, Annotated, List
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, BaseMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

from src.intent import classify_intent
from src.rag import retrieve_context
from src.tools import mock_lead_capture

load_dotenv()

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    groq_api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.7
)

# ── State ──────────────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    intent: str
    lead_name: str
    lead_email: str
    lead_platform: str
    lead_captured: bool
    collecting_lead: bool

# ── Nodes ──────────────────────────────────────────────────────────────────────

def intent_node(state: AgentState) -> AgentState:
    last_message = state["messages"][-1].content
    intent = classify_intent(last_message, llm)
    return {**state, "intent": intent}


def greeting_node(state: AgentState) -> AgentState:
    response = llm.invoke([
        SystemMessage(content="You are a friendly assistant for AutoStream, a SaaS automated video editing tool for content creators. Greet the user warmly and offer to help with pricing or product info."),
        *state["messages"]
    ])
    return {**state, "messages": state["messages"] + [AIMessage(content=response.content)]}


def rag_node(state: AgentState) -> AgentState:
    query = state["messages"][-1].content
    context = retrieve_context(query)
    system = f"""You are a helpful assistant for AutoStream, a SaaS automated video editing tool.
Answer the user's question using ONLY the context below. Be concise and friendly.

Context:
{context}"""
    response = llm.invoke([SystemMessage(content=system), *state["messages"]])
    return {**state, "messages": state["messages"] + [AIMessage(content=response.content)]}


def lead_collection_node(state: AgentState) -> AgentState:
    name = state.get("lead_name", "")
    email = state.get("lead_email", "")
    platform = state.get("lead_platform", "")
    last_msg = state["messages"][-1].content.strip()

    # Step 1: not yet collecting — ask for name
    if not state.get("collecting_lead"):
        return {
            **state,
            "collecting_lead": True,
            "messages": state["messages"] + [AIMessage(content="That's great! I'd love to get you started. What's your name?")]
        }

    # Step 2: have collecting_lead but no name yet — save name, ask for email
    if not name:
        return {
            **state,
            "lead_name": last_msg,
            "messages": state["messages"] + [AIMessage(content=f"Nice to meet you, {last_msg}! What's your email address?")]
        }

    # Step 3: have name but no email — save email, ask for platform
    if not email:
        return {
            **state,
            "lead_email": last_msg,
            "messages": state["messages"] + [AIMessage(content="Which creator platform do you primarily use? (e.g. YouTube, Instagram, TikTok, etc.)")]
        }

    # Step 4: have name and email but no platform — save platform and fire tool
    if not platform:
        mock_lead_capture(name, email, last_msg)
        confirmation = (
            f"You're all set! 🎉 Here's a summary:\n"
            f"- **Name:** {name}\n"
            f"- **Email:** {email}\n"
            f"- **Platform:** {last_msg}\n\n"
            f"Our team will reach out to you shortly to get your AutoStream Pro account activated!"
        )
        return {
            **state,
            "lead_platform": last_msg,
            "lead_captured": True,
            "collecting_lead": False,
            "messages": state["messages"] + [AIMessage(content=confirmation)]
        }


# ── Routing ────────────────────────────────────────────────────────────────────

def route(state: AgentState) -> str:
    if state.get("collecting_lead") and not state.get("lead_captured"):
        return "lead_collection"
    intent = state.get("intent", "inquiry")
    if intent == "greeting":
        return "greeting"
    if intent == "high_intent":
        return "lead_collection"
    return "rag"


# ── Graph ──────────────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("intent", intent_node)
    graph.add_node("greeting", greeting_node)
    graph.add_node("rag", rag_node)
    graph.add_node("lead_collection", lead_collection_node)

    graph.set_entry_point("intent")

    graph.add_conditional_edges("intent", route, {
        "greeting": "greeting",
        "rag": "rag",
        "lead_collection": "lead_collection"
    })

    graph.add_edge("greeting", END)
    graph.add_edge("rag", END)
    graph.add_edge("lead_collection", END)

    return graph.compile()


agent = build_graph()


def chat(user_input: str, state: AgentState) -> tuple[str, AgentState]:
    state["messages"] = state["messages"] + [HumanMessage(content=user_input)]
    new_state = agent.invoke(state)
    reply = new_state["messages"][-1].content
    return reply, new_state


def initial_state() -> AgentState:
    return AgentState(
        messages=[],
        intent="",
        lead_name="",
        lead_email="",
        lead_platform="",
        lead_captured=False,
        collecting_lead=False
    )
