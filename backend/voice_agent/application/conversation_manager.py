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


class ConversationManager:

    MAX_HISTORY_TURNS = 5

    def __init__(
        self,
        intent_classifier: GeminiIntentClassifier,
        rag_adapter: RagKnowledgeBaseAdapter,
        voice_response_generator: GeminiVoiceResponseGenerator,
        general_response_generator: GeminiGeneralResponseGenerator
    ):
        self.intent_classifier = intent_classifier
        self.rag_adapter = rag_adapter
        self.voice_response_generator = voice_response_generator
        self.general_response_generator = general_response_generator

        self.conversation_history = []

    def _get_history_text(self) -> str:
        recent_turns = self.conversation_history[-self.MAX_HISTORY_TURNS:]

        return "\n".join(
            f"User: {turn['question']}\nAssistant: {turn['answer']}"
            for turn in recent_turns
        )

    def handle_question(self, question: str) -> dict:

        if not question or not question.strip():
            raise ValueError("Question cannot be empty")

        history = self._get_history_text()

        intent = self.intent_classifier.classify(
            question=question,
            conversation_history=history
        )

        sources = []

        if intent == "KNOWLEDGE_BASE":

            rag_result = self.rag_adapter.answer(
                question=question,
                conversation_history=history
            )

            spoken_answer = self.voice_response_generator.generate(
                user_question=question,
                rag_answer=rag_result.answer,
                conversation_history=history
            )

            sources = rag_result.sources

        else:

            spoken_answer = self.general_response_generator.generate(
                question=question,
                conversation_history=history
            )

        self.conversation_history.append({
            "question": question,
            "answer": spoken_answer
        })

        return {
            "intent": intent,
            "answer": spoken_answer,
            "sources": sources
        }