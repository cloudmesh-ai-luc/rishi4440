import os
import uuid

import pytest
from fastapi.testclient import TestClient

from investigator.api import OllamaUnavailable, chroma_collection, create_app, normalize
from tests.mock_ollama import embedding


class MockOllama:
    embed_model = "unit-test"

    def __init__(self):
        self.available = True
        self.chat_available = True

    def embed(self, texts):
        if not self.available:
            raise OllamaUnavailable
        return [embedding(text) for text in texts]

    def answer(self, question, evidence):
        if not self.chat_available:
            raise OllamaUnavailable
        return f"See {evidence[0]['service']} entry {evidence[0]['entry']}."


class MemoryCollection:
    def __init__(self):
        self.records = {}

    def upsert(self, ids, documents, embeddings, metadatas):
        self.records.update(zip(ids, zip(embeddings, metadatas)))

    def query(self, query_embeddings, n_results, include):
        vector = query_embeddings[0]
        ranked = [
            (1 - sum(x * y for x, y in zip(vector, embedding)), metadata)
            for embedding, metadata in self.records.values()
        ]
        ranked.sort(key=lambda match: match[0])
        return {
            "distances": [[distance for distance, _ in ranked[:n_results]]],
            "metadatas": [[metadata for _, metadata in ranked[:n_results]]],
        }


@pytest.fixture
def investigator(tmp_path):
    model = MockOllama()
    if os.getenv("TEST_CHROMA") == "1":
        model.embed_model = f"test-{uuid.uuid4().hex}"
        factory = chroma_collection
    else:
        collection = MemoryCollection()
        factory = lambda _model: collection
    app = create_app(tmp_path / "events.db", model, factory)
    with TestClient(app) as client:
        yield client, model


def test_normalize_redacts_sensitive_values():
    evt = {
        "service": "mysql",
        "date": "2026-12-01T01:02:03Z",
        "log": 'user=person@example.com password="private value" token=fake jdbc://a:b@host',
    }
    ((event_id, service, timestamp, message),) = normalize([evt, {"service": []}])
    assert len(event_id) == 64
    assert service == "mysql"
    assert timestamp == evt["date"]
    assert message == "user=[EMAIL] password=[REDACTED] token=[REDACTED] jdbc://[REDACTED]@host"


def test_retrieval_and_outage_recovery(investigator):
    client, model = investigator
    question = {"question": "When was MySQL ready for connections?"}
    assert client.get("/health").json() == {"status": "ok"}
    assert client.post("/question", json=question).json()["status"] == "insufficient_evidence"
    model.available = False
    event = {"service": "mysql", "date": "2026-12-01T01:02:03Z", "log": "MySQL ready for connections"}
    assert client.post("/internal/logs", json=[event, event]).json() == {"stored": 1}
    unavailable = client.post("/question", json=question)
    assert unavailable.status_code == 503
    assert unavailable.json() == {"status": "ai_unavailable", "answer": None, "evidence": []}
    model.available = True
    model.chat_available = False
    unavailable = client.post("/question", json=question)
    assert unavailable.status_code == 503
    assert unavailable.json()["evidence"][0]["excerpt"] == event["log"]
    model.chat_available = True
    result = client.post("/question", json=question).json()
    assert result["status"] == "answered"
    assert result["answer"] == "See mysql entry 1."
    assert result["evidence"] == [
        {"entry": 1, "service": "mysql", "timestamp": event["date"], "excerpt": event["log"]}
    ]
    assert client.post("/question", json={"question": "How tall is the Eiffel Tower?"}).json()[
        "status"
    ] == "insufficient_evidence"


def test_mysql_restart_uses_latest_timeline(investigator):
    client, model = investigator
    messages = [
        "[MY-010116] mysqld starting as process 122",
        "[MY-010931] mysqld: ready for connections. port: 0",
        "[MY-013172] Received SHUTDOWN from user root.",
        "[MY-010910] Shutdown complete",
        "[MY-010116] mysqld starting as process 1",
        "[MY-010931] mysqld: ready for connections. port: 3306",
        "[MY-013172] Received SHUTDOWN from user signal.",
        "[MY-010910] Shutdown complete",
        "[MY-010116] mysqld starting as process 1",
        "[MY-011323] X Plugin ready for connections. port: 33060",
        "[MY-010931] mysqld: ready for connections. port: 3306",
        "[MY-013172] Received SHUTDOWN from user signal.",
        "[MY-010116] mysqld starting as process 1",
    ]
    events = [
        {"service": "mysql", "date": f"2026-12-02T00:00:{i:02d}.000000Z", "log": message}
        for i, message in enumerate(messages)
    ]
    question = {"question": "What happened when the database restarted?"}
    client.post("/internal/logs", json=events[:6])
    assert client.post("/question", json=question).json()["status"] == "insufficient_evidence"

    client.post("/internal/logs", json=events[6:11])
    model.available = model.chat_available = False
    result = client.post("/question", json=question).json()
    assert result["status"] == "answered"
    assert [item["timestamp"] for item in result["evidence"]] == [
        events[i]["date"] for i in (6, 7, 8, 10)
    ]
    assert f"MySQL was ready for connections at {events[10]['date']}" in result["answer"]

    client.post("/internal/logs", json=events[11:])
    result = client.post("/question", json=question).json()
    assert [item["timestamp"] for item in result["evidence"]] == [
        events[i]["date"] for i in (11, 12)
    ]
    assert "do not yet show when MySQL was ready" in result["answer"]
