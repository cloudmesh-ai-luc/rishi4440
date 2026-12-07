# STATUS.md — Cloudmesh-AI / DevOps Class Progress

* GvL: Team acceptance in pgithub missing. RISHI4440 needs to accept.

## Missed Class / Attendance

- **November 29, 2026:** Missing class; professor notified via email.
- I have been making an effort to attend lectures regularly. When I have joined late, I have followed up using the lecture recordings.
- I have not been keeping up with every Piazza post and follow-up. I am reviewing missed updates, identifying outstanding work, and using this file to track my progress.


## Class Catch-Up and Piazza

- [x] Review unread Piazza posts and follow-up discussions.
- [x] Configure Piazza to notify me of both new posts and replies.
- [x] Check the [weekly assignment page](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/lecture/assignments/assignments/) for missed or updated requirements.
- [x] Create `STATUS.md` to track outstanding tasks and weekly progress.
- [ ] Continue updating `STATUS.md` as assignments are completed.

## Development Environment, GitHub, and Bash

- [ ] Keep all class-related repositories in one directory (for example, `~/work`).
- [x] Verify GitHub SSH key authentication and practice cloning repositories using SSH.
- [x] Review Bash / Git Bash commands and be prepared to demonstrate them.
- [x] Launch VS Code from a Bash terminal with `code .`; document any issues and fixes.
- [ ] Record a short demonstration of Git Bash, GitHub SSH keys, and LLM usage in Cline, if not already submitted.
- [ ] Read the `cloudmesh-ai-vm` `README.md`, including Basic Usage, VM Doctor, and Troubleshooting.
- [ ] Read `CONTRIBUTING.md`, especially the Code Formatting section.

## November 12 Assignments — Review / Completion Pending

