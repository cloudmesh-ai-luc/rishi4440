"""Deterministic stand-in for Ollama's HTTP endpoints for the local smoke test."""
import hashlib
import math
import re

from fastapi import FastAPI

app = FastAPI()
DATABASE_RESTART = re.compile(r"restart|shutdown|ready for connections|starting as process", re.I)


def embedding(text):
    text = text.lower()
    if "mysql" in text or "database" in text:
        if DATABASE_RESTART.search(text):
            return [1.0] + [0.0] * 32
    marker = re.search(r"\bragsmoke[0-9a-f]{32}\b", text)
    if marker:
        digest = hashlib.sha256(marker[0].encode()).digest()
        return [0.0] + [(1 if byte % 2 else -1) / math.sqrt(32) for byte in digest]
    vector = [0.0] * 33
    for word in set(re.findall(r"\w+", text)):
        digest = hashlib.sha256(word.encode()).digest()
        vector[1 + digest[0] % 32] += 1 if digest[1] % 2 else -1
    length = math.sqrt(sum(value * value for value in vector))
    return [value / length for value in vector] if length else [0.0] * 32 + [1.0]


@app.post("/api/embed")
def embed(body: dict):
    return {"embeddings": [embedding(text) for text in body["input"]]}


@app.post("/api/chat")
def chat(body: dict):
    return {"message": {"content": "Mock answer. See the cited log evidence in entry 1."}}
