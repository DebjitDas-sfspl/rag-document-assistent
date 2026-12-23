from google import genai
from google.genai import types


class GeminiVoiceResponseGenerator:

    MODEL_NAME = "gemini-3.5-flash-lite"

    def __init__(self, client: genai.Client):
        self.client = client

    def generate(
        self,
        user_question: str,
        rag_answer: str,
        conversation_history: str = ""
    ) -> str:

        prompt = f"""
You are the response-generation component of a telephone voice agent.

Your task is to make the provided answer sound natural when spoken
over a telephone.

Rules:
1. Preserve the factual meaning of the original answer.
2. Never introduce facts that are not present in the original answer.
3. Never change numbers, dates, limits, conditions, or policy details.
4. Do not contradict or weaken any important condition.
5. Use conversation history only to understand the user's context.
6. Do not use general knowledge to expand the answer.
7. Use simple, conversational language.
8. Avoid Markdown, headings, bullet points, and unnecessary formatting.
9. Keep the response concise but do not omit important information.
10. If the original answer says information was not found,
    communicate that clearly without guessing.

Conversation History:
{conversation_history}

User's Question:
{user_question}

Original RAG Answer:
{rag_answer}

Generate the natural spoken response:
"""

        response = self.client.models.generate_content(
            model=self.MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2
            )
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty voice response"
            )

        return response.text.strip()
