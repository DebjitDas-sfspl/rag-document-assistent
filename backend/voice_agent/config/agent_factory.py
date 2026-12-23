from pathlib import Path

import yaml
from livekit.plugins import sarvam

from app.api.dependencies.question import get_ask_question_use_case
from app.infrastructure.ai.gemini_client import create_gemini_client
from app.infrastructure.settings import settings

from voice_agent.agent import VoiceAgent
from voice_agent.application.conversation_manager import ConversationManager

from voice_agent.adapters.ai.gemini_intent_classifier import (
    GeminiIntentClassifier
)
from voice_agent.adapters.ai.gemini_voice_response_generator import (
    GeminiVoiceResponseGenerator
)
from voice_agent.adapters.ai.gemini_general_response_generator import (
    GeminiGeneralResponseGenerator
)
from voice_agent.adapters.retrieval.rag_adapter import (
    RagKnowledgeBaseAdapter
)


AGENT_CONFIG_PATH = Path(__file__).with_name("agent.yaml")


def _load_agent_config() -> dict:
    with AGENT_CONFIG_PATH.open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file) or {}
    return config.get("agent", {})


def create_voice_agent() -> VoiceAgent:
    agent_config = _load_agent_config()

    # 1. Create Gemini client
    gemini_client = create_gemini_client()

    # 2. Initialize the existing RAG application
    rag_use_case = get_ask_question_use_case()

    # 3. Create RAG adapter
    rag_adapter = RagKnowledgeBaseAdapter(
        ask_question_use_case=rag_use_case
    )

    # 4. Create AI components
    intent_classifier = GeminiIntentClassifier(gemini_client)

    voice_response_generator = GeminiVoiceResponseGenerator(
        gemini_client
    )

    general_response_generator = GeminiGeneralResponseGenerator(
        gemini_client
    )

    # 5. Create a fresh conversation manager for this call
    conversation_manager = ConversationManager(
        intent_classifier=intent_classifier,
        rag_adapter=rag_adapter,
        voice_response_generator=voice_response_generator,
        general_response_generator=general_response_generator
    )

    # 6. Configure Sarvam realtime STT
    stt = sarvam.STTRealtime(
        language="en-IN",
        model="saaras:v3-realtime",
        mode="transcribe",
        api_key=settings.SARVAM_API_KEY
    )

    # 7. Configure Sarvam TTS
    tts = sarvam.TTS(
        target_language_code="en-IN",
        model="bulbul:v3",
        api_key=settings.SARVAM_API_KEY
    )

    # 8. Return the configured LiveKit agent
    return VoiceAgent(
        conversation_manager=conversation_manager,
        stt=stt,
        tts=tts,
        greeting=agent_config.get("greeting", "Hello! How can I help you today?")
    )
