# RAG Log Investigator

This sample shop uses PrestaShop and MySQL. Docker sends their container logs to Fluent Bit over a local Unix socket. Fluent Bit forwards them to FastAPI over a private Compose network. FastAPI redacts and stores the events in SQLite. A question embeds the pending events and searches Chroma, then sends the question and matching excerpts to Ollama.

## Start locally

Run these commands from the project directory on a Linux host with Docker Engine 28.5.2 or later and the Compose v2 plugin. The Docker daemon needs access to the project directory for the logging socket. Use a local Docker context and keep the project path short enough for a Unix socket (less than 108 bytes including `.runtime/fluent.sock`).

```sh
./scripts/start.sh --mock
```

After a new Docker group assignment, start a fresh login shell or use `sg docker` to pick up the group.

The script creates an untracked `.env` from [`.env.example`](.env.example) with unique database and shop passwords. The mock runs without Ollama. For live inference, set the following in your own `.env`, then run `./scripts/start.sh --live`:

| Setting | Value to supply |
| --- | --- |
| `OLLAMA_BASE_URL` | Your reachable Ollama URL. Use the Spark's Tailscale URL for a private remote server. |
| `OLLAMA_CHAT_MODEL` | The exact chat model name reported by your Ollama server |
| `OLLAMA_EMBED_MODEL` | The exact embedding model name reported by your Ollama server |

For Ollama on the Linux Docker host, use `http://host.docker.internal:11434`. Configure Ollama to listen on an interface reachable from Docker and restrict access to the Docker network. The app container has a host-gateway mapping for that name.

For a source handoff, run `./scripts/package-release.sh /tmp/rag-release.tar.gz`. The archive includes the app, scripts, and configuration templates. Keep the populated `.env`, proxy environment file, SSH keys and configuration, and OpenStack credentials on the machines where they are used. Review any screenshots and smoke-test evidence separately before publishing them.

Open the demo shop at http://localhost:8080. Set `SHOP_PORT` and `SHOP_DOMAIN` together to change the port. The first PrestaShop install may take a few minutes. Use synthetic shop activity.

The storefront and investigator publish local ports, bound to loopback by default. The investigator is always bound to loopback. MySQL, PrestaShop, SQLite, and Chroma use named volumes. Stop services with `docker compose stop` to keep the containers and data. The Docker logging driver can buffer during collector startup, but that buffer is in memory. Application logs are durable once the ingestion endpoint acknowledges them.

## Mock smoke test

The mock runs the same HTTP paths as Ollama using deterministic embeddings and a canned answer. The smoke test requests a shop page, finds the resulting Apache access log via Chroma, restarts the demo database, and asks about the restart. It also stops the mock, verifies the API reports the outage, and confirms retrieval of a storefront event generated during the outage after the mock restarts.

```sh
./scripts/start.sh --mock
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

## Deploy on Jetstream2

Run the Docker Compose stack on one Ubuntu VM. Keep Ollama on the DGX Spark and reach it from Jetstream over Tailscale. Use SSH to reach the VM and forward the storefront and chat ports to your PC.

[Live two-VM deployment diagram](jetstream-live-deployment.svg) · [Live application architecture diagram](jetstream-live-architecture.svg)

[Deployment PNG](jetstream-live-deployment.png) · [Architecture PNG](jetstream-live-architecture.png)

### 1. Create the VM or use an existing one

On your PC, use the OpenStack CLI with the Jetstream allocation in your existing `clouds.yaml`. Choose an Ubuntu 24.04 image, an x86-64 flavor with at least 8 GiB of RAM for the demo, a routed allocation network, your uploaded SSH keypair, and an unassociated floating IP. Use an SSH security group that allows TCP 22 from your management IP and allows outbound access. The VM script uses existing allocation resources. [Jetstream CLI launch](https://docs.jetstream-cloud.org/ui/cli/launch/) · [Jetstream network setup](https://docs.jetstream-cloud.org/ui/cli/network/) · [Jetstream security groups](https://docs.jetstream-cloud.org/ui/cli/security_group/)

```bash
export OS_CLOUD=jetstream
openstack image list
openstack flavor list
openstack network list
openstack keypair list
openstack security group list
openstack floating ip list

