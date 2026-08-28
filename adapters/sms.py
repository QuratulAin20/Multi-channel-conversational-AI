from adapters.base import ChannelAdapter

class SMSAdapter(ChannelAdapter):
    channel = "sms"

    def __init__(self, twilio_client=None):
        self.twilio_client = twilio_client  # None => mock/print mode for local dev

    def receive(self, raw_event: dict) -> tuple[str, str]:
        return raw_event["From"], raw_event["Body"]

    def format_for_channel(self, text: str) -> str:
        # SMS: keep it short, strip markdown, no more than ~2 segments (320 chars)
        cleaned = text.replace("**", "").replace("*", "")
        return cleaned if len(cleaned) <= 320 else cleaned[:317] + "..."

    def send(self, customer_identifier: str, text: str) -> None:
        body = self.format_for_channel(text)
        if self.twilio_client is None:
            print(f"[SMS -> {customer_identifier}] {body}")
        else:
            self.twilio_client.messages.create(to=customer_identifier, body=body, from_="+1DEALERSHIP")
