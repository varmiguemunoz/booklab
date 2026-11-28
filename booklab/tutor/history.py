"""What the tutor model reads from a chat, and what the reader sees of it."""

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage, trim_messages

HISTORY_TOKENS = 6000


def current_turn(messages: list[BaseMessage]) -> list[BaseMessage]:
    """The last question and everything that followed it."""
    return messages[_last_question(messages) :]


def for_model(messages: list[BaseMessage]) -> list[BaseMessage]:
    """Recent past questions and answers as plain text, then the current turn in full."""
    start = _last_question(messages)
    past = [_plain(m) for m in messages[:start] if isinstance(m, HumanMessage) or _is_answer(m)]
    recent = trim_messages(
        past,
        max_tokens=HISTORY_TOKENS,
        token_counter="approximate",
        strategy="last",
        start_on="human",
    )
    return [*recent, *messages[start:]]


def for_reader(messages: list[BaseMessage]) -> list[dict]:
    """Questions and answers with the sources and the cost of each answer."""
    shown: list[dict] = []
    sources: list[dict] = []
    spent = _nothing()
    for message in messages:
        if isinstance(message, HumanMessage):
            shown.append({"id": message.id, "role": "user", "text": message.text})
            sources, spent = [], _nothing()
        elif isinstance(message, ToolMessage):
            sources += message.artifact or []
        elif isinstance(message, AIMessage):
            for key, value in message.response_metadata.get("spent", {}).items():
                spent[key] += value
            if not message.tool_calls:
                answer = {"id": message.id, "role": "tutor", "text": message.text}
                shown.append({**answer, "sources": sources, "spent": spent})
    return shown


def _last_question(messages: list[BaseMessage]) -> int:
    questions = [n for n, m in enumerate(messages) if isinstance(m, HumanMessage)]
    return questions[-1] if questions else 0


def _is_answer(message: BaseMessage) -> bool:
    return isinstance(message, AIMessage) and not message.tool_calls


def _plain(message: BaseMessage) -> BaseMessage:
    return type(message)(content=message.text, id=message.id)


def _nothing() -> dict:
    return {"input": 0, "cached": 0, "output": 0, "usd": 0.0}
