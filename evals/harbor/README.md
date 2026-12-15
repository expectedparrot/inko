# Inko agent workflow evaluations

These Harbor tasks test a coding agent operating the real Inko CLI from a fresh Docker
environment. They are not additional Python unit tests. Start with Claude Code; the tasks
also support Codex and other Harbor agents that can continue multi-step conversations.

| Task | User interaction | Checks |
| --- | --- | --- |
| create | Draft, then approval and deployment | Native survey, marked draft, requested pages, final PDF, owner alert, upload-to-agent handoff |
| process | Process an uploaded scan, then request it again | Image extraction, answer, HTML/PDF/Markdown/FileTree, provenance, cached extraction |
| clarify | Ambiguous Friedberg request, then the user's clarification | Question before answering; Hesse carried into the saved response |
| recover | Resume an interrupted deployment with email unavailable | One endpoint, usable final PDF, honest email warning |

The clarification uses two scripted user turns and the same agent session. The answer turn
arrives even if the agent did not ask; the first verifier separately checks that it asked and
did not prematurely answer. No second LLM is needed to simulate the owner.

## Build and run

Install Docker and Python 3.12+, then from the Inko checkout:

```sh
uv venv .venv-harbor
uv pip install --python .venv-harbor/bin/python -r evals/harbor/requirements.txt
python evals/harbor/prepare.py --output /tmp/inko-harbor-tasks
.venv-harbor/bin/harbor run -p /tmp/inko-harbor-tasks/create -a oracle -n 1 -o /tmp/inko-harbor-results
```

Use a new output directory each time. The builder copies only package source, metadata,
README, and agent instructions—never notebooks, uploads, `.env`, GitHub tokens, or host
configuration. Its manifest records the Inko revision and source hash. Docker caches the
dependency layer; each task starts with fresh state. Installed dependency versions are saved
with the trial artifacts. The EDSL source revision is pinned by Inko's package dependency;
other transitive dependencies and the base image are not yet fully locked.

The `oracle` is a reference solution to check the harness. Run `-a nop` as a negative control:
it must fail. Neither is evidence that a coding agent succeeds.

For the actual agent, supply credentials through Harbor's supported environment/auth settings,
then run the suite:

```sh
.venv-harbor/bin/harbor run -p /tmp/inko-harbor-tasks -a claude-code -m sonnet -n 1 --ak max_turns=35 --ak max_budget_usd=5 -o /tmp/inko-harbor-results
python evals/harbor/summarize.py /tmp/inko-harbor-results/JOB_NAME
```

The `sonnet` alias uses Claude Code's current Sonnet selection; pin a full model ID and agent
version for longitudinal comparisons. Replace the agent and model for Codex. Add `-i process`
to select one task, or point `-p` directly at that task directory.
Do not bake credentials into the Dockerfile or task config. Claude Code requires a compatible
Anthropic API key or `CLAUDE_CODE_OAUTH_TOKEN`; a host CLI login alone is not copied into Docker.
Use `claude setup-token` if you want a subscription token. If using OAuth, set
`CLAUDE_FORCE_OAUTH=true` as well. An expired access token is an authentication failure,
not a failed agent task; refresh it through Claude Code before rerunning. Keep result directories private.

## What is real and what is controlled

By default, notebook creation, PDFs, QR recognition, upload archiving, response recording,
rendering, caching and FileTree export use production Inko code. An evaluation-only CLI wrapper
replaces EP API methods with a persistent fixture and records calls. It never deploys a real
survey or sends email. The recovery fixture interrupts setup once, after allocating an endpoint.
Owner email access is denied there; the creation task allows it.

Default vision responses are deterministic fixtures. These runs measure whether the agent
uses the workflow correctly, **not** whether a vision model reads handwriting correctly.
The scan is a rasterized synthetic page with text and boxes; it is not a handwriting benchmark.

For an actual vision run, prepare a separate task directory with `--vision live`, then use the process task with agent environment variables
`INKO_EVAL_VISION=live`, `INKO_VISION_MODEL=<available EDSL vision model>`, and
`EXPECTED_PARROT_API_KEY`. This preserves the real `inko.writing.ask` EDSL job and sends the
synthetic crop to EP for private inference. EP upload APIs remain fixtures. Real vision runs
incur model costs. The recorded `vision` events distinguish live calls from fixture responses.
The verifier requires a completed call in the chosen mode; silently switching a live task to
fixture responses cannot pass. Failed attempts are recorded separately from completed calls.
Run with `--extract-only` followed by the agent's response workflow to test caching consistently.

A separate live EP account integration test is still needed to establish real deployment,
upload, and email delivery. Fixture success does not establish those behaviors.

Supply the EP key as a Harbor agent environment setting using a host-variable reference,
not a literal credential in a checked-in config:

```sh
python evals/harbor/prepare.py --vision live --output /tmp/inko-harbor-live
.venv-harbor/bin/harbor run -p /tmp/inko-harbor-live/process -a claude-code -m sonnet -n 1 --ae INKO_EVAL_VISION=live --ae INKO_VISION_MODEL=YOUR_VISION_MODEL --ae 'EXPECTED_PARROT_API_KEY=${EXPECTED_PARROT_API_KEY}' -o /tmp/inko-harbor-results
```

Use a model from `ep models --vision`. The production agent guide explains provider extras
if a clean installation needs them; installing a provider is allowed, editing Inko is not.

## Read the results

The [first Claude Code results](results/2026-12-15.md) include workflow and real-vision runs,
reference/no-op controls, and the footer issue found during evaluation.

Harbor saves the agent transcript, artifacts, errors, and each step's `checks.json` and reward.
A step receives 1 only when every required check passes; otherwise 0. Multi-step scores are
means, so inspect individual checks rather than interpreting a partial score as success.
The verifier is not placed in the image while the agent works, and it checks that installed
Inko and fixture implementation files were not modified. This is a cooperative regression
suite, not a hardened adversarial benchmark: the container agent can inspect fixture state.

Automated checks cover existence, structure, state, and limited content. Review the saved
PDF/HTML and transcript for layout quality, faithful explanations, useful clarification, and
unnecessary user work. Simple text checks are not a substitute for that review. Compare several
trials per model before treating a difference as reliable; record model and agent versions.

Harbor references: [task format](https://docs.harborframework.com/tasks/overview),
[multi-step tasks](https://docs.harborframework.com/tasks/multi-step), and
[agent authentication](https://docs.harborframework.com/agents/agent-auth-resolution).
