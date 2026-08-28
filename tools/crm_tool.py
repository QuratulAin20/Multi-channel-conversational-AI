from dataclasses import dataclass, field
from typing import Protocol
import datetime as dt

class CRMClient(Protocol):
    def log_message(self, customer_id: str, channel: str, direction: str, text: str) -> None: ...
    def log_activity(self, customer_id: str, summary: str, activity_type: str) -> None: ...
    def upsert_appointment(self, customer_id: str, date: str, time: str, status: str) -> None: ...
    def update_lead_fields(self, customer_id: str, fields: dict) -> None: ...


@dataclass
class InMemoryCRM:
    """Stand-in for a real CRM (VinSolutions, DealerSocket, Salesforce Automotive
    Cloud, etc.). Same interface -- production version makes real API calls."""
    messages: list = field(default_factory=list)
    activities: list = field(default_factory=list)
    appointments: dict = field(default_factory=dict)
    lead_fields: dict = field(default_factory=dict)

    def log_message(self, customer_id, channel, direction, text):
        self.messages.append({"customer_id": customer_id, "channel": channel,
                               "direction": direction, "text": text,
                               "ts": dt.datetime.utcnow().isoformat()})

    def log_activity(self, customer_id, summary, activity_type):
        self.activities.append({"customer_id": customer_id, "summary": summary,
                                 "type": activity_type, "ts": dt.datetime.utcnow().isoformat()})

    def upsert_appointment(self, customer_id, date, time, status):
        self.appointments[customer_id] = {"date": date, "time": time, "status": status}

    def update_lead_fields(self, customer_id, fields):
        self.lead_fields.setdefault(customer_id, {}).update(fields)
