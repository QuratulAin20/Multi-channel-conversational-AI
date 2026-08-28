from adapters.base import ChannelAdapter

class VoiceAdapter(ChannelAdapter):
    channel = "voice"

    def __init__(self, stt_client=None, tts_client=None):
        self.stt_client = stt_client
        self.tts_client = tts_client

    def receive(self, raw_event: dict) -> tuple[str, str]:
        # raw_event carries the caller's phone number and an already-transcribed
        # utterance from the STT provider (Twilio <Gather>/Media Streams, Deepgram, etc.)
        return raw_event["caller_number"], raw_event["transcript"]

    def format_for_channel(self, text: str) -> str:
        # Voice: strip anything unspeakable -- markdown, URLs, long digit strings
        import re
        cleaned = re.sub(r"http\S+", "", text)
        cleaned = cleaned.replace("**", "").replace("#", "")
        # Keep sentences short; a TTS engine reads run-on sentences badly
        return cleaned

    def send(self, customer_identifier: str, text: str) -> None:
        speech_text = self.format_for_channel(text)
        if self.tts_client is None:
            print(f"[VOICE -> {customer_identifier}] (spoken) {speech_text}")
        else:
            audio = self.tts_client.synthesize(speech_text)
            self.tts_client.play(customer_identifier, audio)
