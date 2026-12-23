from google import genai
from google.genai import types


class GeminiIntentClassifier:

    MODEL_NAME = "gemini-3.5-flash-lite"

    def __init__(self, client: genai.Client):
        self.client = client

    def classify(
        self,
        question: str,
        conversation_history: str = ""
    ) -> str:

        prompt = f"""
You are the intent classification component of a telephone voice agent.

Classify the user's latest question into exactly one category:

1. KNOWLEDGE_BASE
   Use this when answering requires information from the
   organization's uploaded documents, policies, guidelines,
   FAQs, or other internal knowledge.

2. GENERAL
   Use this for general knowledge, casual conversation,
   greetings, and questions that do not require the
   organization's uploaded documents.

Important rules:
- Consider conversation history when interpreting follow-up questions.
- If the user refers to a previous answer about company policies
  or uploaded documents, classify it as KNOWLEDGE_BASE.
- Do not classify every question as KNOWLEDGE_BASE.
- Return only one category.
- Do not provide an explanation.

Conversation History:
{conversation_history}

Latest User Question:
{question}

Category:
"""

        response = self.client.models.generate_content(
            model=self.MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0
            )
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty intent classification"
            )

        intent = response.text.strip().upper()

        if intent not in {"KNOWLEDGE_BASE", "GENERAL"}:
            raise ValueError(
                f"Unexpected intent returned by Gemini: {intent}"
            )

        return intent