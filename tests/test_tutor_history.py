from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from booklab.tutor import history

CALL = {"name": "search_book", "args": {"queries": ["x"]}, "id": "t1"}
SPENT = {"input": 100, "cached": 0, "output": 20, "usd": 0.01}


def chat():
    return [
        HumanMessage("¿Qué es un puntero?", id="q1"),
        AIMessage("", tool_calls=[CALL], response_metadata={"spent": SPENT}),
        ToolMessage("[1] ...", tool_call_id="t1", artifact=[{"label": "Cap. 5", "anchor": None}]),
        AIMessage("Una dirección.", id="a1", response_metadata={"spent": SPENT}),
        HumanMessage("¿Y un arreglo?", id="q2"),
        AIMessage("", tool_calls=[{**CALL, "id": "t2"}]),
    ]


def test_the_model_rereads_past_answers_as_plain_text_and_the_current_turn_in_full():
    messages = history.for_model(chat())
    assert [type(m).__name__ for m in messages] == [
        "HumanMessage",
        "AIMessage",
        "HumanMessage",
        "AIMessage",
    ]
    assert messages[1].text == "Una dirección."
    assert messages[-1].tool_calls


def test_the_reader_sees_questions_and_answers_with_their_sources_and_cost():
    shown = history.for_reader(chat())
    assert [m["role"] for m in shown] == ["user", "tutor", "user"]
    assert shown[1]["sources"] == [{"label": "Cap. 5", "anchor": None}]
    assert shown[1]["spent"]["input"] == 200


def test_the_current_turn_starts_at_the_last_question():
    assert history.current_turn(chat())[0].text == "¿Y un arreglo?"
    assert history.current_turn([]) == []
