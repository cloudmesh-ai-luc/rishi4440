# RAG Log Investigator

This sample shop uses PrestaShop and MySQL. Docker sends their container logs to Fluent Bit over a local Unix socket. Fluent Bit forwards them to FastAPI over a private Compose network. FastAPI redacts and stores the events in SQLite. A question embeds the pending events and searches Chroma, then sends the question and matching excerpts to Ollama.

## Start locally

Run these commands from the project directory on a Linux host with Docker Engine 28.5.2 or later and the Compose v2 plugin. The Docker daemon needs access to the project directory for the logging socket. Use a local Docker context and keep the project path short enough for a Unix socket (less than 108 bytes including `.runtime/fluent.sock`).

```sh
mkdir -p .runtime
cp -n .env.example .env
docker compose config --quiet
docker compose up --build -d --wait
```

After a new Docker group assignment, start a fresh login shell or use `sg docker` to pick up the group.

Open the demo shop at http://localhost:8080. Set `SHOP_PORT` and `SHOP_DOMAIN` together to change the port. The first PrestaShop install may take a few minutes. Use synthetic shop activity.

The storefront and investigator publish local ports, bound to loopback by default. The investigator is always bound to loopback. MySQL, PrestaShop, SQLite, and Chroma use named volumes. Stop services with `docker compose stop` to keep the containers and data. The Docker logging driver can buffer during collector startup, but that buffer is in memory. Application logs are durable once the ingestion endpoint acknowledges them.

## Mock smoke test

The mock runs the same HTTP paths as Ollama using deterministic embeddings and a canned answer. The smoke test requests a shop page, finds the resulting Apache access log via Chroma, restarts the demo database, and asks about the restart. It also stops the mock, verifies the API reports the outage, and confirms retrieval of a storefront event generated during the outage after the mock restarts.

```sh
docker compose build investigator
docker compose -f compose.yaml -f compose.mock.yaml config --quiet
docker compose -f compose.yaml -f compose.mock.yaml up -d --wait --wait-timeout 300
python3 scripts/smoke.py
docker compose -f compose.yaml -f compose.mock.yaml stop
```

Use `SHOP_URL` if the smoke test needs a different storefront URL. Use `docker compose logs fluent-bit investigator` to diagnose ingestion and `docker compose logs prestashop mysql` to inspect the source logs. Run `python3 -m pip install -r requirements-test.txt` in a virtual environment and then `python3 -m pytest -q` for API tests.

## Ask a question

Open the browser chat at http://127.0.0.1:8800, or start the terminal interface:

```sh
python3 scripts/chat.py
python3 scripts/chat.py "Which MySQL logs say 'Received SHUTDOWN'? Cite their timestamps."
```

Both interfaces show the answer and the timestamped evidence. Each question runs its own search. Use `/quit` to exit the terminal interface. With a custom `INVESTIGATOR_PORT`, pass `--url http://127.0.0.1:<port>` to the terminal interface and use that port in the browser. The storefront remains at http://localhost:8080 by default.

On the Docker host or from an SSH session to it, make the request from inside the API container.

```sh
docker compose exec -T investigator python - <<'PY'
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError

data = json.dumps({"question": "What happened when the database restarted?"}).encode()
request = Request("http://localhost:8000/question", data=data,
                  headers={"Content-Type": "application/json"})
try:
    with urlopen(request, timeout=90) as response:
        print(response.read().decode())
except HTTPError as error:
    print(error.read().decode())
PY
```

The API returns an answer with numbered excerpts, service names, and timestamps. MySQL restart questions use timestamped shutdown, startup, and readiness events from the latest recorded restart. The API formats that timeline directly from the log evidence. Other questions use Chroma similarity search and Ollama. It returns `insufficient_evidence` when no excerpts qualify and HTTP 503 with `ai_unavailable` if Ollama is missing or unreachable. Received logs remain in SQLite and are picked up by the next successful question. If only chat fails, the 503 still includes retrieved excerpts. Switching embedding models creates a separate Chroma collection and reindexes the saved events.

## Jetstream and DGX Spark

Follow the [Jetstream deployment guide](DEPLOY_JETSTREAM.md) for VM setup, project transfer, Tailscale connectivity, Docker startup, and SSH access to the GUI.

Copy the project to the Linux VM and use the base Compose file. Put the DGX Spark's private Tailscale URL in `OLLAMA_BASE_URL` and set `OLLAMA_CHAT_MODEL` and `OLLAMA_EMBED_MODEL` to the models you've loaded there. The default shop bind supports access over an SSH tunnel such as `ssh -L 8080:127.0.0.1:8080 <operator>@<vm>`. Change the shop credentials before deployment. If you publish the storefront directly, set `SHOP_BIND` and `SHOP_DOMAIN` for that address and restrict VM ingress to the storefront and your approved SSH path.

Reach the investigator through SSH and `docker compose exec`. For the browser interface on your laptop, use `ssh -L 18800:127.0.0.1:8800 <operator>@<vm>` and open http://127.0.0.1:18800. The investigator port is bound to the VM's loopback interface. Confirm that the VM's API container can reach Ollama and repeat the question with the real model before the demo.
