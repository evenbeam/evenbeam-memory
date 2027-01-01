"""Whose memory a request reads and writes."""

from typing import Annotated, Self

from fastapi import Header
from pydantic import BaseModel


class MemorySpace(BaseModel):
    """The studio names the project and the owner, a person or one run. The
    lab alone has one space. Nothing of one space is visible in another."""

    project: str = "local"
    owner: str = "local"

    @classmethod
    def of_request(
        cls,
        project: Annotated[str, Header(alias="X-Evenbeam-Project")] = "local",
        owner: Annotated[str, Header(alias="X-Evenbeam-Owner")] = "local",
    ) -> Self:
        return cls(project=project, owner=owner)

    @property
    def name(self) -> str:
        return f"{self.project}/{self.owner}"

    def thread(self, session_id: str) -> str:
        return f"{self.name}:{session_id}"
