from pydantic import BaseModel
from typing import Literal
from llm import get_llm
from state import ConversationState

class ObjectionClassification(BaseModel):
    category: Literal["price", "trust", "timing", "comparison_shopping", "process_friction", "none"]

PLAYBOOKS = {
    "price": (
        "Acknowledge the concern without apologizing for the price. Pivot to value "
        "(financing options, trade-in value, total cost of ownership). Offer to have "
        "a specialist walk through numbers in person -- do NOT quote a discount."
    ),
    "trust": (
        "Be transparent and specific: mention that pricing/inventory is live and "
        "verifiable, offer to send a direct link or VIN, and invite them to verify "
        "independently. Do not get defensive."
    ),
    "timing": (
        "Respect their timeline explicitly. Offer a no-pressure way to stay in touch "
        "(e.g. a low-commitment appointment or a price-drop alert) rather than pushing "
        "for an immediate decision."
    ),
    "comparison_shopping": (
        "Don't disparage competitors. Highlight concrete differentiators (inventory, "
        "service reputation, financing) and offer a side-by-side in person."
    ),
    "process_friction": (
        "Apologize briefly for the friction, simplify immediately -- offer the single "
        "easiest next step (e.g. 'want me to just text you three time options?')."
    ),
}

def classify_objection(state: ConversationState) -> dict:
    llm = get_llm().with_structured_output(ObjectionClassification)
    result = llm.invoke([
        ("system", "Classify whether the latest customer message raises a sales "
                   "objection and which category it best fits."),
        *state["messages"][-4:],
    ])
    if result.category == "none":
        return {}
    return {"objections_raised": state["objections_raised"] + [result.category]}

def respond_to_objection(state: ConversationState) -> dict:
    category = state["objections_raised"][-1]
    strategy = PLAYBOOKS[category]
    llm = get_llm()
    response = llm.invoke([
        ("system", f"You are a dealership sales assistant handling a customer objection. "
                   f"Strategy for this category ('{category}'): {strategy} "
                   f"Keep the tone warm, brief, and human -- never robotic or scripted-sounding."),
        *state["messages"][-6:],
    ])
    return {"messages": [("ai", response.content)]}