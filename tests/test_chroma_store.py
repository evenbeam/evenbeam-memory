"""Facts of one owner only, and no fact in the log."""

import logging
from unittest.mock import patch

from memory_lab.memory.chroma_store import LongTermMemory


class FakeCollection:
    """Keeps facts as Chroma does: one for each id, read with a filter."""

    def __init__(self) -> None:
        self.rows: dict[str, tuple[str, str]] = {}

    def upsert(self, documents, metadatas, ids) -> None:
        self.rows[ids[0]] = (metadatas[0]["user_id"], documents[0])

    def query(self, query_texts, n_results, where):
        found = [
            fact for owner, fact in self.rows.values() if owner == where["user_id"]
        ]
        return {"documents": [found[:n_results]]}


class TestLongTermMemory:
    FACT = "My name is Elif."

    @staticmethod
    def memory() -> LongTermMemory:
        with patch("memory_lab.memory.chroma_store.chromadb.HttpClient"):
            memory = LongTermMemory()
        memory.collection = FakeCollection()
        return memory

    def test_one_owner_does_not_read_the_facts_of_another(self):
        memory = self.memory()
        memory.save_fact("7/user-1", self.FACT)
        assert memory.retrieve_relevant_facts("7/user-1", "name?") == [self.FACT]
        for other in ("7/user-2", "8/user-1"):
            assert memory.retrieve_relevant_facts(other, "name?") == []

    def test_the_same_fact_is_kept_once(self):
        memory = self.memory()
        memory.save_fact("7/user-1", self.FACT)
        memory.save_fact("7/user-1", self.FACT)
        assert len(memory.collection.rows) == 1

    def test_the_fact_is_not_in_the_log(self, caplog, capsys):
        with caplog.at_level(logging.DEBUG):
            self.memory().save_fact("7/user-1", self.FACT)
        assert "Elif" not in caplog.text + capsys.readouterr().out
