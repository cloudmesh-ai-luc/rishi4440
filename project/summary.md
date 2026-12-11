# Containerized RAG Log Investigator for an E‑Commerce Application
**Author:** Rushikesh R. Shirat
**Supervisor:** Gregor von Laszewski
**Keywords:** ML Inference, Cloud Computing, DevOps, AI, FastAPI, DistilBERT, PostgreSQL, Docker, Multi‑Cloud, Prometheus, Grafana

# Project Overview
The project implements a **RAG (Retrieval‑Augmented Generation) log investigator** that assists operators in troubleshooting an e‑commerce storefront.  A PrestaShop instance and MySQL database generate synthetic activity; logs are collected by Fluent Bit, normalized, and indexed in Chroma.  A FastAPI backend retrieves relevant log chunks, sends them to a locally‑hosted **Ollama** LLM on a DGX Spark for embedding and answer generation, and returns evidence‑backed explanations via a restricted web UI.

# Cloud Computing
The core services (PrestaShop, MySQL, Fluent Bit, FastAPI, Chroma) run on a **Jetstream2 OpenStack VM** using Docker Compose.  A separate **proxy VM** hosts Caddy to expose the storefront over HTTPS while keeping the investigator and database behind private network interfaces.  Private connectivity to the DGX Spark is established via **Tailscale**, ensuring the AI inference service remains off‑public‑internet.  The architecture is visualized in `project/images/jetstream-live-deployment.png` and `project/images/jetstream-live-architecture.png`.

# DevOps
Automation is driven by a comprehensive **Makefile** that provides targets for deployment (`make deploy`), lifecycle control (`make start`, `make stop`, `make destroy`), testing (`make test`), monitoring (`make monitor`), and load‑testing (`make load`).  CI is defined in `.github/workflows/project-ci.yml` and runs unit tests (with mocked Ollama), validates Docker Compose files, and builds the investigator image on each push.  Prometheus and Grafana are configured to scrape FastAPI metrics and display live request rates, error rates, and latency per cloud.

# AI
The AI component is a **DistilBERT‑based sentiment model** hosted on the DGX Spark via Ollama.  When a question is submitted, the FastAPI service creates an embedding for the query, retrieves the top‑k most relevant log vectors from Chroma, and passes both the query and evidence to the LLM for a concise, evidence‑backed answer.  An optional `min_score` threshold enables an **AI review filter** that returns `UNCERTAIN` when the model confidence is insufficient, ensuring operators are not presented with speculative conclusions.

# Cross‑Domain Integration
The solution tightly integrates three domains:
* **Cloud:** Jetstream2 VMs host the containerized stack, while Tailscale provides a secure bridge to the DGX Spark inference host.
* **DevOps:** The Makefile, GitHub Actions CI, and Docker health checks guarantee reproducible builds, automated testing, and continuous monitoring.
* **AI:** Ollama‑driven embeddings and LLM‑generated explanations augment deterministic log analysis, demonstrating a practical RAG workflow within a cloud‑native environment.
This integration showcases how cloud provisioning, DevOps automation, and AI inference can be combined to deliver a robust, observable troubleshooting platform.

# References
- Repository URL: [https://github.com/cloudmesh-ai-luc/rishi4440](https://github.com/cloudmesh-ai-luc/rishi4440)  
- Report URL: [https://github.com/cloudmesh-ai-luc/rishi4440/blob/main/project/project.md](https://github.com/cloudmesh-ai-luc/rishi4440/blob/main/project/project.md)  
- Documentation/Manual URL: [https://cloudmesh-ai-luc.github.io/rishi4440/](https://cloudmesh-ai-luc.github.io/rishi4440/)