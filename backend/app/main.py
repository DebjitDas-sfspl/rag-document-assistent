
from contextlib import asynccontextmanager
from app.api.routes.voice_stream import router as voice_stream_router
from fastapi import FastAPI

from app.infrastructure.database_initializer import create_tables
from app.api.routes.questions import router as questions_router
from app.api.routes.documents import router as documents_router
from app.api.routes.voice import router as voice_router
from app.infrastructure.memory.conversation_checkpointer import (ConversationCheckpointer)

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()

    conversation_checkpointer = ConversationCheckpointer()

    app.state.conversation_checkpointer = (
        conversation_checkpointer.initialize()
    )
    yield

    conversation_checkpointer.close()


app = FastAPI(
    title="RAG Document Assistant",
    description="Ask questions about your uploaded documents.",
    version="1.0.0",
    lifespan=lifespan
)


app.include_router(questions_router)
app.include_router(documents_router)
app.include_router(voice_router)
app.include_router(voice_stream_router)