# Supply the names or IDs from your allocation.
./scripts/jetstream-vm.sh rushis_project_vm IMAGE FLAVOR NETWORK KEYPAIR SSH_GROUP FLOATING_IP
```

If using the Cloudmesh virtual environment's CLI, set `OPENSTACK_BIN` to its absolute path before running the script. The script prints the new server ID, waits for `ACTIVE`, and associates the floating IP. Keep that ID for the provisioning smoke evidence. For an existing Ubuntu VM, use its SSH target directly and skip provisioning.

Check free disk space with `df -h /` after the first build. The featured Ubuntu image on a 20 GiB boot disk left under 1 GiB free after initial deployment. Choose a minimal Ubuntu image or a larger boot volume for deployments that retain more logs and images.

### 2. Transfer the source

From `rag_project` on your PC, set the SSH target. The allowlist sends the source while keeping your local configuration and log history on your PC.

```bash
JETSTREAM_SSH='ubuntu@FLOATING_IP'
ssh "$JETSTREAM_SSH" 'hostname && cloud-init status --wait'

./scripts/package-release.sh /tmp/rag-release.tar.gz
ssh "$JETSTREAM_SSH" 'mkdir -p ~/rag_project && tar -xzf - -C ~/rag_project' < /tmp/rag-release.tar.gz
```

### 3. Bootstrap and enroll in Tailscale

On the VM:

```bash
cd ~/rag_project
sudo ./scripts/jetstream-bootstrap.sh
sudo tailscale up
tailscale status
```

The bootstrap reuses Docker on the featured Jetstream Ubuntu image and verifies that the Engine supports Unix-socket logging.

Open the login URL from `tailscale up` and enroll the VM in the Spark's tailnet. Approve the node if your tailnet requires it. Use the Spark's Tailscale IPv4 address for Ollama so the Docker container can connect without relying on MagicDNS. The tailnet policy and Spark firewall must allow this VM to reach Ollama on TCP 11434. [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/) · [Tailscale on Linux](https://tailscale.com/docs/install/linux)

### 4. Deploy

On the VM, from `~/rag_project`, initialize the private configuration:

```bash
python3 scripts/init-config.py
${EDITOR:-nano} .env
```

Set `OLLAMA_BASE_URL` to your Spark's private Ollama URL and set `OLLAMA_CHAT_MODEL` and `OLLAMA_EMBED_MODEL` to the installed model names. Set `SHOP_ADMIN_EMAIL` before first boot if you need a custom admin account. For an existing deployment, keep the passwords that match its MySQL volume.

```bash
./scripts/jetstream-deploy.sh --live
```

To deploy from GitHub instead of the transferred working tree, use the repository URL and branch. On the first checkout, use `--configure` to pull the source and initialize its private `.env` before starting any containers:

```bash
RAG_GIT_URL='git@github.com:OWNER/REPO.git' RAG_GIT_REF=main \
  ./scripts/jetstream-deploy.sh --configure
cd ~/rag-release/project
${EDITOR:-nano} .env
./scripts/jetstream-deploy.sh --live
```

The GitHub checkout needs the app under `project/` by default and read access for the VM, such as a read-only deploy key for a private repo. Set `RAG_GIT_SUBDIR=.` for a stand-alone app repo. Use the same source directory on redeploy so Compose finds the same project and volumes.

### 5. Record smoke-test evidence

From your PC, record VM status and confirm SSH. On the VM, run the application smoke test from the deployed project directory.

```bash
# PC
openstack server show SERVER_ID -f value -c status
ssh "$JETSTREAM_SSH" hostname

# VM, Bash
mkdir -p results
set -o pipefail
# Run from the deployed Compose directory. Use the transferred version of the test.
sudo python3 ~/rag_project/scripts/smoke.py --live |& tee "results/jetstream-smoke-$(date -u +%Y%m%dT%H%M%SZ).log"
```

The application smoke test checks the health endpoint, browser UI, and both Spark models from inside the API container. It creates a unique storefront request, then requires the chatbot to return that exact marker with a timestamped log citation. To also verify a fresh MySQL shutdown and readiness timeline, add `--restart-mysql` on the demo VM. That option briefly interrupts the storefront.

While waiting for tailnet access, you can exercise the deployment on Jetstream with the mock model. This checks real storefront log ingestion, Chroma retrieval, a MySQL restart, and recovery from a simulated model outage:

```bash
./scripts/jetstream-deploy.sh --mock
sudo python3 scripts/smoke.py
```

Set the Spark URL and model names in `.env`, deploy again with `--live`, then run the live smoke test above.

### 6. Open the chatbot

Use this tunnel for an SSH-only deployment. Once the dedicated proxy is enabled, use its HTTPS storefront URL and authenticated chatbot URL. The storefront redirects to its configured public URL even when reached over the old tunnel.

From your PC, keep this tunnel running:

```bash
ssh -N -o ExitOnForwardFailure=yes \
  -L 18800:127.0.0.1:8800 -L 8080:127.0.0.1:8080 "$JETSTREAM_SSH"
```

Open the chatbot at http://127.0.0.1:18800 and the storefront at http://localhost:8080. If local port 8080 is occupied, omit that forward. For terminal chat, run `python3 scripts/chat.py --url http://127.0.0.1:18800` from your PC checkout.

