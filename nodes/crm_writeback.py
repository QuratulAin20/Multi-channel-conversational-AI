from state import ConversationState
from tools.crm_tool import CRMClient

def make_crm_writeback_node(crm: CRMClient):
    def writeback(state: ConversationState) -> dict:
        last_event = state["channel_log"][-1] if state["channel_log"] else None
        if last_event:
            crm.log_message(state["customer_id"], last_event.channel,
                             last_event.direction, last_event.text)

        stage = state["funnel_stage"]
        if stage == "qualified":
            crm.log_activity(state["customer_id"],
                              f"AI qualified lead — interested in "
                              f"{state['lead'].vehicle_of_interest or 'unspecified vehicle'}, "
                              f"timeframe: {state['lead'].timeframe or 'unspecified'}",
                              "ai_qualification")
        elif stage == "appointment_booked" and state.get("appointment"):
            appt = state["appointment"]
            crm.upsert_appointment(state["customer_id"], appt.date, appt.time, appt.status)
            crm.log_activity(state["customer_id"],
                              f"AI booked appointment for {appt.date} {appt.time}",
                              "ai_appointment")
        elif stage == "needs_human":
            crm.log_activity(state["customer_id"],
                              f"AI escalated to human — reason: {state.get('handoff_reason')}",
                              "ai_escalation")

        crm.update_lead_fields(state["customer_id"], state["lead"].model_dump(exclude_none=True))
        return {}
    return writeback
