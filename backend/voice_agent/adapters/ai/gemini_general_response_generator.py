from google import genai
from google.genai import types


class GeminiGeneralResponseGenerator:

    MODEL_NAME = "gemini-3.5-flash-lite"

    def __init__(self, client: genai.Client):
        self.client = client

    def generate(
        self,
        question: str,
        conversation_history: str = ""
    ) -> str:

        prompt = f"""
You are a helpful and natural telephone voice assistant.

Answer the user's general questions conversationally.

Rules:
1. Give accurate and relevant answers.
2. Use simple language suitable for spoken conversation.
3. Keep answers concise but useful.
4. Avoid Markdown, headings, bullet points, and special formatting.
5. Maintain context from the previous conversation.
6. If you do not know something, say so honestly.
7. Do not pretend to have information about the organization's
   internal policies or documents.

Conversation History:
{conversation_history}

User's Question:
{question}

Your spoken response:
"""

        response = self.client.models.generate_content(
            model=self.MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.4
            )
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty general response"
            )

        return response.text.strip()