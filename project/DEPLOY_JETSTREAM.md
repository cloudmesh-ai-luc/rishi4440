# Deploy RAG Log Investigator on Jetstream2

The Jetstream VM runs PrestaShop, MySQL, Fluent Bit, FastAPI, and Chroma. Ollama runs on the DGX Spark. This guide uses an SSH tunnel for the operator's browser and Tailscale for inference traffic between the VM and Spark.

## 1. Create and prepare the VM

- Create an Ubuntu VM in your Jetstream2 allocation and add your SSH public key. Copy the SSH user and hostname from the instance details. Keep inbound access limited to the SSH path you use. The storefront and investigator bind to loopback for this deployment. [Create an Exosphere instance](https://docs.jetstream-cloud.org/ui/exo/create_instance/) · [Access the instance over SSH](https://docs.jetstream-cloud.org/ui/exo/access-instance/) · [Jetstream2 security](https://docs.jetstream-cloud.org/faq/security/)
- Install Docker Engine, Buildx, and the Docker Compose plugin. This project uses Docker's Unix-socket fluentd logging driver. Use Engine 28.5.2 or later and verify `docker info` and `docker compose version` from your VM account. [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)
- Install Tailscale on the VM and run `sudo tailscale up` to connect it to the Spark's tailnet. Configure Ollama on the Spark to accept the VM's connection over the tailnet. Allow the VM to reach the Spark's Ollama port through your tailnet policy and Spark firewall. Keep Ollama private. [Tailscale on Linux](https://tailscale.com/docs/install/linux)

On the DGX Spark, run `tailscale ip -4` to find the address to use in `OLLAMA_BASE_URL`. Run `ollama list` on the Spark to confirm the exact installed model names. If Ollama currently listens only on loopback, configure it to listen on the Spark's Tailscale interface. [Tailscale CLI](https://tailscale.com/docs/reference/tailscale-cli) · [Ollama network configuration](https://docs.ollama.com/faq#how-can-i-expose-ollama-on-my-network)

From the VM, test the Spark before deploying. Substitute the Spark's Tailscale IP or MagicDNS name.

```sh
tailscale status
curl -fsS --max-time 10 http://SPARK_TAILSCALE_HOST:11434/api/tags
```

The response should list both the chat model and the embedding model.

## 2. Get the project onto the VM

After pushing to GitHub, run this on the VM. Replace `REPO_URL` with your GitHub clone URL. For a private repo, use your existing GitHub authentication.

```sh
git clone REPO_URL ~/rishi4440
cd ~/rishi4440/project
```

For a manual transfer before pushing to GitHub, use the following steps instead.

On your local PC, replace `USER@JETSTREAM_HOST` with the SSH target shown in Jetstream. This copies the source files for a fresh deployment. The local `.env`, Docker volumes, and existing logs stay on your PC. The VM starts with its own demo data and log history.

```sh
cd ~/rishi4440/project
JETSTREAM_SSH='USER@JETSTREAM_HOST'
tar --exclude='__pycache__' -czf - \
  Dockerfile .dockerignore .env.example .gitignore requirements.txt requirements-test.txt \
  compose.yaml compose.mock.yaml investigator fluent-bit scripts tests README.md DEPLOY_JETSTREAM.md |
  ssh "$JETSTREAM_SSH" 'mkdir -p ~/rishi4440/project && tar -xzf - -C ~/rishi4440/project'
```

## 3. Configure and start

On the VM, run the commands below and edit `.env` before starting Docker. Set `SHOP_ADMIN_EMAIL` and replace the demo values for `SHOP_ADMIN_PASSWORD`, `MYSQL_ROOT_PASSWORD`, and `MYSQL_PASSWORD` with unique strong passwords before the first boot. Keep `SHOP_BIND=127.0.0.1` and `SHOP_DOMAIN=localhost:8080` for the tunnel shown below.

```sh
cd ~/rishi4440/project
mkdir -p .runtime
if [ ! -e .env ]; then (umask 077; cp .env.example .env); fi
nano .env
```

Set these values in the file. The models below are the ones verified locally against the Spark.

```dotenv
OLLAMA_BASE_URL=http://SPARK_TAILSCALE_HOST:11434
OLLAMA_CHAT_MODEL=llama3.1:8b
OLLAMA_EMBED_MODEL=nomic-embed-text:latest
```

Run Compose from the project directory so Docker can find the Fluent Bit socket. Use the base Compose file for live Ollama.

```sh
docker compose config --quiet
docker compose up --build -d --wait --wait-timeout 300
docker compose ps
```

## 4. Verify the cloud deployment

On the VM, check that the **API container** can reach the Spark over Tailscale.

```sh
docker compose exec -T investigator python - <<'PY'
import json
import os
from urllib.request import urlopen

with urlopen(os.environ["OLLAMA_BASE_URL"].rstrip("/") + "/api/tags", timeout=10) as response:
    installed = {model["name"] for model in json.load(response)["models"]}
required = {os.environ["OLLAMA_CHAT_MODEL"], os.environ["OLLAMA_EMBED_MODEL"]}
missing = required - installed
if missing:
    raise SystemExit(f"Missing models: {', '.join(sorted(missing))}")
print("Ollama reachable from FastAPI and both models are installed.")
PY
```

Generate a storefront request and check delivery to FastAPI. A recent `POST /internal/logs` with HTTP 202 confirms ingestion.

```sh
curl -fsS http://localhost:8080/ -o /dev/null
docker compose logs --since 2m fluent-bit investigator
python3 scripts/chat.py "Show recent MySQL startup messages and cite their timestamps."
```

Check the answer against its log excerpts. If you have already restarted MySQL on the VM, ask `What happened when the database restarted?` and check that the timeline includes both shutdown and the main server's readiness. A fresh install has no restart timeline.

## 5. Open the GUI on your PC

From the local PC, open an SSH tunnel and leave that terminal running. Ports `18800` and `8080` must be free on your PC. If your local demo already uses `8080`, omit the storefront forward and use the VM's `curl` check above.

```sh
ssh -N -o ExitOnForwardFailure=yes \
  -L 18800:127.0.0.1:8800 -L 8080:127.0.0.1:8080 USER@JETSTREAM_HOST
```

- Browser chat at http://127.0.0.1:18800
- Storefront at http://localhost:8080
- Terminal chat from your local checkout with `python3 scripts/chat.py --url http://127.0.0.1:18800`

On the VM, `docker compose stop` stops the services and retains the data volumes. After a VM reboot, run `docker compose up -d --wait` from the project directory to bring the stack back.

These steps were prepared against the local stack. Deployment and Tailscale connectivity from Jetstream still need verification on your VM.
