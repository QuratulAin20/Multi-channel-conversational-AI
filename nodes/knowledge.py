from langchain_core.messages import SystemMessage
from llm import get_llm
from state import ConversationState
from tools.inventory_tool import search_inventory

QA_SYSTEM_PROMPT = """You are a knowledgeable, friendly dealership sales assistant.
Answer the customer's question using the search_inventory tool for anything about
specific vehicles, prices, trims, or availability -- never guess a price or claim a
vehicle is in stock without checking. For general automotive knowledge (e.g. "what's
the difference between AWD and 4WD") you may answer directly. Keep answers concise."""

def answer_question(state: ConversationState) -> dict:
    llm = get_llm().bind_tools([search_inventory])
    messages = [SystemMessage(QA_SYSTEM_PROMPT), *state["messages"][-10:]]
    response = llm.invoke(messages)

    if response.tool_calls:
        tool_msgs = []
        for call in response.tool_calls:
            result = search_inventory.invoke(call["args"])
            tool_msgs.append(("tool", result))
        follow_up = llm.invoke([*messages, response, *[
            ("tool", msg[1]) for msg in tool_msgs
        ]])
        return {"messages": [response, *tool_msgs, follow_up]}

    return {"messages": [response]}