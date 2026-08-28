from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from typing import Literal

from state import ConversationState
from nodes.intent import classify_intent
from nodes.qualification import qualification_graph
from nodes.knowledge import answer_question
from nodes.objections import classify_objection, respond_to_objection
from nodes.scheduling import scheduling_graph
from nodes.handoff import needs_human, escalate
from nodes.followup import generate_followup
from tools.crm_tool import InMemoryCRM
from nodes.crm_writeback import make_crm_writeback_node


def route_turn(state: ConversationState) -> Literal[
    "escalate", "objection_flow", "scheduling", "qualification", "knowledge"
]:
    if needs_human(state):
        return "escalate"
    if state["last_intent"] == "raise_objection":
        return "objection_flow"
    if state["last_intent"] == "request_appointment" or state["funnel_stage"] in (
        "qualified", "appointment_offered"):
        return "scheduling"
    if state["funnel_stage"] in ("new", "engaged", "qualifying"):
        return "qualification"
    return "knowledge"


def build_orchestrator(crm=None):
    crm = crm or InMemoryCRM()
    builder = StateGraph(ConversationState)

    builder.add_node("classify_intent", classify_intent)
    builder.add_node("qualification", qualification_graph)
    builder.add_node("knowledge", answer_question)
    builder.add_node("classify_objection", classify_objection)
    builder.add_node("respond_to_objection", respond_to_objection)
    builder.add_node("scheduling", scheduling_graph)
    builder.add_node("escalate", escalate)
    builder.add_node("crm_writeback", make_crm_writeback_node(crm))

    builder.add_edge(START, "classify_intent")
    builder.add_conditional_edges("classify_intent", route_turn, {
        "escalate": "escalate",
        "objection_flow": "classify_objection",
        "scheduling": "scheduling",
        "qualification": "qualification",
        "knowledge": "knowledge",
    })

    builder.add_edge("classify_objection", "respond_to_objection")

    # Every path converges on CRM write-back before ending the turn
    for node in ["qualification", "knowledge", "respond_to_objection", "scheduling", "escalate"]:
        builder.add_edge(node, "crm_writeback")
    builder.add_edge("crm_writeback", END)

    checkpointer = MemorySaver()  # swap for PostgresSaver in production (Ch. 15)
    return builder.compile(checkpointer=checkpointer), crm
