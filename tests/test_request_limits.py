"""A request over the limit gets a 422 before any work starts."""

import pytest
from fastapi.testclient import TestClient

from memory_lab.api import app

LONG = "a" * 200_001


class TestRequestLimits:
    @pytest.mark.parametrize(
        ("path", "body"),
        [
            ("/chat", {"session_id": "s", "message": LONG}),
            ("/chat", {"session_id": "s" * 301, "message": "m"}),
            (
                "/chat",
                {
                    "session_id": "s",
                    "message": "m",
                    "history": [{"role": "user"}] * 201,
                },
            ),
            (
                "/feedback",
                {
                    "session_id": "s",
                    "user_message": LONG,
                    "ai_response": "",
                    "rating": 1,
                },
            ),
        ],
    )
    def test_too_large_is_refused(self, path, body):
        assert TestClient(app).post(path, json=body).status_code == 422
