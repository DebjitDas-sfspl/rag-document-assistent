from typing import TypedDict


class ConversationState(TypedDict, total=False):
    question: str
    answer: str
    messages: list[dict[str, str]]
    sources: list[dict]