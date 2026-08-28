from dataclasses import dataclass
from typing import Optional
import re

def normalize_phone(raw: str) -> str:
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 10:
        digits = "1" + digits
    return f"+{digits}"

def normalize_email(raw: str) -> str:
    return raw.strip().lower()


@dataclass
class IdentityStore:
    """In-memory stand-in for the CRM's customer/lead table.
    Swap this for real CRM lookups in production (Ch. 11)."""
    phone_to_customer: dict
    email_to_customer: dict

    @classmethod
    def demo(cls) -> "IdentityStore":
        return cls(phone_to_customer={}, email_to_customer={})

    def resolve(self, phone: Optional[str] = None, email: Optional[str] = None) -> str:
        phone_key = normalize_phone(phone) if phone else None
        email_key = normalize_email(email) if email else None

        existing = None
        if phone_key and phone_key in self.phone_to_customer:
            existing = self.phone_to_customer[phone_key]
        elif email_key and email_key in self.email_to_customer:
            existing = self.email_to_customer[email_key]

        customer_id = existing or f"cust_{abs(hash((phone_key, email_key))) % 10**8}"

        if phone_key:
            self.phone_to_customer[phone_key] = customer_id
        if email_key:
            self.email_to_customer[email_key] = customer_id
        return customer_id