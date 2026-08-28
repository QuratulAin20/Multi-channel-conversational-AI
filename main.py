from orchestrator import build_orchestrator
from adapters.sms import SMSAdapter
from identity import IdentityStore
from state import ChannelEvent

def run_console_demo():
    orchestrator, crm = build_orchestrator()
    identity_store = IdentityStore.demo()
    adapter = SMSAdapter()  # no twilio_client => prints to console
    phone = "+15555550123"

    print("Type as the customer. Ctrl+C to quit.\n")
    while True:
        text = input("customer> ")
        customer_id = identity_store.resolve(phone=phone)
        config = {"configurable": {"thread_id": customer_id}}

        existing = orchestrator.get_state(config).values
        base = existing or {
            "customer_id": customer_id, "active_channel": "sms",
            "channel_log": [], "lead": {"customer_id": customer_id},
            "funnel_stage": "new", "last_intent": None, "buying_signal_score": 0,
            "objections_raised": [], "appointment": None, "handoff_reason": None,
            "unanswered_turns": 0,
        }

        result = orchestrator.invoke({
            **base,
            "messages": [("human", text)],
            "channel_log": [ChannelEvent(channel="sms", direction="in", text=text)],
        }, config=config)

        adapter.send(phone, result["messages"][-1].content)

if __name__ == "__main__":
    run_console_demo()