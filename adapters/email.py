from adapters.base import ChannelAdapter

class EmailAdapter(ChannelAdapter):
    channel = "email"

    def __init__(self, mailer=None, dealership_name="Example Motors"):
        self.mailer = mailer
        self.dealership_name = dealership_name

    def receive(self, raw_event: dict) -> tuple[str, str]:
        return raw_event["from_address"], raw_event["body_text"]

    def format_for_channel(self, text: str) -> str:
        return (f"{text}\n\n--\n{self.dealership_name} Sales Team\n"
                f"This message was sent by our AI assistant. Reply anytime.")

    def send(self, customer_identifier: str, text: str) -> None:
        body = self.format_for_channel(text)
        if self.mailer is None:
            print(f"[EMAIL -> {customer_identifier}]\n{body}")
        else:
            self.mailer.send(to=customer_identifier, subject="Re: Your inquiry", body=body)
