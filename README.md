# Multi-Channel Conversational AI System

A general-purpose, working prototype of a multi-channel (Voice/SMS/Email)
conversational AI platform, built with **LangGraph**. It's designed around one
core idea: **a customer is one person, not one session per channel** — the
same conversation, memory, and business logic follow them whether they text,
call, or email in.

The included demo is configured for an automotive dealership sales use case
(vehicle inventory, appointment booking), but the architecture underneath is
general-purpose — the same graph shape works for real estate, insurance,
home services, healthcare scheduling, or any business that needs to qualify
leads, answer questions, and book appointments across multiple channels.
Swap the tools and prompts, and the orchestration logic stays the same.

It's a prototype, not a production system: the knowledge base, calendar, and
CRM are in-memory mocks so you can run the whole thing locally with just an
LLM API key.

---

## What it does

On every incoming message, a LangGraph graph runs:

```
customer message
      │
      ▼
 classify intent + engagement/buying signal
      │
      ▼
 ┌─────────────────────────────────────────────┐
 │  route based on conversation stage + intent   │
 │                                                │
 │  needs a human?  ───────────► escalate         │
 │  raised an objection? ──────► objection handler│
 │  ready to schedule? ────────► scheduling agent │
 │  still being qualified? ────► qualifying Qs     │
 │  otherwise ─────────────────► grounded Q&A      │
 └─────────────────────────────────────────────┘
      │
      ▼
 write activity to the (mock) CRM
      │
      ▼
 reply returned
```

At any point you can inspect the conversation's business state — the same
thing a sales or support manager would see in a real CRM:

- **Conversation stage** (new → qualifying → qualified → appointment offered → booked)
- **Engagement score** — a running read on how close to converting the customer seems
- **Lead profile** — key details extracted automatically from the conversation
- **Booked appointment**, if one was made
- **Escalation flag**, if the AI handed off to a human
- **Activity log** — every tool call and business decision, timestamped

## Key design points

These hold regardless of what industry you point the system at:

- **Actions are real transactions, not sentences.** The AI can only report
  that something happened (booked, confirmed, updated) after the
  corresponding tool call actually succeeds.
- **Facts always come from a tool call**, never from the model's own memory —
  pricing, availability, and specifics are looked up, not recalled.
- **Business logic lives in plain Python, not prompts.** Which fields are
  required to qualify a lead, and when to escalate to a human, are explicit
  functions the graph routes on — not something buried in an LLM instruction.
- **One conversation, one memory.** All state (stage, lead profile, objections
  raised, etc.) is keyed on a single `customer_id`, so voice, SMS, and email
  all feed into the same continuous conversation instead of three separate
  sessions.

---

## Requirements

- Python 3.10+
- An API key for one of:
  - **Anthropic** (default — `claude-sonnet-4-6`)
  - **OpenAI** (`gpt-4o` or similar)

## Setup

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install langgraph langchain-core langchain-anthropic langchain-openai pydantic
```

> You only need `langchain-anthropic` **or** `langchain-openai`, whichever
> provider you plan to use.

## Running the orchestrator

Set your API key as an environment variable, then invoke the graph per
conversation turn, keyed by `customer_id`:

```python
from orchestrator import build_orchestrator
from state import LeadProfile

orchestrator = build_orchestrator()
customer_id = "cust_0001"
config = {"configurable": {"thread_id": customer_id}}

state = orchestrator.invoke({
    "customer_id": customer_id,
    "active_channel": "sms",
    "lead": LeadProfile(customer_id=customer_id),
    "funnel_stage": "new",
    "last_intent": None,
    "buying_signal_score": 0,
    "objections_raised": [],
    "appointment": None,
    "handoff_reason": None,
    "unanswered_turns": 0,
    "messages": [("human", "hey what do you have available")],
}, config=config)

print(state["messages"][-1].content)
```

Every subsequent call with the same `config` (same `thread_id`) continues the
same conversation — that's what makes it possible for a customer to text,
then call, then email, and have it all feel like one ongoing conversation
instead of three separate ones.

Try a realistic flow:
- State what you're interested in and your timeframe → the lead profile fills in and the stage advances
- Ask a specifics question → a real lookup tool call happens (visible in the activity log)
- Ask to schedule → the scheduling agent checks availability and proposes times
- Confirm a time → a real appointment gets booked

## Adapting it to a different industry

The graph, routing, and state model don't need to change — only the pieces
below do:

| To adapt for... | Change this |
|---|---|
| What gets looked up (inventory, listings, policies, services) | The lookup tool (swap `search_inventory` for your own data source) |
| What gets booked (appointments, consultations, viewings, calls) | The scheduling tool (swap `check_availability` / `book_appointment` for your real calendar system) |
| What counts as a "qualified" lead | The required-fields list the qualification step checks |
| Tone and domain knowledge | The system prompts in each node |
| Where activity gets logged | The CRM/activity tool (swap the in-memory log for your real CRM's API) |

Everything else — intent classification, the routing logic, objection
handling, handoff detection, and the one-conversation-per-customer state
model — is domain-agnostic as written.

## Project structure

| Module | Responsibility |
|---|---|
| `state.py` | The shared conversation state model (stage, lead profile, messages, etc.) |
| `llm.py` | Single point of control for which model/provider backs the system |
| `identity.py` | Resolving a channel event to one customer/conversation |
| `tools/` | Lookup and booking tools — the domain-specific integrations |
| `nodes/` | Intent classification, qualification, Q&A, objection handling, scheduling, handoff, activity logging |
| `orchestrator.py` | The graph that wires all nodes together and decides what runs next |

## Known limitations (by design, for a prototype)

- **In-memory only.** Lookup data, calendar, and activity log reset every
  time the process restarts. Conversation state also resets on restart —
  swap in a persistent checkpointer (e.g. Postgres-backed) for durability
  across sessions.
- **No real Voice/SMS/Email channel integrations.** Wiring in real channel
  providers (telephony, SMS, email) doesn't change the orchestrator logic —
  only the adapter layer around it.
- **No human-in-the-loop UI.** Escalation is exposed as a state flag and a
  message, not a full pause-and-resume workflow for a live agent to pick up.
- **Single customer per conversation thread.** This prototype doesn't
  include a full multi-lead identity-resolution table — each `thread_id` is
  treated as one customer.

## Troubleshooting

- **Authentication errors** — check that your API key is set and valid for
  the provider/model you selected in `llm.py`.
- **Unexpected tool-call errors** — usually a malformed argument from the
  model; check the tool's expected input against what was passed.
- **Import errors** — make sure all dependencies listed above are installed
  in the same environment you're running the code from.

---

