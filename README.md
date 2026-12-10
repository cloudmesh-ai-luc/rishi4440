# Rushikesh Shirsat

## RAG Log Investigator — December 9, 2026

### What was built

- **Local.** Docker Compose starts PrestaShop, MySQL, Fluent Bit, FastAPI, and Chroma. The investigator stores redacted logs in SQLite and retrieves timestamped evidence through Chroma. Mock mode runs without a DGX Spark. [Local setup](project/README.md#start-locally)
- **Cloud.** A dedicated Jetstream2 proxy serves the public HTTPS storefront and sign-in-protected chatbot. The proxy reaches the app VM over Tailscale, and the app connects privately to Ollama on the DGX Spark. [Deployment guide](project/README.md#deploy-on-jetstream2)
- **Repeatable setup.** Deployment scripts cover VM provisioning, host setup, and application startup. Each deployment supplies its own Ollama URL and model names through a private `.env`. [Configuration template](project/.env.example)

### Application smoke tests

| Environment | Result | What was verified |
| --- | --- | --- |
| Local Docker, mock Ollama | Passed | A fresh release started, ingested a storefront log, reported the MySQL restart timeline, and recovered buffered logs after a simulated inference outage. |
| Jetstream, initial mock run and retry | Blocked, then passed | The first run stopped before startup because Docker was unavailable. The retry verified ingestion, restart evidence, and mock outage recovery. |
| Jetstream, live DGX Spark | Passed | The app reached both Ollama models over Tailscale, cited a new storefront event, and matched MySQL shutdown and readiness from the same restart. |
| Public HTTPS and product images | Passed in two runs | The storefront and images loaded over HTTPS, protected routes rejected anonymous requests, and an authenticated question returned log evidence. |
| Public sign-in and sign-out | Passed | Invalid credentials were rejected, a valid session retrieved live evidence, and sign-out revoked the session. |

Five of six Jetstream smoke runs passed. The three API tests also passed locally. [Full test evidence](project/results/jetstream-verification.md)

[Project report](project/project.md) · [Deployment diagram](project/jetstream-live-deployment.png) · [Architecture diagram](project/jetstream-live-architecture.png)

 Git-ID -> RISHI4440

*  Accounts: [Rushi's Piazza Accounts](https://piazza.com/class/mt5rkdsycb31c3/post/32)


Note:



## Cloudmesh-AI Contributions

Last updated: December 7, 2026
![Pull Request Screenshot]([https://github.com](https://github.com/cloudmesh-ai-luc/rishi4440/blob/main/assignments/PullRequest/dev4_PR_API2_CLI.png))
### Contribution Summary

- Submitted 14 pull requests to cloudmesh-ai-vm.
- Completed Jetstream smoke testing on dev3 and dev4.
- Identified and fixed VM lifecycle, floating IP, SSH key,
  configuration, and smoke-testing issues.
- Submitted benchmark results and LLM-assisted PR analyses.

### Smoke Test Results
[Smoke Test Results](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/tree/main/rishi4440/smoke)

| Test Suite | Passed | Failed | Skipped | Runtime |
|---|---:|---:|---:|---:|
| Dev3 CLI | 2 | 0 | 0 | 189.13s |
| Dev3 Provider | 1 | 0 | 0 | 120.95s |
| Dev4 API-2 | 15 | 0 | 1 | 88.38s |
| Dev4 CLI-2 | 10 | 0 | 0 | 204.41s |
| **Total** | **28** | **0** | **1** | |


### Dev3 Pull Requests

| PR | Contribution |
|---|---|
| [#200](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/200) | VM status detection and normalization |
| [#201](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/201) | Floating IP assignment |
| [#202](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/202) | SSH key management |
| [#203](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/203) | Image lookup and configuration validation |
| [#204](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/204) | Jetstream provider smoke tests |

### Dev4 API-2 Pull Requests

| PR | Contribution |
|---|---|
| [#207](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/207) | Floating IP lifecycle |
| [#208](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/208) | Cloud configuration integration |
| [#209](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/209) | VM reuse, timeout and SSH key management |
| [#210](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/210) | Smoke test fixtures, cleanup and benchmarks |

### Dev4 CLI-2 Pull Requests

| PR | Contribution |
|---|---|
| [#211](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/211) | CLI2 provider configuration |
| [#212](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/212) | VM reuse and benchmark reporting |
| [#213](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/213) | Temporary SSH key management |
| [#214](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/214) | OpenStack lifecycle polling |
| [#215](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/215) | SSH configuration and test validation |

### Benchmark Results

- [All submitted smoke test results](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/tree/main/rishi4440/smoke)
- [Dev3 benchmark](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/commit/f86a8ac)
- [Dev4 API-2 benchmark](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/commit/a8fb6e2)
- [Dev4 CLI-2 benchmark](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/commit/e050af7)

### Documentation and LLM-Assisted Analysis

- [Assignment Status and Progress](assignments/STATUS.md)
- [Dev3 PR Analysis](assignments/jetstream-pr-analysis.md)
- [Dev4 API-2 PR Analysis](assignments/jetstream-dev4-pr-analysis.md)
- [Dev4 CLI-2 PR Analysis](assignments/jetstream-cli2-pr-analysis.md)

### Cloud Provider Progress

- [x] Jetstream dev3 smoke testing
- [x] Jetstream dev4 API-2 smoke testing
- [x] Jetstream dev4 CLI-2 smoke testing
- [x] Benchmark submissions
- [x] Pull request submissions
- [x] LLM-assisted PR analysis
- [x] Supporting screenshots
- [x] PR review feedback
- [ ] Local cloud provider smoke testing
- [ ] Public cloud provider smoke testing

### Testing Limitations

The reported results represent successful combined test runs.
Individual PRs have not been independently smoke tested.
Other cloud providers remain untested, and PR integration
is subject to maintainer review.

---

## Week 4 Tasks (Due Sep 24, 2026, 9am)

- [x] Assignment W4.1: VM on local machine via Makefile
  - [x] Pick a local VM framework and ensure it is installed.
  - [x] Write a Makefile with all the necessary targets to manage a single VM.
  - [x] Configure/determine how to manage multiple machines.
  - [x] Organize different Makefiles for different local and cloud environments using directories.
  - [x] [Local VM Report](assignments/week4/local/week4-local.md)

- [ ] Assignment W4.2: VM on Jetstream 2
  - [x] Install the OpenStack command-line client.
  - [ ] Write a Makefile with all the necessary targets to manage a single VM.
  - [x] Configure/determine how to manage multiple machines.
  - [x] Check your work into your repository.
  - [x] [Jetstream 2 Report](assignments/week4/jetstream/week4-jetstream.md)

- [ ] Assignment W4.3: VM on Chameleon Cloud
  - [x] Install the OpenStack command-line client.
  - [x] Install python-chi.
  - [x] Write a Makefile with all the necessary targets to manage a single VM.
  - [x] Configure/determine how to manage multiple machines.
  - [x] Check your work into your repository.
  - [ ] [Chameleon Cloud Report](assignments/week4/chameleon/week4-chameleon.md)

- [ ] Assignment W4.4: Review Python
  - [x] Set up a Python virtual environment (using venv or pyenv; avoid conda/miniconda unless strictly justified).
  - [x] Ensure the OpenStack command-line tool is installed via pipx.
  - [x] Review using pip install and pipx install.
  - [x] Review import statements and os.system (write a program using os.system("ls")).
  - [x] Review how to create a __main__ block.
  - [x] Review how to write a function.
  - [x] Review how to pass command-line arguments to a Python program (using click).
  - [x] Review how to run shell commands from within Python, focusing on os.system() and subprocess.run().
  - [x] Does it take more than 3 hours? Please use Piazza to find out where you may need some more help.
    - [ ] yes
    - [x] no

## Week 3

* [x] Assignment W3.1: VM on Jetstream (Due Sep 17, 2026, 9am)
  * [x] Start a VM on Jetstream and follow the tutorial provided.
  * [ ] Improve the tutorial while creating pull requests in the lecture notes if you see issues.
  * [x] Document your activity with a screenshot of the terminal (800x600).
  * [ ] [VM.MD](https://github.com/cloudmesh-ai-luc/rishi4440/blob/main/assignments/week3/vm.md)


* [x] Assignment W3.2: VM on Chameleon Cloud (Due Sep 17, 2026, 9am)
  * [x] Set your preferred time zone in Chameleon settings.
  * [x] Make sure you have a key in your `.ssh` dir on your laptop and upload the public key to Chameleon.
  * [x] Explore the portal and browse around to develop a plan first.
  * [x] Make a reservation not exceeding 1 hour.
  * [x] Start up a VM using a Chameleon Cloud image for Ubuntu 24.04 using the smallest image size possible.
  * [x] Document your activity with a screenshot of the terminal (800x600).
  * [ ] [VM.MD](https://github.com/cloudmesh-ai-luc/rishi4440/blob/main/assignments/week3/vm.md)


* [ ] Assignment W3.3: OPTIONAL: VM on public cloud (Due Sep 17, 2026, 9am)
  * [ ] Optional: Create a VM on a cloud of your choice (AWS, Azure, Google) using the free tier.
  * [ ] Document with screenshots how you created your account, ensuring sensitive information is blurred out.
  * [ ] [VM.MD](https://github.com/cloudmesh-ai-luc/rishi4440/blob/main/assignments/week3/vm.md)


* [x] Assignment W3.4: Compare (Due Sep 17, 2026, 9am)
  * [x] Compare your experience between starting a VM on your local machine vs using Chameleon Cloud.
  * [x] Put all assignment answers into `<repor>/assignments/week3.md`. [LINK]
  * [x] [VM.MD](https://github.com/cloudmesh-ai-luc/rishi4440/blob/main/assignments/week3/week3.md)
     
* [ ] Assignment W3.5: README.md (Due Sep 17, 2026, 9am)
  * [ ] put your link here  [LINK]
     
 * [x] Assignment W3.6 git from commandline
   * [ ] put the url of a pull request here

## Week 2
  
* [x] Assignment W2.1: Google Account, Piazza Account post cleanup (Due Sep 10, 2026, 9am)
  * [x] Locate your account post in Piazza and add your google account.
  * [x] Correct your Chameleon ID to the registered email.
  * [x] Fix your subject line to `Firstname Lastname (lucid@luc.edu)`.


* [x] Assignment W2.2: GitHub Repository (Due Sep 10, 2026, 9am)
  * [x] Verify that you can write into a file in your assigned GitHub repository.
  * [x] Put something useful into the README such as your first and last name. [LINK]
  * [ ] Upload your public key. [LINK]


* [x] Assignment W2.3: Backup Your Computer (Due Sep 10, 2026, 9am)
  * [x] Write a one‑paragraph explanation (4–6 sentences) on why backing up a computer is important. 
  * [x] List three real‑world consequences of not having a backup.
  * [x] Choose one backup method and outline the setup steps.
  * [x] Create a weekly backup schedule (day, time, what to back up).
  * [x] Research an example from cloud computing where a missing backup strategy led to issues and write a short incident case.
  * [x] Submit to `/assignments/week2/backup.md`. [LINK]


* [x] Assignment W2.4: Local VM (Due Sep 10, 2026, 9am)
  * [x] Windows: Install a terminal on Windows (Git Bash/WSL). [Which OS do you have?
  * [x] Pick a hypervisor (VirtualBox, VMware, Hyper-V, Multipass). [Which?]
  * [x] Create and start a minimal VM (e.g., Ubuntu 22.04).
  * [x] Capture proof of login with a terminal screenshot (≤ 800×600 px) showing your prompt and a command.
  * [x] Write/update the tutorial in `assignments/week1/local-vm.md` and save the screenshot as `assignments/week1/vm-login.png`. [LINK/s]


* [x] Assignment W2.5: Project proposal (Due Sep 10, 2026, 9am)
  * [x] Start working towards a project proposal and fill out administrative fields and text. [LINK]


# Week 1

  * [x] Assignment W1.1: What hardware do you have? (Past Due) [LINK]
  * [x] Fill out the LUC Hardware Questionnaire.


* [x] Assignment W1.2: Lecture review (Past Due
  * [x] Review all sections under LECTURES -> INTRODUCTIONS and post questions on Piazza.


* [x] Assignment W1.3: Look over the assignment sections (Past Due)
  * [x] Review all sections under ASSIGNMENTS (Overview and weekly sections).


* [x] Assignment W1.4: Create class accounts (Past Due)
  * [x] Create an account on access-ci.org.
  * [x] Create an account on chameleoncloud.org.
  * [x] Set up a GitHub account.
  * [x] Post account information to Piazza under the accounts category. [LINK]


* [x] Assignment W1.5: Work ahead: Refresh knowledge about Python and Linux (Past Due)
  * [x] Review optional material in the class documentation.


* [ ] Assignment W1.6: Improve the Web Site (Past Due)
  * [ ] Update errors or notify instructors throughout the semester.

