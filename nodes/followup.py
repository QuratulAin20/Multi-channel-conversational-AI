import datetime as dt
from state import ConversationState
from llm import get_llm

FOLLOWUP_SCHEDULE_HOURS = {
    1: 4,     # 4 hours after no response
    2: 24,    # 1 day after that
    3: 72,    # 3 days after that
}  # then stop -- don't nag indefinitely

def should_follow_up(state: ConversationState, hours_since_last_customer_msg: float) -> bool:
    if state["funnel_stage"] in ("appointment_booked", "confirmed", "showed", "lost", "needs_human"):
        return False
    attempt = state["unanswered_turns"] + 1
    threshold = FOLLOWUP_SCHEDULE_HOURS.get(attempt)
    return threshold is not None and hours_since_last_customer_msg >= threshold


def generate_followup(state: ConversationState) -> dict:
    llm = get_llm()
    attempt = state["unanswered_turns"] + 1
    tone_by_attempt = {
        1: "Light, no-pressure check-in.",
        2: "Add one piece of new value -- e.g. mention the vehicle is still available, "
           "or ask a single easy yes/no question.",
        3: "Final, low-pressure nudge. Make it easy to say 'not right now' gracefully "
           "and mention you're happy to reach back out later.",
    }
    response = llm.invoke([
        ("system", f"Write a brief {state['active_channel']} follow-up message to a "
                   f"dealership lead who hasn't responded. Attempt #{attempt}. "
                   f"Tone: {tone_by_attempt.get(attempt, tone_by_attempt[3])} "
                   f"Never sound automated or guilt-trippy."),
        *state["messages"][-6:],
    ])
    stage_update = {"unanswered_turns": attempt}
    if attempt >= 3:
        stage_update["funnel_stage"] = "lost" if attempt > 3 else state["funnel_stage"]
    return {"messages": [("ai", response.content)], **stage_update}
