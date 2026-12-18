
from google import genai
from google.genai import types

from app.application.dtos.retrieved_chunk import RetrievedChunk
from app.application.ports.answer_generator import AnswerGenerator


class GeminiAnswerGenerator(AnswerGenerator):

    MODEL_NAME = "gemini-3.5-flash-lite"

    def __init__(self, client: genai.Client):
        self.client = client

    def generate(
        self,
        question: str,
        context: list[RetrievedChunk],
        conversation_history: str=""
    ) -> str:

        context_text = "\n\n".join(
            [
                (
                    f"Source: {chunk.filename}, "
                    f"Page: {chunk.page_number}\n"
                    f"Content: {chunk.content}"
                )
                for chunk in context
            ]
        )

        prompt = f"""
You are a helpful document question-answering assistant.

Answer the user's question using only the information
provided in the document context below.

Rules:
1. Do not invent facts or information.
2. If the context does not contain the answer, clearly say so.
3. Give a clear and concise answer.
4. Do not use outside knowledge.
5. Use previous conversation only to understand follow-up questions.
6. All factual answers must still be supported by the document context.
7. If the user asks about a previous question or answer,
   use the Previous Conversation section to answer.
8. You may recall previous answers directly from conversation
   history without requiring the information to appear again
   in the document context.

Previous Conversation:
{conversation_history}

Document Context:
{context_text}

User Question:
{question}

Answer:
"""

        response = self.client.models.generate_content(
            model=self.MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2
            )
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty answer")

        return response.text.strip()
