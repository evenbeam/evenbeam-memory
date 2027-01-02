"""Deletes remembered facts: the old ones, and those of one owner."""

from datetime import UTC, datetime, timedelta
from typing import Any, ClassVar


class FactAge:
    """Each fact has the time when it was saved (``at``, in seconds)."""

    AT: ClassVar[str] = "at"
    PAGE: ClassVar[int] = 500

    def __init__(self, collection: Any) -> None:
        self._collection = collection

    @staticmethod
    def now() -> int:
        return int(datetime.now(UTC).timestamp())

    def forget_old(self, days: int) -> None:
        self._date_old_facts()
        before = self.now() - int(timedelta(days=days).total_seconds())
        self._collection.delete(where={self.AT: {"$lt": before}})

    def forget_owner(self, owner: str) -> None:
        self._collection.delete(where={"user_id": owner})

    def _date_old_facts(self) -> None:
        """A fact of an older release has no time: its time starts now."""
        offset = 0
        while True:
            page = self._collection.get(
                limit=self.PAGE, offset=offset, include=["metadatas"]
            )
            if not page["ids"]:
                return
            offset += len(page["ids"])
            undated = [
                (fact, {**known, self.AT: self.now()})
                for fact, known in zip(page["ids"], page["metadatas"], strict=True)
                if self.AT not in known
            ]
            if undated:
                self._collection.update(
                    ids=[fact for fact, _ in undated],
                    metadatas=[known for _, known in undated],
                )
