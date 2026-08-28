from typing import Annotated, Literal, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field
import datetime as dt

Channel = Literal["voice", "sms", "email"]
FunnelStage = Literal[
    "new", "engaged", "qualifying", "qualified",
    "appointment_offered", "appointment_booked",
    "confirmed", "showed", "lost", "needs_human"
]

class ChannelEvent(BaseModel):
    """One inbound/outbound event, tagged with its channel, for audit
    and for channel-aware formatting — but NOT the unit of memory."""
    channel: Channel
    direction: Literal["in", "out"]
    text: str
    timestamp: dt.datetime = Field(default_factory=dt.datetime.utcnow)

class LeadProfile(BaseModel):
    customer_id: str
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    vehicle_of_interest: Optional[str] = None
    trade_in: Optional[str] = None
    budget_monthly: Optional[float] = None
    timeframe: Optional[str] = None          # "this week", "just browsing", etc.
    financing_needed: Optional[bool] = None

class AppointmentSlot(BaseModel):
    date: str
    time: str
    salesperson: Optional[str] = None
    status: Literal["proposed", "confirmed", "cancelled"] = "proposed"

class ConversationState(TypedDict):
    # LangChain message list — model-facing conversational memory
    messages: Annotated[list, add_messages]

    # Cross-channel bookkeeping
    customer_id: str
    active_channel: Channel
    channel_log: list[ChannelEvent]

    # Business state — this is what actually drives routing decisions,
    # NOT the raw message list. Never route on prose; route on this.
    lead: LeadProfile
    funnel_stage: FunnelStage
    last_intent: Optional[str]
    buying_signal_score: int
    objections_raised: list[str]
    appointment: Optional[AppointmentSlot]
    handoff_reason: Optional[str]
    unanswered_turns: int    