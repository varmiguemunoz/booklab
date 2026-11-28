import pytest
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import InMemorySaver

from booklab.tutor import chats, graph, search

PASSAGE = {"kind": "study", "chapter_title": "Cap. 5", "title": "Punteros", "pages": [1, 2]}
RUN = {"configurable": {"thread_id": "chat", "book_id": "b", "book_title": "C"}}


class ScriptedModel(BaseChatModel):
    replies: list
    seen: list = []

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.seen.append(messages)
        return ChatResult(generations=[ChatGeneration(message=self.replies.pop(0))])

    def bind_tools(self, tools, **kwargs):
        return self


def searching(n: int) -> AIMessage:
    call = {"name": "search_book", "args": {"queries": ["puntero", "pointer"]}, "id": f"t{n}"}
    return AIMessage("", tool_calls=[call])


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    monkeypatch.setattr(search, "find", lambda book_id, queries: [{**PASSAGE, "text": "x"}])
    monkeypatch.setattr(chats, "spend", lambda *args: {"input": 1, "output": 1, "usd": 0})


def test_the_tutor_searches_the_book_then_answers_from_what_it_found():
    model = ScriptedModel(replies=[searching(1), AIMessage("Es una dirección [1].")])
    result = graph.build(model, InMemorySaver()).invoke({"messages": [HumanMessage("?")]}, RUN)
    tool_result = next(m for m in result["messages"] if isinstance(m, ToolMessage))
    assert tool_result.artifact[0]["label"].startswith("Cap. 5 · Punteros")
    assert result["messages"][-1].text == "Es una dirección [1]."
    assert "The reader is now reading: el inicio del libro" in model.seen[0][0].text


def test_after_three_searches_the_tutor_has_to_answer():
    replies = [searching(1), searching(2), searching(3), AIMessage("Listo.")]
    agent = graph.build(ScriptedModel(replies=replies), InMemorySaver())
    result = agent.invoke({"messages": [HumanMessage("?")]}, RUN)
    assert sum(isinstance(m, ToolMessage) for m in result["messages"]) == 3
    assert result["messages"][-1].text == "Listo."


def test_small_talk_needs_no_search():
    agent = graph.build(ScriptedModel(replies=[AIMessage("¡De nada!")]), InMemorySaver())
    result = agent.invoke({"messages": [HumanMessage("gracias")]}, RUN)
    assert not any(isinstance(m, ToolMessage) for m in result["messages"])
