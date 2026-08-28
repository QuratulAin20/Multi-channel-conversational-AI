from pydantic import BaseModel, Field
from typing import Literal
from llm import get_llm
from state import ConversationState

class IntentResult(BaseModel):
    intent: Literal[
        "ask_vehicle_info", "ask_pricing", "ask_availability",
        "raise_objection", "request_appointment", "provide_info",
        "confirm", "decline", "small_talk", "complaint", "other"
    ]
    buying_signal_delta: int = Field(
        description="-2 to +3. How much this message should move the buying-signal "
                    "score. E.g. 'when can I test drive it' = +3; 'just looking' = -1."
    )
    extracted_facts: dict = Field(
        default_factory=dict,
        description="Any lead facts mentioned this turn, e.g. "
                    "{'budget_monthly': 450, 'vehicle_of_interest': '2024 RAV4'}"
    )

INTENT_SYSTEM_PROMPT = """You are the intent-classification layer for a car dealership
assistant. Read the latest customer message in context and classify it. Be conservative
with buying_signal_delta -- most routine questions are 0. Only extract facts the customer
actually stated; never invent numbers."""

def classify_intent(state: ConversationState) -> dict:
    llm = get_llm().with_structured_output(IntentResult)
    result: IntentResult = llm.invoke([
        ("system", INTENT_SYSTEM_PROMPT),
        *state["messages"][-6:],   # short rolling window is enough for intent
    ])

    lead = state["lead"].model_copy(update={
        k: v for k, v in result.extracted_facts.items() if hasattr(state["lead"], k)
    })

    return {
        "last_intent": result.intent,
        "lead": lead,
        "buying_signal_score": state.get("buying_signal_score", 0) + result.buying_signal_delta,
    }
