from app.application.use_cases.ask_question import (
    AskQuestionUseCase
)

from app.application.ports.speech_to_text import (
    SpeechToText
)

from app.application.ports.text_to_speech import (
    TextToSpeech
)


class AskVoiceQuestionUseCase:

    def __init__(
        self,
        speech_to_text: SpeechToText,
        ask_question: AskQuestionUseCase,
        text_to_speech: TextToSpeech
    ):
        self.speech_to_text = speech_to_text
        self.ask_question = ask_question
        self.text_to_speech = text_to_speech

    def execute(
        self,
        audio: bytes,
        filename: str,
        language_code: str = "en-IN"
    ) -> dict:

        transcript = self.speech_to_text.transcribe(
            audio=audio,
            filename=filename
        )

        answer_response = self.ask_question.execute(
            question=transcript
        )

        audio_response = self.text_to_speech.synthesize(
            text=answer_response.answer,
            language_code=language_code
        )

        return {
            "transcript": transcript,
            "answer": answer_response.answer,
            "audio": audio_response,
            "sources": answer_response.sources
        }