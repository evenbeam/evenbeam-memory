import hashlib
import logging
import os

import chromadb

from memory_lab.memory.fact_age import FactAge

logger = logging.getLogger(__name__)


class LongTermMemory:
    """
    Manages long-term user facts using ChromaDB vector store.
    Stores user preferences and recalls them based on semantic similarity.
    """

    def __init__(self):
        host = os.getenv("CHROMA_HOST", "localhost")
        port = int(os.getenv("CHROMA_PORT", "8000"))

        self.client = chromadb.HttpClient(host=host, port=port)
        # Create a specific collection for user profiles/facts
        self.collection = self.client.get_or_create_collection(name="user_facts")

    def save_fact(self, user_id: str, fact: str):
        """Saves a new fact about the user to the vector database."""
        # Create a unique ID for the fact to avoid exact duplicates
        fact_id = hashlib.sha256(f"{user_id}\n{fact}".encode()).hexdigest()

        self.collection.upsert(
            documents=[fact],
            metadatas=[{"user_id": user_id, FactAge.AT: FactAge.now()}],
            ids=[fact_id],
        )
        # The fact can be personal data: it does not go to the log.
        logger.info("saved a fact of %d characters", len(fact))

    def forget(self, owners: list[str], older_than_days: int | None) -> None:
        """Delete the facts of ``owners``, and the old facts of everybody."""
        age = FactAge(self.collection)
        for owner in owners:
            age.forget_owner(owner)
        if older_than_days is not None:
            age.forget_old(older_than_days)

    def retrieve_relevant_facts(
        self, user_id: str, query: str, n_results: int = 3
    ) -> list[str]:
        """Retrieves facts relevant to the current conversation from the DB."""
        try:
            results = self.collection.query(
                query_texts=[query], n_results=n_results, where={"user_id": user_id}
            )

            if results["documents"] and len(results["documents"]) > 0:
                return results["documents"][0]
            return []
        # A ChromaDB outage shouldn't crash the chat request -- degrade to
        # no recalled facts instead.
        except Exception as e:  # noqa: BLE001
            logger.warning("could not read the facts: %s", type(e).__name__)
            return []
