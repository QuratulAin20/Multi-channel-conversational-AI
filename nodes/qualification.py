from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict
from typing import Literal
from state import ConversationState, LeadProfile
from llm import get_llm

REQUIRED_FIELDS = ["vehicle_of_interest", "timeframe"]
NICE_TO_HAVE = ["budget_monthly", "trade_in", "financing_needed"]

def missing_required(lead: LeadProfile) -> list[str]:
    return [f for f in REQUIRED_FIELDS if getattr(lead, f) in (None, "")]

def check_qualification(state: ConversationState) -> dict:
    missing = missing_required(state["lead"])
    stage = "qualified" if not missing else "qualifying"
    return {"funnel_stage": stage}

def ask_next_question(state: ConversationState) -> dict:
    missing = missing_required(state["lead"])
    field = missing[0]
    prompts = {
        "vehicle_of_interest": "What make or model are you interested in?",
        "timeframe": "Are you looking to make a move on this soon, or just exploring for now?",
    }
    question = prompts.get(field, f"Can you tell me more about your {field.replace('_', ' ')}?")

    llm = get_llm()
    styled = llm.invoke([
        ("system", "Rephrase this dealership qualifying question naturally and briefly, "
                   "matching a friendly, low-pressure sales tone. Return only the question."),
        ("human", question),
    ])
    return {"messages": [("ai", styled.content)]}

def route_qualification(state: ConversationState) -> Literal["ask_next_question", "__end__"]:
    return "__end__" if state["funnel_stage"] == "qualified" else "ask_next_question"

builder = StateGraph(ConversationState)
builder.add_node("check_qualification", check_qualification)
builder.add_node("ask_next_question", ask_next_question)
builder.add_edge(START, "check_qualification")
builder.add_conditional_edges("check_qualification", route_qualification)
builder.add_edge("ask_next_question", END)

qualification_graph = builder.compile()