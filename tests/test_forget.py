"""Old facts go, and all facts of one owner. With a real Chroma in memory."""

import sqlite3
from unittest.mock import patch

import chromadb
import pytest

from memory_lab.memory.chroma_store import LongTermMemory
from memory_lab.memory.fact_age import FactAge
from memory_lab.memory.feedback_db import FeedbackDB

DAY = 86_400


class TestForgetFacts:
    @pytest.fixture
    def memory(self):
        client = chromadb.EphemeralClient()
        for one in client.list_collections():
            client.delete_collection(name=one.name)
        with patch(
            "memory_lab.memory.chroma_store.chromadb.HttpClient", return_value=client
        ):
            return LongTermMemory()

    @staticmethod
    def add(memory, owner: str, days_ago: int | None) -> str:
        fact = f"{owner} {days_ago}"
        known = {"user_id": owner}
        if days_ago is not None:
            known["at"] = FactAge.now() - days_ago * DAY
        memory.collection.add(
            ids=[fact], documents=[fact], metadatas=[known], embeddings=[[0.1, 0.2]]
        )
        return fact

    @staticmethod
    def kept(memory) -> set[str]:
        return set(memory.collection.get()["ids"])

    def test_old_facts(self, memory):
        new, _ = self.add(memory, "7/user-1", 89), self.add(memory, "7/user-1", 91)
        undated = self.add(memory, "7/user-2", None)
        memory.forget([], 90)
        assert self.kept(memory) == {new, undated}
        [known] = memory.collection.get(ids=[undated])["metadatas"]
        assert known["at"] >= FactAge.now() - 60

    def test_one_owner(self, memory):
        self.add(memory, "7/user-1", 1)
        other = self.add(memory, "7/user-10", 1)
        memory.forget(["7/user-1"], None)
        assert self.kept(memory) == {other}


class TestForgetRatings:
    def test_owner_and_age(self, tmp_path):
        ratings = FeedbackDB(str(tmp_path / "ratings.db"))
        ratings.log_feedback("7/user-1:chat", "q", "a", 1)
        kept = ratings.log_feedback("7/user-10:chat", "q", "a", 1)
        old = ratings.log_feedback("7/user-2:chat", "q", "a", 1)
        with sqlite3.connect(ratings.db_path) as conn:
            conn.execute(
                "UPDATE memory_feedback SET timestamp = '2020-01-01' WHERE id = ?",
                (old,),
            )
        ratings.forget(["7/user-1"], 90)
        with sqlite3.connect(ratings.db_path) as conn:
            rows = conn.execute("SELECT id FROM memory_feedback").fetchall()
        assert rows == [(kept,)]
