from io import BytesIO

from sarvamai import SarvamAI

from app.application.ports.speech_to_text import SpeechToText


class SarvamSpeechToTextAdapter(SpeechToText):

    MODEL_NAME = "saaras:v4"

    def __init__(self, client: SarvamAI):
        self.client = client

    def transcribe(
        self,
        audio: bytes,
        filename: str
    ) -> str:

        audio_file = BytesIO(audio)
        audio_file.name = filename

        response = self.client.speech_to_text.transcribe(
            file=audio_file,
            model=self.MODEL_NAME,
            mode="transcribe"
        )

        return response.transcript