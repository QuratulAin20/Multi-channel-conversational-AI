from langgraph.graph import StateGraph, START, END
from typing import Literal
from state import ConversationState, AppointmentSlot
from llm import get_llm
from tools.calendar_tool import check_availability, book_appointment

def propose_times(state: ConversationState) -> dict:
    llm = get_llm().bind_tools([check_availability])
    response = llm.invoke([
        ("system", "The customer is ready to schedule a visit. Propose 2-3 concrete "
                   "appointment times over the next 3 days. Call check_availability "
                   "for each candidate date before proposing it -- never propose a time "
                   "you haven't verified is open."),
        *state["messages"][-6:],
    ])
    if response.tool_calls:
        tool_results = [check_availability.invoke(c["args"]) for c in response.tool_calls]
        final = llm.invoke([
            *state["messages"][-6:], response,
            *[("tool", r) for r in tool_results],
        ])
        return {"messages": [response, *[("tool", r) for r in tool_results], final],
                "funnel_stage": "appointment_offered"}
    return {"messages": [response], "funnel_stage": "appointment_offered"}


def confirm_booking(state: ConversationState) -> dict:
    """Called once the customer has picked a specific time in this turn's message."""
    llm = get_llm().with_structured_output(AppointmentSlot)
    parsed: AppointmentSlot = llm.invoke([
        ("system", "Extract the exact date (YYYY-MM-DD) and time (HH:MM, 24h) the "
                   "customer just confirmed from the conversation."),
        *state["messages"][-4:],
    ])

    result = book_appointment.invoke({
        "date": parsed.date, "time": parsed.time, "customer_id": state["customer_id"],
    })

    if result == "CONFIRMED":
        parsed.status = "confirmed"
        reply = f"You're all set for {parsed.date} at {parsed.time}. See you then!"
        return {"appointment": parsed, "funnel_stage": "appointment_booked",
                "messages": [("ai", reply)]}

    reply = "That slot just got taken -- want me to check the next closest time?"
    return {"messages": [("ai", reply)]}


def route_scheduling(state: ConversationState) -> Literal["propose_times", "confirm_booking"]:
    return "confirm_booking" if state["last_intent"] == "confirm" else "propose_times"

builder = StateGraph(ConversationState)
builder.add_node("propose_times", propose_times)
builder.add_node("confirm_booking", confirm_booking)
builder.add_conditional_edges(START, route_scheduling)
builder.add_edge("propose_times", END)
builder.add_edge("confirm_booking", END)

scheduling_graph = builder.compile()