- [ ] **Assignment 1:** Finish the class catch-up, Piazza, Bash, GitHub, VS Code, and related tasks.
- [ ] **Assignment 2:** Work on [cloudmesh-ai-vm issue #116](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/issues/116) or improve the WSL2 VM implementation.
- [ ] **Assignment 3:** Prepare a Git Bash, GitHub SSH key, and repository organization demonstration.
- [x] Set up and verify access to the Jetstream LLM.
- [ ] Review the three sample academic project reports shown in class.

## cloudmesh-ai-vm — Weekly Contributions

- [ ] Work each week on the three selected VM providers.
- [ ] Use the `dev3` branch as instructed.
- [ ] Run existing smoke tests and add tests as needed.
- [x] Review the codebase with an LLM and prepare an improvement plan.
- [ ] Check existing issues and pull requests before filing new issues.
- [ ] Implement and verify small, meaningful improvements.
- [ ] Submit pull requests when appropriate and permitted by the assignment; coordinate on overlapping work.
- [ ] Review related student pull requests.
- [ ] Document completed work, test results, issues, and pull request URLs in this file.
- [ ] Check LLM-generated changes manually for hallucinations, regressions, or accidental deletions.


* due Thus Nov 19/26: 
    * What concrete progress did you make in your local cloud
       * include urls to pull requests and/or issues
    * What progress have you made in chameleon and/or jetstream
       * include urls to pull requests and/or issues
     * What progress have you made in your public cloud such as aws, azure, gcp
        * include urls to pull requests and/or issues
* due Thus Dec 03: 
    * What concrete progress did you make in your local cloud
       * include urls to pull requests and/or issues
        * include the link to your smoke test results in cloudmesh-ai-vm-results
    * What progress have you made in chameleon and/or jetstream
        * include urls to pull requests and/or issues
        * include the link to your smoke test results in cloudmesh-ai-vm-results
     * What progress have you made in your public cloud such as aws, azure, gcp
        * include urls to pull requests and/or issues
        * include the link to your smoke test results in cloudmesh-ai-vm-results
* due Thus Dec 10: 
    * What concrete progress did you make in your local cloud
       * include urls to pull requests and/or issues
        * include the link to your smoke test results in cloudmesh-ai-vm-results
    * What progress have you made in chameleon and/or jetstream
        * include urls to pull requests and/or issues
        * include the link to your smoke test results in cloudmesh-ai-vm-results
     * What progress have you made in your public cloud such as aws, azure, gcp
        * include urls to pull requests and/or issues
        * include the link to your smoke test results in cloudmesh-ai-vm-results

### Contributions / Pull Requests

- **Progress:** To be updated.
- **Issues:** To be added.
- **Pull requests:** To be added.
- **Smoke-test results:** To be added.

## Chameleon and Configuration Testing

- [ ] Review and run the Chameleon standalone test (`tests/standalone/gregor-kvm-tacc-lease-chi.py`).
- [x] Review the current `python-chi` source code and its differences from published documentation.
- [ ] Check whether authentication requires sourcing `openrc.sh` instead of relying on `~/.config/openstack/clouds.yaml` for the relevant test.
- [ ] Run `test_config.py` and report any issues.
- [ ] Review VM Doctor improvements, including `--cloud=all` and authentication validation.

## Project

### Current Progress

- **Prebuilt e-commerce application:** **PrestaShop**.
- **Local setup:** PrestaShop has been tested in a local Docker environment with its MySQL database.
- **Cloud deployment:** The application has **not yet been tested in a cloud environment**.
- **RAG pipeline:** The remaining RAG components and their integration are **still under development**.

### Project Tasks

- [x] Select PrestaShop as the prebuilt e-commerce application.
- [x] Test PrestaShop locally using Docker and MySQL.
- [ ] Deploy and test the e-commerce application in a cloud environment.
- [ ] Continue building and integrating the RAG pipeline, including retrieval, vector storage, and local AI inference.
- [ ] Work on the frontend and connect it to the required application services.
- [ ] Update `project.md` as an intermediate academic project report, rather than labeling it a proposal.
- [ ] Document the architecture, implementation, tests, and results.
- [ ] Add an acknowledgement section explaining how LLMs were used and to what extent.
- [ ] Create `docs/README.md` with setup and run instructions and integrate it into MkDocs.
- [ ] Prepare screenshots or a short demonstration video as appropriate.
- [ ] Provide a short project progress update each week.

## Additional Review / Self-Study

- [ ] Review the optional [AWS emulator chapter](https://cloudmesh-ai.github.io/cloudmesh-ai-lecture/section/cloud/vm-cloud/aws-emulator-chapter/).
- [ ] Report documentation issues or improvements through the appropriate repository workflow.
- [ ] Ask questions on Piazza when requirements or technical issues are unclear.

## Next Steps

- Continue working on the project, with the goal of **starting frontend development by Thanksgiving week**.
  - Use an LLM to help plan the frontend and create an initial draft over the weekend, ideally before Thanksgiving; review and validate the output rather than relying on generated code without checking it.
- Continue contributing to the `cloudmesh-ai-vm` project and regularly updating `STATUS.md` with completed tasks, tests, issues, pull requests, and outstanding work.

## December 6, 2026 — Jetstream Progress Update

### Completed Work

- [x] Configure Jetstream authentication and SSH access.
- [x] Run Jetstream CLI smoke tests on dev3.
- [x] Run Jetstream provider smoke tests on dev3.
- [x] Investigate and fix provider and test failures.
- [x] Verify temporary VM and SSH key cleanup.
- [x] Submit benchmark results.
- [x] Submit five focused pull requests.
- [x] Prepare LLM-assisted PR analyses.
- [ ] Add supporting screenshots.
- [ ] Address PR review feedback.

### Smoke Test Results

| Test | Result | Runtime |
|---|---|---|
| CLI | 2 passed | 189.13 seconds |
| Provider | 1 passed | 120.95 seconds |

[Submitted benchmark results](https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/tree/main/rishi4440/smoke)

### Pull Requests

- [PR #200](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/200): VM status detection and normalization.
- [PR #201](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/201): Floating IP reassignment.
- [PR #202](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/202): SSH key management.
- [PR #203](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/203): Image lookup and configuration validation.
- [PR #204](https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/204): Provider smoke-test improvements.

[LLM-assisted PR analysis](jetstream-pr-analysis.md)

### Known Limitations

Testing was completed using the combined local fixes
on dev3 and a local YamlDB workaround. Some fixes overlap
with newer changes in dev4. The PRs have been submitted
for review, not confirmed merged.

### Remaining Coursework

- Complete local VM provider smoke testing.
- Complete public cloud provider smoke testing.
- Submit remaining benchmark results and contributions.
- Continue project deployment and documentation.

## December 7, 2026 — Dev4 Jetstream API-2

### Completed

- [x] Configure and test Jetstream API-2 on dev4.
- [x] Integrate actual cloud configuration.
- [x] Improve VM reuse and status timeout.
- [x] Improve SSH key management.
- [x] Fix floating IP reuse, release and reassignment.
- [x] Complete combined smoke tests: 15 passed, 1 skipped.
- [x] Verify test VM, floating IP and keypair cleanup.
- [x] Submit text and JSON benchmark results.
- [x] Submit four dev4 pull requests.
- [x] Complete LLM-assisted PR analysis.

### Pull Requests

- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/207
- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/208
- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/209
- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/210

### Results

- Runtime: 88.38 seconds
- Passed: 15
- Failed: 0
- Skipped: 1
- Benchmarks: https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/commit/a8fb6e2
- [LLM-assisted dev4 PR analysis](jetstream-dev4-pr-analysis.md)

### Pending

- [ ] Capture dev4 PR screenshots.
- [ ] Address PR review feedback.
- [x] Complete CLI-2 testing.


## December 7, 2026 — Dev4 Jetstream CLI-2

### Completed

- [x] Complete CLI2 smoke testing.
- [x] Integrate actual provider configuration.
- [x] Improve VM reuse and startup failure reporting.
- [x] Implement temporary SSH key management.
- [x] Fix SSH configuration command and test validation.
- [x] Fix lifecycle operation timing issues.
- [x] Verify VM, floating IP and temporary key cleanup.
- [x] Submit text and JSON benchmark results.
- [x] Submit five focused dev4 pull requests.
- [x] Complete LLM-assisted PR analysis.

### Results

- Passed: 10
- Failed: 0
- Skipped: 0
- Runtime: 204.41 seconds
- Benchmark: https://github.com/cloudmesh-ai/cloudmesh-ai-vm-results/commit/e050af7

### Pull Requests

- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/211
- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/212
- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/213
- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/214
- https://github.com/cloudmesh-ai/cloudmesh-ai-vm/pull/215

[LLM-assisted CLI2 PR analysis](jetstream-cli2-pr-analysis.md)

### Overall Jetstream Progress

| Suite | Passed | Skipped | PRs |
|---|---:|---:|---:|
| Dev3 CLI and provider | 3 | 0 | 5 |
| Dev4 API2 | 15 | 1 | 4 |
| Dev4 CLI2 | 10 | 0 | 5 |
| Total | 28 | 1 | 14 |

### Remaining Work

- [ ] Add supporting PR screenshots.
- [ ] Address PR review feedback.
- [ ] Complete local VM provider smoke testing.
- [ ] Complete public cloud provider smoke testing.
- [ ] Complete project deployment and documentation.

### Limitations

CLI2 changes were tested together on Jetstream.
Individual PRs and other providers have not been
independently smoke tested. PR integration remains
subject to maintainer review.
