from abc import ABC, abstractmethod
from state import Channel

class ChannelAdapter(ABC):
    channel: Channel

    @abstractmethod
    def receive(self, raw_event: dict) -> tuple[str, str]:
        """Return (customer_identifier, message_text) from a raw inbound webhook payload."""

    @abstractmethod
    def send(self, customer_identifier: str, text: str) -> None:
        """Deliver a reply back through this channel."""

    @abstractmethod
    def format_for_channel(self, text: str) -> str:
        """Apply channel-specific formatting/length rules to raw AI output."""
