from nodes.handoff import needs_human

def base_state(**overrides):
    state = {
        "last_intent": "ask_pricing", "objections_raised": [], "unanswered_turns": 0,
        "messages": [("human", "how much for the RAV4")], "buying_signal_score": 0,
        "funnel_stage": "qualifying",
    }
    state.update(overrides)
    return state

def test_complaint_triggers_handoff():
    assert needs_human(base_state(last_intent="complaint")) == "customer_complaint"

def test_normal_question_does_not_trigger_handoff():
    assert needs_human(base_state()) is None

def test_repeated_objections_trigger_handoff():
    assert needs_human(base_state(objections_raised=["price", "price", "trust"])) == \
        "repeated_unresolved_objections"