On the VM, `sudo docker compose stop` stops the services and retains the volumes. After a VM reboot, rerun the deploy command to bring the stack back.

For an application rollback, restore the previously verified source snapshot in the same Compose directory, keep the VM's existing `.env`, and run the deployment command and smoke test again. Record the source commit or archive checksum before changing releases. The first Jetstream deployment used an SSH-transferred source snapshot from `rag_project`, so it has no deployed Git commit. Keep the demo VM running for the course. When the demo is over and teardown has been approved, use the project resource inventory to remove the dedicated VM, its floating IP, and its SSH security group. Preserve the shared network and registered keypair.

### GitHub Actions

The workflow at `.github/workflows/project-ci.yml` runs the API tests with mocked Ollama, validates both Compose configurations, and builds the investigator image. It works with the app at the repository root or in `project/`. In the course repository, the workflow is at `.github/workflows/project-ci.yml` at the repository root. GitHub runs these checks on pushes and pull requests. The Jetstream smoke test runs on the deployed VM with live Ollama. [GitHub Actions Python guide](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)

### Direct browser access through a dedicated proxy

Use an Ubuntu 24.04 proxy VM such as `m3.tiny` and keep the Compose app on its existing VM. The proxy serves the public storefront on HTTPS port 443 and the sign-in-protected investigator at `/chat/` on HTTPS port 8443. The separate ports give the two sites distinct browser origins. The proxy forwards requests to the app VM over Tailscale. The app VM's published Docker ports stay on loopback. Ollama stays on the DGX Spark.

1. Provision the proxy with a dedicated security group and floating IP. Run `sudo ./scripts/jetstream-proxy-bootstrap.sh` and enroll it with `sudo tailscale up`. Restrict SSH to the management source. Open TCP 80 for certificate validation and TCP 443 and 8443 for HTTPS on the proxy's security group only.
2. On the app VM, run `sudo ./scripts/jetstream-origin.sh PROXY_TAILSCALE_IP`. The origin sockets listen on the app's Tailscale interface, forward to loopback, and allow the proxy's Tailscale address. Verify that the proxy can reach both origins and another tailnet client cannot.
3. Transfer the Caddy configuration, `investigator/web/`, and `scripts/jetstream-proxy-configure.sh` to the proxy, keeping their relative paths. Create a private proxy environment file with `RAG_PUBLIC_HOST` set to the proxy's public address, `RAG_ORIGIN_IP` set to the app's Tailscale IPv4, and `RAG_CHAT_HASH` set to the bcrypt hash of a strong operator password. Run `sudo ./scripts/jetstream-proxy-configure.sh PRIVATE_ENV_FILE`. The proxy accepts the `operator` account over HTTPS and only forwards the browser's health and question API calls. It serves the chatbot HTML and assets itself. [Caddy TLS configuration](https://caddyserver.com/docs/caddyfile/directives/tls) · [Let's Encrypt IP certificates](https://letsencrypt.org/2026/01/15/6day-and-ip-general-availability)
4. Once the proxy certificate and origin routes work, run `./scripts/jetstream-storefront-url.sh PUBLIC_PROXY_HOST 1` from the app VM's Compose directory. This updates the shop's canonical address and SSL settings. Storefront links will then use the proxy rather than the SSH forward.
5. From your PC, run `python3 scripts/smoke_public.py https://PUBLIC_PROXY_HOST PRIVATE_PASSWORD_FILE --chat-url https://PUBLIC_PROXY_HOST:8443`. It verifies trusted TLS, the public storefront, anonymous chatbot rejection, authenticated retrieval with live Ollama, and blocked internal routes.

The chatbot opens a sign-in page for the `operator` account. The proxy-side `rag-chat-auth` service issues eight-hour sessions, stores only session token digests, and revokes the session when the operator chooses **Sign out**. For a proxy deployed before browser sign-in was added, install `python3-bcrypt` before rerunning the proxy configuration script. Caddy checks the session before serving the chat page or forwarding API calls. [Caddy forward authentication](https://caddyserver.com/docs/caddyfile/directives/forward_auth)

For subsequent app-VM smoke runs, set `SHOP_URL` to the proxy's HTTPS URL. For example, run `sudo env SHOP_URL=https://PUBLIC_PROXY_HOST python3 scripts/smoke.py --live` from the Compose directory.

To restore the storefront's original SSH-only URL, run `./scripts/jetstream-storefront-url.sh localhost:8080 0` on the app VM, disable the two `rag-origin-*.socket` units, and remove the HTTP and HTTPS ingress rules from the dedicated proxy group.

## Test evidence

See the [Jetstream verification summary](results/jetstream-verification.md) for smoke-test results and links to the captured output.
