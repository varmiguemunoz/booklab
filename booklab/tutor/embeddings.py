"""OpenAI embeddings for one book that write what they cost to the usage ledger."""

import openai
from langchain_core.embeddings import Embeddings

from booklab import ai, config, usage


class BookEmbeddings(Embeddings):
    def __init__(self, book_id: str):
        self.book_id = book_id

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embed(texts)

    def embed_query(self, text: str) -> list[float]:
        return self._embed([text])[0]

    def _embed(self, texts: list[str]) -> list[list[float]]:
        try:
            response = openai.OpenAI().embeddings.create(
                model=config.EMBEDDING_MODEL, input=texts, dimensions=config.EMBEDDING_DIMENSIONS
            )
        except openai.OpenAIError as error:
            raise ai.AIError(ai.explain(error)) from error
        tokens = response.usage.prompt_tokens
        usage.record_counts(self.book_id, "embed", config.EMBEDDING_MODEL, tokens)
        return [item.embedding for item in response.data]
