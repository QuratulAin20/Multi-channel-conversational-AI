from langchain_core.tools import tool
from dataclasses import dataclass
import datetime as dt

@dataclass
class CalendarStore:
    """Swap for a real dealership scheduling system (DealerSocket, VinSolutions, etc.)."""
    booked: dict  # (date, time) -> customer_id

    def available_slots(self, date: str) -> list[str]:
        all_slots = ["09:00", "10:00", "11:00", "13:00", "14:00", "15:00", "16:00"]
        return [t for t in all_slots if (date, t) not in self.booked]

    def book(self, date: str, time: str, customer_id: str) -> bool:
        key = (date, time)
        if key in self.booked:
            return False
        self.booked[key] = customer_id
        return True

_calendar = CalendarStore(booked={})

@tool
def check_availability(date: str) -> str:
    """Check available appointment slots for a given date (YYYY-MM-DD)."""
    slots = _calendar.available_slots(date)
    return f"Available on {date}: {', '.join(slots)}" if slots else f"No slots available on {date}."

@tool
def book_appointment(date: str, time: str, customer_id: str) -> str:
    """Book a confirmed appointment slot. Only call this after the customer has
    explicitly agreed to a specific date and time."""
    success = _calendar.book(date, time, customer_id)
    return "CONFIRMED" if success else "SLOT_TAKEN"
