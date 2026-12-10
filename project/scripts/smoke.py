"""Exercise the running stack from the Docker host."""
import argparse
import json
from datetime import datetime, timezone
import os
import subprocess
import time
import urllib.request
import uuid

COMPOSE = ["docker", "compose", "-f", "compose.yaml", "-f", "compose.mock.yaml"]
API_REQUEST = """
import json, sys, urllib.error, urllib.request
request = urllib.request.Request('http://localhost:8000/question',
    data=json.dumps({'question': sys.argv[1]}).encode(),
    headers={'Content-Type': 'application/json'})
try:
    response = urllib.request.urlopen(request, timeout=40)
except urllib.error.HTTPError as error:
    response = error
with response:
    print(json.dumps([response.status, json.load(response)]))
"""
LATEST_MYSQL_LOG = """
import os, sqlite3
with sqlite3.connect(os.environ['INVESTIGATOR_DB']) as db:
    print(db.execute("SELECT coalesce(max(rowid), 0) FROM events WHERE service = 'mysql'").fetchone()[0])
"""
HAS_SHOP_LOG = """
import os, sqlite3, sys
with sqlite3.connect(os.environ['INVESTIGATOR_DB']) as db:
    row = db.execute("SELECT 1 FROM events WHERE service = 'prestashop' AND instr(message, ?)",
                     (sys.argv[1],)).fetchone()
    print(int(row is not None))
"""
CHECK_MODELS = """
import json, os
from urllib.request import urlopen

with urlopen(os.environ["OLLAMA_BASE_URL"].rstrip("/") + "/api/tags", timeout=15) as response:
    installed = {model["name"] for model in json.load(response)["models"]}
required = {os.environ["OLLAMA_CHAT_MODEL"], os.environ["OLLAMA_EMBED_MODEL"]}
if required - installed:
    raise SystemExit("Missing Ollama models: " + ", ".join(sorted(required - installed)))
"""


def compose(*args):
    return subprocess.check_output([*COMPOSE, *args], text=True).strip()


def in_api(code, *args):
    return compose("exec", "-T", "investigator", "python", "-c", code, *args)


def question(text):
    return json.loads(in_api(API_REQUEST, text))


def wait_for(check, description):
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        result = check()
        if result:
            return result
        time.sleep(2)
    raise RuntimeError(description)


def request_storefront():
    marker = f"ragsmoke{uuid.uuid4().hex}"
    store = os.getenv("SHOP_URL", "http://localhost:8080")
    with urllib.request.urlopen(f"{store}/index.php?rag_smoke={marker}", timeout=20) as response:
        page = response.read()
        assert response.status == 200 and b"product" in page.lower()
        assert "/install" not in response.geturl()
    return marker


def find_storefront_log(marker, live=False):
    prompt = f"prestashop {marker}"
    if live:
        prompt = f"What timestamp is recorded for the PrestaShop request with marker {marker}?"
    status, response = question(prompt)
    answer = response.get("answer") or ""
    if status != 200 or response.get("status") != "answered" or not answer:
        return False
    if not live and not answer.startswith("Mock answer."):
        return False
    if any(
        record["service"] == "prestashop" and record["timestamp"] and marker in record["excerpt"]
        for record in response["evidence"]
    ):
        return response


def check_mysql_restart():
    before = int(in_api(LATEST_MYSQL_LOG))
    restart_time = datetime.now(timezone.utc).replace(microsecond=0)
    compose("restart", "mysql")
    wait_for(
        lambda: int(in_api(LATEST_MYSQL_LOG)) > before,
        "No new MySQL log reached the API after restart",
    )
    database_question = "What happened when the database restarted?"

    def current_restart():
        status, result = question(database_question)
        if status != 200 or result["status"] != "answered":
            return None
        if "MySQL was ready for connections at" not in result["answer"]:
            return None
        excerpts = [
            item["excerpt"].lower()
            for item in result["evidence"]
            if item["service"] == "mysql"
            and item["timestamp"]
            and datetime.fromisoformat(item["timestamp"].replace("Z", "+00:00")) >= restart_time
        ]
        if any("shutdown" in text for text in excerpts) and any(
            "ready for connections" in text for text in excerpts
        ):
            return result
        return None

    result = wait_for(current_restart, "The API did not return shutdown and readiness logs for this restart")
    print(json.dumps(result, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Use the Jetstream stack with live Ollama")
    parser.add_argument("--restart-mysql", action="store_true", help="Also restart the live demo database")
    args = parser.parse_args()
    if args.live:
        COMPOSE[:] = ["docker", "compose"]
        print(f"Jetstream application smoke test at {datetime.now(timezone.utc).isoformat()}", flush=True)
        api = os.getenv("INVESTIGATOR_URL", "http://127.0.0.1:8800").rstrip("/")
        with urllib.request.urlopen(f"{api}/health", timeout=10) as response:
            assert json.load(response)["status"] == "ok"
        with urllib.request.urlopen(api, timeout=10) as response:
            assert "text/html" in response.headers["Content-Type"]
        in_api(CHECK_MODELS)
        print("PASS: API health, browser UI, and Spark models from the API container", flush=True)

    marker = request_storefront()
    result = wait_for(
        lambda: find_storefront_log(marker, live=args.live),
        "The storefront access log did not appear in Chroma search",
    )
    print("PASS: Storefront and Fluent Bit → FastAPI → Chroma retrieval", flush=True)
    if not args.live or args.restart_mysql:
        check_mysql_restart()
    if args.live:
        print(json.dumps(result, indent=2), flush=True)
        print("PASS: Jetstream application smoke test", flush=True)
        return

    compose("stop", "ollama-mock")
    try:
        offline_marker = request_storefront()
        wait_for(
            lambda: in_api(HAS_SHOP_LOG, offline_marker) == "1",
            "The API did not durably store the event while Ollama was offline",
        )
        status, result = question(f"prestashop {offline_marker}")
        assert status == 503 and result["status"] == "ai_unavailable"
    finally:
        compose("start", "ollama-mock")
    wait_for(
        lambda: find_storefront_log(offline_marker),
        "The log received during the Ollama outage could not be retrieved",
    )
    print("AI-unavailable response and buffered event recovery passed", flush=True)


if __name__ == "__main__":
    main()
