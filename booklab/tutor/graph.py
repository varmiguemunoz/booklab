"""The tutor as a LangGraph agent: it searches the book when it needs to, then explains."""

from functools import cache

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.mongodb import MongoDBSaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from booklab import config, store
from booklab.tutor import chats, history, search

PROMPT = config.ROOT / "prompts" / "tutor.md"
MAX_SEARCHES = 3


@tool(response_format="content_and_artifact")
def search_book(queries: list[str], config: RunnableConfig) -> tuple[str, list[dict]]:
    """Search this book. Give 2 or 3 short queries: at least one in Spanish and one in
    English, with the book's own technical terms."""
    found = search.find(config["configurable"]["book_id"], queries)
    return search.context(found), [search.citation(passage) for passage in found]


def build(model: BaseChatModel, checkpointer, model_name: str = ""):
    with_search = model.bind_tools([search_book])

    def tutor(state: MessagesState, config: RunnableConfig) -> dict:
        turn = history.current_turn(state["messages"])
        searches = sum(isinstance(message, ToolMessage) for message in turn)
        chosen = with_search if searches < MAX_SEARCHES else model
        messages = [SystemMessage(instructions(config)), *history.for_model(state["messages"])]
        reply = chosen.invoke(messages, config)
        settings = config["configurable"]
        spent = chats.spend(
            settings["book_id"], settings["thread_id"], model_name, reply.usage_metadata
        )
        reply.response_metadata["spent"] = spent
        return {"messages": [reply]}

    graph = StateGraph(MessagesState)
    graph.add_node("tutor", tutor)
    graph.add_node("search", ToolNode([search_book]))
    graph.add_edge(START, "tutor")
    graph.add_conditional_edges("tutor", tools_condition, {"tools": "search", END: END})
    graph.add_edge("search", "tutor")
    return graph.compile(checkpointer=checkpointer)


def instructions(run: RunnableConfig) -> str:
    """The tutor prompt plus the book and the place the reader is reading right now."""
    settings = run["configurable"]
    where = settings.get("position") or "el inicio del libro"
    return (
        f"{PROMPT.read_text()}\n\nBook: {settings['book_title']}\n"
        f"Reader's goal: {settings.get('goal') or '(not given)'}\n"
        f"The reader is now reading: {where}. Prefer passages from there when they fit."
    )


@cache
def saver() -> MongoDBSaver:
    store.ready()
    return MongoDBSaver(store.client(), db_name=config.MONGODB_DB)


def messages(chat_id: str) -> list:
    saved = saver().get_tuple({"configurable": {"thread_id": chat_id}})
    return saved.checkpoint["channel_values"].get("messages", []) if saved else []


@cache
def agent():
    reasoning = {"effort": config.REASONING_EFFORT} if config.REASONING_EFFORT else None
    model = ChatOpenAI(model=config.TUTOR_MODEL, use_responses_api=True, reasoning=reasoning)
    return build(model, saver(), config.TUTOR_MODEL)
