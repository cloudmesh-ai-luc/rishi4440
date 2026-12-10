# Jetstream deployment verification

| Check | Result |
| --- | --- |
| OpenStack VM | `rushis_project_vm` reached `ACTIVE` with the `Featured-Ubuntu24` image and `m3.quad` flavor. |
| SSH and initialization | Existing SSH key authenticated as `ubuntu`. The SSH host key matched the OpenStack console fingerprint. Cloud-init completed. |
| Runtime | Docker Engine 29.10.1 and Compose 2.40.3 on the VM. Tailscale service is active. |
| Browser access | `/health` returned `{"status":"ok"}` and the chat page loaded over an SSH tunnel. |
| CI checks | Three API tests passed in Python 3.12. Both Compose configurations validated and the investigator image built. The workflow is staged in the development folder for a future GitHub run. |

The first bootstrap hit a Compose package conflict on the featured image. Docker recovered after package configuration and socket activation. The bootstrap now reuses a compatible installed Engine and available plugins.

The mock-mode application smoke test passed on Jetstream on December 9, 2026. A new storefront request reached Chroma and was retrieved through the investigator. The MySQL restart timeline showed the shutdown signal at 23:16:54 UTC and readiness at 23:16:57 UTC. During a simulated Ollama outage, the app returned HTTP 503, retained the new storefront log, and retrieved it when mock Ollama restarted.

[Full Jetstream deployment and smoke output](jetstream-mock-smoke-20261209T231341Z.txt)

The live cloud smoke test passed on December 9, 2026. The API container reached both Spark models over Tailscale and returned the exact storefront request with a citation at 23:21:28 UTC. The MySQL restart timeline showed shutdown at 23:21:37 UTC and readiness at 23:21:40 UTC. The five application services are deployed in live mode and the mock Ollama container is stopped.

[Full live Jetstream smoke output](jetstream-live-smoke-20261209T232117Z.txt)

A follow-up read-only check returned `1` from MySQL using the configured shop account and database. The storefront returned HTTP 200 and the API health endpoint returned `{"status":"ok"}`. Compose showed the two published ports bound to VM loopback. [Read-only check output](jetstream-readonly-checks.txt)

## Dedicated HTTPS proxy

The `m3.tiny` proxy `rushis_project_proxy` serves the storefront on HTTPS port 443 and the authenticated chatbot on HTTPS port 8443. Both routes use the app VM over Tailscale. The proxy reached both private origin sockets, and connection attempts from the workstation's Tailscale address timed out. Caddy obtained a trusted Let's Encrypt certificate for the proxy's floating IP.

The public smoke test passed on December 10, 2026 UTC. It verified the storefront and canonical URL, rejection of anonymous chatbot access, blocked admin and ingestion routes, and an authenticated Ollama answer citing the new storefront request.

[Public smoke output](jetstream-public-smoke-20261210T000102Z.txt)

## Recorded smoke runs

Six Jetstream application smoke attempts have saved logs. Five completed successfully, and the first attempt stopped before the app launched because Docker was unavailable. The mock-mode retry passed after the Docker service was recovered. The infrastructure preflight checks and the three API unit tests are tracked independently of these application runs.

| Jetstream run | Outcome |
| --- | --- |
| [Initial mock deployment](jetstream-mock-smoke-20261209T231246Z.txt) | Blocked by Docker startup |
| [Mock-mode retry](jetstream-mock-smoke-20261209T231341Z.txt) | Passed ingestion, restart timeline, and simulated Ollama outage recovery |
| [Live Ollama](jetstream-live-smoke-20261209T232117Z.txt) | Passed live inference and MySQL restart timeline |
| [Public HTTPS](jetstream-public-smoke-20261210T000102Z.txt) | Passed storefront, authenticated chatbot, and protected routes |
| [Product images](jetstream-public-smoke-images-20261210T000459Z.txt) | Passed public smoke test with a product image assertion |
| [Sign-in and sign-out](jetstream-login-smoke-20261210T000748Z.txt) | Passed valid sign-in, rejected invalid credentials, verified live retrieval, and rejected reuse of a logged-out session |

The earlier local scenario run had eight passes and one failure. The broad MySQL restart query that failed there was fixed and verified in the live Jetstream run. [Local scenario results](scenario-tests-v0.3.0.txt)

The follow-up public run verified that product images load over HTTPS. [Image smoke output](jetstream-public-smoke-images-20261210T000459Z.txt)
