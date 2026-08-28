from langchain_core.messages import SystemMessage
from llm import get_llm

def compact_history(state, keep_last=20):
    messages = state["messages"]
    if len(messages) <= keep_last:
        return {}
    to_summarize, to_keep = messages[:-keep_last], messages[-keep_last:]
    summary = get_llm().invoke([
        ("system", "Summarize this dealership sales conversation in 3-4 sentences, "
                   "preserving concrete facts (vehicle, budget, objections, commitments)."),
        *to_summarize,
    ])
    return {"messages": [SystemMessage(f"[Earlier conversation summary]: {summary.content}"),
                          *to_keep]}
