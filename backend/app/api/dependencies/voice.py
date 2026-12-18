from app.adapters.ai.sarvam_speech_to_text_adapter import (
    SarvamSpeechToTextAdapter
)
from app.adapters.ai.sarvam_text_to_speech_adapter import (
    SarvamTextToSpeechAdapter
)

from app.infrastructure.ai.sarvam_client import (
    get_sarvam_client
)
from app.application.use_cases.ask_voice_question import (
    AskVoiceQuestionUseCase
)

from app.api.dependencies.question import (
    get_ask_question_use_case
)



def get_speech_to_text() -> SarvamSpeechToTextAdapter:

    client = get_sarvam_client()

    return SarvamSpeechToTextAdapter(client)


def get_text_to_speech() -> SarvamTextToSpeechAdapter:

    client = get_sarvam_client()

    return SarvamTextToSpeechAdapter(client)

def get_ask_voice_question_use_case() -> AskVoiceQuestionUseCase:

    return AskVoiceQuestionUseCase(
        speech_to_text=get_speech_to_text(),
        ask_question=get_ask_question_use_case(),
        text_to_speech=get_text_to_speech()
    )