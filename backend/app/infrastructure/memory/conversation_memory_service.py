from typing import Any

from langgraph.graph import StateGraph, START, END

from app.infrastructure.memory.conversation_state import (
    ConversationState
)

from app.application.use_cases.ask_question import (
    AskQuestionUseCase
)

from app.application.dtos.answer_response import (
    AnswerResponse
)

from app.application.dtos.retrieved_chunk import (
    RetrievedChunk
)

from uuid import UUID


class ConversationMemoryService:

    def __init__(
        self,
        checkpointer: Any,
        ask_question_use_case: AskQuestionUseCase
    ):

        self.ask_question_use_case = ask_question_use_case

        builder = StateGraph(ConversationState)

        builder.add_node("answer_question", self.answer_question)

        builder.add_edge(START, "answer_question")
        builder.add_edge("answer_question", END)

        self.graph = builder.compile(
            checkpointer=checkpointer
        )

    def answer_question(
        self,
        state: ConversationState
    ) -> dict:

        messages = state.get("messages", [])

        conversation_history = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in messages[-10:]
        )

        result = self.ask_question_use_case.execute(
            question=state["question"],
            conversation_history=conversation_history
        )

        updated_messages = messages + [
            {
                "role": "user",
                "content": state["question"]
            },
            {
                "role": "assistant",
                "content": result.answer
            }
        ]

        sources = [
            {
                "content": source.content,
                "document_id": str(source.document_id),
                "filename": source.filename,
                "page_number": source.page_number,
                "relevance_score": source.relevance_score
            }
            for source in result.sources
        ]

        return {
            "answer": result.answer,
            "messages": updated_messages[-10:],
            "sources": sources
        }

    def ask(
        self,
        question: str,
        conversation_id: str
    ) -> AnswerResponse:

        config = {
            "configurable": {
                "thread_id": conversation_id
            }
        }

        result = self.graph.invoke(
            {"question": question},
            config=config
        )

        sources = [
            RetrievedChunk(
                content=source["content"],
                document_id=UUID(source["document_id"]),
                filename=source["filename"],
                page_number=source["page_number"],
                relevance_score=source["relevance_score"]
            )
            for source in result.get("sources", [])
        ]

        return AnswerResponse(
            answer=result["answer"],
            sources=sources
        )