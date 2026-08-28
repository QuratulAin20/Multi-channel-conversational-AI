from langgraph.types import interrupt
from state import ConversationState

def needs_human(state: ConversationState) -> str | None:
    """Returns a handoff reason string, or None if the AI should keep going."""
    if state["last_intent"] == "complaint":
        return "customer_complaint"
    if len(state["objections_raised"]) >= 3:
        return "repeated_unresolved_objections"
    if state["unanswered_turns"] >= 4:
        return "unresponsive_after_multiple_attempts"
    if any(word in state["messages"][-1][1].lower()
           for word in ["speak to a person", "talk to someone", "human", "manager"]):
        return "explicit_human_request"
    if state.get("buying_signal_score", 0) >= 8 and state["funnel_stage"] == "appointment_booked":
        return "hot_lead_ready_for_live_handoff"   # good news handoff, not a failure case
    return None


def escalate(state: ConversationState) -> dict:
    reason = needs_human(state)
    decision = interrupt({
        "type": "handoff_request",
        "reason": reason,
        "customer_id": state["customer_id"],
        "funnel_stage": state["funnel_stage"],
        "summary_context": state["messages"][-6:],
    })
    # `decision` is whatever the human app resumes with, e.g.
    # {"action": "human_takeover"} or {"action": "return_to_ai", "note": "..."}
    if decision.get("action") == "human_takeover":
        return {"funnel_stage": "needs_human", "handoff_reason": reason}
    return {"handoff_reason": None}  # human declined, AI resumes
