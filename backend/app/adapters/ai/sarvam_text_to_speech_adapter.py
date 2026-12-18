import base64

from sarvamai import SarvamAI

from app.application.ports.text_to_speech import TextToSpeech


class SarvamTextToSpeechAdapter(TextToSpeech):

    MODEL_NAME = "bulbul:v4-flash"
    SPEAKER = "simran_en_customer"

    def __init__(self, client: SarvamAI):
        self.client = client

    def synthesize(
        self,
        text: str,
        language_code: str
    ) -> bytes:

        response = self.client.text_to_speech.convert(
            text=text,
            language_code=language_code,
            model=self.MODEL_NAME,
            speaker=self.SPEAKER
        )

        return base64.b64decode(response.audios[0])