<div align="center">

# Awesome LLM Observability [![Awesome](https://awesome.re/badge.svg)](https://awesome.re)

**A current, hand-checked list of 130+ LLM observability tools, plus 26 [agent skills](#-skills-batteries-included) you install in one command.**

Star counts come from the GitHub API. The skills get validated in CI. More on both further down.

[![26 Agent Skills](https://img.shields.io/badge/🧰_Agent_Skills-26-1f6feb)](#-skills-batteries-included)
[![Install](https://img.shields.io/badge/install-1_command-brightgreen)](#-skills-batteries-included)
[![tests](https://github.com/ContextJet-ai/awesome-llm-observability/actions/workflows/tests.yml/badge.svg)](https://github.com/ContextJet-ai/awesome-llm-observability/actions/workflows/tests.yml)
[![skills validated](https://github.com/ContextJet-ai/awesome-llm-observability/actions/workflows/skill-validation.yml/badge.svg)](https://github.com/ContextJet-ai/awesome-llm-observability/actions/workflows/skill-validation.yml)
[![Awesome](https://img.shields.io/badge/Awesome-list-blueviolet)](https://awesome.re)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![License: CC0](https://img.shields.io/badge/License-CC0_1.0-lightgrey.svg)](LICENSE)
[![By ContextJet.ai](https://img.shields.io/badge/by-ContextJet.ai-1f6feb)](https://www.contextjetai.com)

</div>

The tooling for watching LLM apps in production is a fast-moving mess of overlapping projects, and every list I found had stars from 2023 on it. So I kept my own, verified the entries, and wired up a job to keep the numbers honest. Use it to find the right tool without re-researching the whole space.

**Legend:** 🟢 open-source · 🔵 open-core / hybrid · 🟠 commercial (public repo is an SDK/client only - low star counts don't reflect the product). Star counts are pulled from the GitHub API by [tools/refresh_stars.py](tools/refresh_stars.py), which also flags archived repos and ones with no commit in six months.

## Contents

- [What is LLM Observability?](#what-is-llm-observability)
- [🧰 Skills (Batteries Included)](#-skills-batteries-included)
- [Platform Comparison (At a Glance)](#platform-comparison-at-a-glance)
- [Tracing & Observability Platforms](#tracing--observability-platforms)
- [Coding-Agent Telemetry](#coding-agent-telemetry)
- [Evaluation Frameworks](#evaluation-frameworks)
- [MCP Server Testing](#mcp-server-testing)
- [Prompt Management & Experimentation](#prompt-management--experimentation)
- [LLM Gateways & Proxies](#llm-gateways--proxies)
- [Instrumentation & Standards](#instrumentation--standards-opentelemetry-genai)
- [Guardrails & Safety Monitoring](#guardrails--safety-monitoring)
- [Agent Harness & Context](#agent-harness--context)
- [Self-Hosted / Open-Source First](#self-hosted--open-source-first)
- [Research & Benchmarks](#research--benchmarks)
- [Learning Resources](#learning-resources)
- [Guides & Tools (Original)](#guides--tools-original)
- [How to Choose](#how-to-choose)
- [Contributing](#contributing)

## What is LLM Observability?

Regular observability assumes your system is deterministic. LLM apps aren't. They make things up, drift as inputs change, quietly burn tokens, and fail without ever throwing an error. So you end up watching different things:

- tracing: every step of a run, with tokens, latency, and cost per span
- evals: whether the output is actually any good, both offline and on live traffic
- monitoring: alerts when quality, cost, latency, or error rate move
- prompt and dataset management: version your prompts, and pull real production cases back into your tests

People call this LLMOps observability, AI observability, or just LLM monitoring. Same idea.

## 🧰 Skills (Batteries Included)

Most lists stop at links. This one also ships 26 [agent skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), the `SKILL.md` kind, so your coding agent knows how to actually do this stuff instead of just knowing where the tools live. They fire on plain requests like "add tracing" or "reduce my LLM bill".

A handful (marked ⚙️) are backed by real Python with unit tests that run in CI. The rest ship trigger cases and get checked by [skillvitals](https://github.com/ContextJet-ai/skillvitals), a small tool I built to measure whether a skill actually fires when it should. A free heuristic runs on every push as a regression gate.

Graded on a cheap model (llama-3.1-8b via NVIDIA NIM), the 26 skills average a trigger F1 of 0.99 (98.7% recall, 0% false-fire), and that holds even against adjacent negatives, prompts about a *different* LLM task the skill should refuse to fire on. It's not a clean sweep though. `choose-observability-stack` came in at 0.80 because the model kept confusing a "compare Langfuse vs Phoenix" prompt with the model-comparison skill. That's exactly the kind of overlap this is meant to catch. Run it yourself:

```bash
skillvitals trigger skills/reduce-llm-cost/SKILL.md \
  --cases validation/cases/reduce-llm-cost.yaml \
  --model meta/llama-3.1-8b-instruct --base-url https://integrate.api.nvidia.com/v1
```

### Install (about 10 seconds)

**As a Claude Code plugin (easiest):**
```
/plugin marketplace add ContextJet-ai/awesome-llm-observability
/plugin install llm-observability@contextjet
```

**Or copy the skills into any agent's skills folder:**
```bash
npx degit ContextJet-ai/awesome-llm-observability/skills ~/.claude/skills
```

**Or clone and run the installer:**
```bash
git clone https://github.com/ContextJet-ai/awesome-llm-observability
./awesome-llm-observability/install.sh          # installs into ~/.claude/skills
```

### The skills

| Skill | Use it to… |
|---|---|
| [`instrument-llm-observability`](skills/instrument-llm-observability/SKILL.md) | Add production tracing (OpenTelemetry GenAI or a platform SDK) to an LLM/agent app. |
| ⚙️ [`validate-genai-spans`](skills/validate-genai-spans/SKILL.md) | Lint your spans against the OTel GenAI spec so cost/latency dashboards aren't full of holes. |
| [`add-llm-evals`](skills/add-llm-evals/SKILL.md) | Add an offline (CI) + online (LLM-as-a-judge) evaluation suite, with calibration. |
| [`eval-driven-development`](skills/eval-driven-development/SKILL.md) | Improve a prompt/agent the reliable way: write evals first, iterate against them (TDD for LLMs). |
| [`build-eval-dataset`](skills/build-eval-dataset/SKILL.md) | Build an eval set that actually reflects production (the part everyone underestimates). |
| [`optimize-prompts`](skills/optimize-prompts/SKILL.md) | Improve a prompt systematically against an eval set (few-shot selection, DSPy/APE), not by feel. |
| [`debug-agent-from-traces`](skills/debug-agent-from-traces/SKILL.md) | Diagnose *why* an agent gave a wrong / empty / slow / expensive result, from its trace. |
| [`trace-based-testing`](skills/trace-based-testing/SKILL.md) | Turn real production traces into a regression suite so bugs never come back. |
| [`collect-user-feedback`](skills/collect-user-feedback/SKILL.md) | Capture thumbs/edits/implicit signals, attach to traces, feed back into evals. |
| [`annotate-traces-for-review`](skills/annotate-traces-for-review/SKILL.md) | Human review + error analysis of traces to build golden data and calibrate judges. |
| [`reduce-llm-cost`](skills/reduce-llm-cost/SKILL.md) | Cut your LLM bill using observability data (find the expensive spans first). |
| ⚙️ [`estimate-llm-cost`](skills/estimate-llm-cost/SKILL.md) | Price a call, project a monthly bill, and compare models with a real calculator. |
| [`add-llm-fallbacks`](skills/add-llm-fallbacks/SKILL.md) | Make LLM calls resilient: timeouts, backoff, provider fallback, all observed. |
| [`monitor-rag-quality`](skills/monitor-rag-quality/SKILL.md) | Measure + fix RAG quality, telling retrieval bugs from generation bugs. |
| [`detect-hallucinations`](skills/detect-hallucinations/SKILL.md) | Detect when the model is making things up (self-consistency, semantic entropy, faithfulness). |
| ⚙️ [`check-answer-consistency`](skills/check-answer-consistency/SKILL.md) | Cheap reference-free hallucination signal: sample N times, score the agreement. |
| [`trace-multi-agent-system`](skills/trace-multi-agent-system/SKILL.md) | Add observability to a multi-agent / agentic system (who did what, handoffs, loops). |
| [`measure-agent-task-success`](skills/measure-agent-task-success/SKILL.md) | Measure whether an agent actually completed the task end to end, not just per-call quality. |
| [`set-up-drift-alerts`](skills/set-up-drift-alerts/SKILL.md) | Catch quality / cost / latency / input drift in production before your users do. |
| [`set-up-ab-testing`](skills/set-up-ab-testing/SKILL.md) | Test a prompt/model change on real traffic (canary/A-B) before rolling it out to everyone. |
| [`add-llm-guardrails`](skills/add-llm-guardrails/SKILL.md) | Add input/output guardrails (injection, PII, schema, safety) and observe them. |
| [`red-team-llm-app`](skills/red-team-llm-app/SKILL.md) | Adversarially test for prompt injection, jailbreaks & tool misuse (OWASP LLM Top 10). |
| [`compare-llm-models`](skills/compare-llm-models/SKILL.md) | Pick or switch the model on evidence (your eval set), not leaderboards or hype. |
| [`redact-pii-for-tracing`](skills/redact-pii-for-tracing/SKILL.md) | Add **compliant** tracing for finance/regulated apps without leaking PII. |
| ⚙️ [`scrub-pii-from-text`](skills/scrub-pii-from-text/SKILL.md) | Mask emails/cards/SSNs/IBANs before they hit the backend (Luhn-checked). |
| [`choose-observability-stack`](skills/choose-observability-stack/SKILL.md) | Recommend the right tool/stack for given constraints (self-hosting, budget, compliance). |

**Also original in this repo:**
- 📖 Guide - [**LLM Observability for Finance & Regulated Industries**](guides/llm-observability-for-finance.md)
- 🛠️ Tool - [**`genai_trace.py`**](tools/genai_trace.py): a minimal, vendor-neutral OpenTelemetry GenAI tracer (current attribute names: `gen_ai.provider.name`, `gen_ai.input.messages`) with a built-in PII-redaction hook (no-op if OTel isn't installed).

→ Browse [`skills/`](skills/), [`guides/`](guides/), [`tools/`](tools/). Contributions welcome.

## Platform Comparison (At a Glance)

The question everyone asks first is _"Langfuse or Phoenix or LangSmith or Opik or Helicone?"_ Pick by the constraints you can't bend (self-hosting, license), then worry about features. Double-check specifics against the docs, this table moves.

| Platform | Self-host | License | Tracing | Evals | Prompt Mgmt | OTel-native |
|---|:--:|---|:--:|:--:|:--:|:--:|
| [Langfuse](https://github.com/langfuse/langfuse) | ✅ | MIT | ✅ | ✅ | ✅ | ✅ |
| [Arize Phoenix](https://github.com/Arize-ai/phoenix) | ✅ | Elastic v2 | ✅ | ✅ | ✅ | ✅ |
| [Comet Opik](https://github.com/comet-ml/opik) | ✅ | Apache-2.0 | ✅ | ✅ | ✅ | ✅ |
| [LangSmith](https://github.com/langchain-ai/langsmith-python) | ➖ SaaS | Commercial | ✅ | ✅ | ✅ | ✅ |
| [Helicone](https://github.com/Helicone/helicone) | ✅ | Apache-2.0 | ✅ | ✅ | ✅ | ➖ |
| [Latitude](https://github.com/latitude-dev/latitude-llm) | ✅ | MIT | ✅ | ✅ | ✅ | ✅ |
| [Laminar](https://github.com/lmnr-ai/lmnr) | ✅ | Apache-2.0 | ✅ | ✅ | ➖ | ✅ |
| [MLflow](https://github.com/mlflow/mlflow) | ✅ | Apache-2.0 | ✅ | ✅ | ➖ | ✅ |
| [OpenLIT](https://github.com/openlit/openlit) | ✅ | Apache-2.0 | ✅ | ✅ | ➖ | ✅ |

✅ first-class · ➖ limited/not the focus. OTel-native means the backend ingests OTLP directly (Opik, LangSmith and Latitude all added OTLP endpoints; checked October 2026). Need help deciding? Use the [`choose-observability-stack`](skills/choose-observability-stack/SKILL.md) skill.

## Tracing & Observability Platforms

End-to-end tracing + dashboards for LLM/RAG/agent apps.

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🔵 [Langfuse](https://github.com/langfuse/langfuse) | 39.1k | MIT (open-core) | AI engineering platform: tracing, evals, prompt mgmt, playground. The most widely adopted OSS LLM-obs platform. |
| 🔵 [PostHog](https://github.com/PostHog/posthog) | 41.8k | MIT (open-core) | LLM analytics inside the product-analytics platform: traces, generations, cost and latency tied to the user and session that produced them; self-hostable. |
| 🔵 [SigNoz](https://github.com/SigNoz/signoz) | 32.9k | MIT (open-core) | OpenTelemetry-native APM that accepts GenAI spans from any OTel instrumentation; logs, metrics and traces in one backend, ClickHouse underneath. |
| 🟢 [MLflow](https://github.com/mlflow/mlflow) | 30.7k | Apache-2.0 | The ML platform, now with first-class LLM/agent **tracing & evaluation**. |
| 🟢 [Comet Opik](https://github.com/comet-ml/opik) | 23.7k | Apache-2.0 | Trace, evaluate & monitor LLM/RAG/agent apps; automated prompt optimization. |
| 🔵 [OpenObserve](https://github.com/openobserve/openobserve) | 23.5k | AGPL-3.0 (open-core) | Single-binary backend for logs, metrics and traces, with an LLM observability view built on its OpenTelemetry trace ingest; stores data in object storage. |
| 🟢 [Microsoft PromptFlow](https://github.com/microsoft/promptflow) | 11.3k | MIT | Build, test, deploy & monitor LLM apps end-to-end. |
| 🟢 [Arize Phoenix](https://github.com/Arize-ai/phoenix) | 12.8k | Elastic v2 | OpenTelemetry-native AI observability & evaluation; runs locally or self-hosted. |
| 🟢 [Helicone](https://github.com/Helicone/helicone) | 6.3k | Apache-2.0 | One-line **proxy** observability - change the base URL, log every request/cost/error. |
| 🟢 [Coze Loop](https://github.com/coze-dev/coze-loop) | 5.8k | Apache-2.0 | Agent development and ops platform from ByteDance's Coze team: prompt debugging, evaluation sets, trace observation and monitoring. |
| 🟢 [Latitude](https://github.com/latitude-dev/latitude-llm) | 4.8k | MIT | Open-source LLM monitoring + prompt-engineering platform. |
| 🟢 [Laminar](https://github.com/lmnr-ai/lmnr) | 3.6k | Apache-2.0 | Open-source observability + evals, purpose-built for AI agents. |
| 🟢 [LangWatch](https://github.com/langwatch/langwatch) | 5.1k | Apache-2.0 | Evals + agent testing + observability platform. |
| 🟢 [OpenLIT](https://github.com/openlit/openlit) | 3.2k | Apache-2.0 | OTel-native LLM observability with GPU monitoring, guardrails & evals. |
| 🟢 [Future AGI](https://github.com/future-agi/future-agi) | 7.4k | Apache-2.0 | One platform for OTel-based tracing, evals, guardrails and an OpenAI-compatible gateway (the team behind traceAI). |
| 🔵 [TraceRoot](https://github.com/traceroot-ai/traceroot) | 1.7k | Apache-2.0 (ee/ dirs excluded) | Agent tracing platform that pairs OpenTelemetry traces and logs with an AI assistant for root-causing failed runs. |
| 🟢 [W&B Weave](https://github.com/wandb/weave) | 1.2k | Apache-2.0 | Weights & Biases toolkit for tracing/eval of LLM apps (SaaS backend). |
| 🟠 [LangSmith](https://github.com/langchain-ai/langsmith-python) | SDK | MIT (SDK) | Tracing/eval platform from LangChain; SDK is OSS, backend commercial. The Python and JS SDKs moved to separate repos in Oct 2026. |
| 🟠 [Datadog LLM Observability](https://github.com/DataDog/dd-trace-py) | 655 (tracer) | BSD-3 | LLM Observability product on top of Datadog APM. |
| 🟠 [New Relic AI Monitoring](https://github.com/newrelic/newrelic-python-agent) | 222 (agent) | Apache-2.0 | AI monitoring integrated into New Relic's agent. |
| 🟠 [Azure Monitor / App Insights](https://learn.microsoft.com/azure/azure-monitor/app/opentelemetry-enable) | SDK | MIT (SDK) | OpenTelemetry-native APM with GenAI + agent-trace visualization; the observability backend under Azure AI Foundry. |
| 🟠 [Lunary](https://lunary.ai) | - | commercial | Analytics, monitoring & evals for GenAI apps; the Python SDK repo was archived in 2025, the hosted product continues. |
| 🟠 [HoneyHive](https://honeyhive.ai) | - | commercial | Evaluation & observability platform (no primary OSS repo). |
| 🟢 [Pydantic Logfire](https://github.com/pydantic/logfire) | 4.6k | MIT | OpenTelemetry-based observability for LLM and agent apps, from the Pydantic team. |
| 🟠 [telemetry.dev](https://telemetry.dev) | - | commercial | OpenTelemetry-native tracing for LLM/agent apps: per-span tokens, cost, latency and errors; TypeScript SDKs or any OTLP exporter (no primary OSS repo). |
| 🟢 [AgentSight](https://github.com/eunomia-bpf/agentsight) | 846 | MIT | eBPF-based tracing at the system boundary: captures TLS-decrypted LLM traffic and the process/file activity it triggers, with no changes to the agent's code. |
| 🟢 [Overmind](https://github.com/overmind-core/overmind) | 831 | AGPL-3.0 (MIT SDK) | OpenTelemetry-native tracing and evals, where the same traces become datasets for fine-tuning and serving small open-weight models. |
| 🟠 [The Context Company](https://github.com/The-Context-Company/observatory) | 123 (SDK) | MIT (SDK) | Agent observability and customer analytics: recurring patterns and account-level insights from production conversations and traces; SDK is OSS, platform commercial. |
| 🟢 [TraceMetis](https://github.com/Tencent/TraceMetis) | 78 | MIT | Reconstructs a means-end goal hierarchy and evidence cards from unmodified coding-agent session logs; local workbench and offline HTML reports. |
| 🟠 [Apica AI & LLM Observability](https://www.apica.io/ai-llm-observability/) | - | commercial | OpenTelemetry-native AI agent and LLM observability; token cost attribution, multi-agent trace visualization, and telemetry pipeline governance. |
| 🟠 [Flowlines](https://flowlines.ai/) | - | commercial | Behavioral observability for production AI agents; analyzes traces for drift, repeated failures, context loss, and claim/tool-result mismatches. |
| 🟠 [Infere](https://infere.com) | - | commercial | OpenAI-compatible gateway plus LLMOps control plane: capability-based model routing, multi-provider fallback, Git-backed prompt repositories, evaluation with regression gates, and per-request traces (no primary OSS repo). |
| 🟠 [Rius](https://docs.glassflow.ai/rius) | - | commercial | Hosted OpenTelemetry-native agent tracing from GlassFlow: LLM calls, tool calls and agent steps with cost per call rolled up per trace, agent and end user; alerts on recurring errors, swallowed errors and tool loops; Claude Code, Codex and Cursor session tracing. Python/TypeScript SDKs or plain OTLP (OpenLLMetry and OpenInference spans are normalized). |
| 🟠 [Agnost AI](https://docs.agnost.ai) | - | commercial (MIT SDKs) | Production agent monitoring: an LLM judges each finished conversation against rules written in plain English, classifies user intent and sentiment, alerts on Slack or email, and can open a pull request for a recurring failure; ingests OpenTelemetry. |
| 🟠 [Noveum](https://github.com/Noveum/noveum-trace) | 15 (SDK) | Apache-2.0 (SDK) | Tracing and evaluation for production voice and chat agents; the Python SDK (LangChain, LangGraph, CrewAI, LiveKit and Pipecat integrations) is OSS, platform commercial. |
| 🟠 [Zespan](https://docs.zespan.com) | - | commercial (Apache-2.0 SDKs) | Shows when an AI agent gets it wrong even though nothing crashed (a wrong answer, a promise it did not keep, a tool that quietly failed), with the step, the likely cause and what to change. Also includes evaluations, guardrails and prompt management. Covers chat, voice and tool-using agents through TypeScript and Python SDKs or OpenTelemetry. |

## Coding-Agent Telemetry

What a coding agent did on your machine and what it cost. Most of these read the session logs the agent already writes; a few capture its API traffic or receive its OpenTelemetry export. Claude Code can send that export itself: set `CLAUDE_CODE_ENABLE_TELEMETRY=1` and an OTLP exporter ([docs](https://code.claude.com/docs/en/monitoring-usage)), and any OTel backend above can receive it.

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [ccusage](https://github.com/ccusage/ccusage) | 20.1k | MIT | CLI that reads the local logs of Claude Code, Codex, Gemini CLI, Copilot CLI and other coding agents and reports tokens and cost by day, week, month or session. |
| 🟢 [CodeBurn](https://github.com/getagentseal/codeburn) | 12.2k | MIT | Reads coding-agent session files on disk and breaks tokens and cost down by tool, model, project and task, in a terminal or desktop app. |
| 🟢 [Claude Code Usage Monitor](https://github.com/Maciek-roboblog/Claude-Code-Usage-Monitor) | 8.8k | MIT | Real-time terminal monitor for Claude Code token use, with predictions and warnings as you approach a limit. |
| 🟢 [agentsview](https://github.com/kenn-io/agentsview) | 6.8k | MIT | Syncs the sessions your coding agents record into a local SQLite archive, with full-text search and per-session and per-model cost. |
| 🟢 [cost-xray](https://github.com/tigerless-labs/cost-xray) | 4.3k | MIT | Captures the API traffic of Claude Code and Codex locally and attributes tokens and cost to the parts of each request: system prompt, tool schemas, MCP servers, tool results and cache. |
| 🟢 [claude-devtools](https://github.com/matt1398/claude-devtools) | 4.1k | MIT | Visual viewer for Claude Code session logs: tool calls, subagents, token use and what is filling the context window. |
| 🟢 [OrcaReplay](https://github.com/Continuum-AI-Corp/OrcaReplay) | 1.3k | Apache-2.0 | Records a coding-agent run below the harness and replays it offline from the recorded bytes with no model called; a run can be forked at any step onto a different model. |
| 🔵 [ClawMetry](https://github.com/vivekchand/clawmetry) | 445 | MIT (open-core) | Reads coding-agent session logs from disk rather than proxying calls; sessions, tool calls, tokens and cost for Claude Code, Codex, Cursor, Aider and others. |
| 🟢 [usage](https://github.com/aqua5230/usage) | 406 | AGPL-3.0 | Reads the local logs of Claude Code, Codex and other coding agents and shows quota limits, reset times, tokens and cost in the macOS menu bar, Windows tray, terminal or an HTML report. |
| 🟢 [AI Observer](https://github.com/tobilg/ai-observer) | 314 | MIT | Single-binary OpenTelemetry backend and dashboard for the telemetry that Claude Code, Codex, Gemini CLI, Copilot and OpenCode send: tokens, cost, latency and errors. |
| 🟢 [LoongSuite Pilot](https://github.com/alibaba/loongsuite-pilot) | 298 | Apache-2.0 | Local collector from Alibaba that hooks into coding agents (Claude Code, Codex, Cursor and others) and normalizes sessions, tool calls and token use into one GenAI event schema, exported as files, HTTP or traces. |
| 🟠 [Caprock Teams](https://caprock.dev/teams/install/) | - | commercial | Traces what each developer's coding agents did and what each pull request cost, across Claude Code, Codex and OpenCode sessions on every developer's machine; runs on a server the company operates. |

## Evaluation Frameworks

Test and score LLM/agent output. One thing to sort out before you pick a tool: are you doing **offline/batch** evals (run over a dataset in CI to optimize a prompt) or **inline** evals (score a response live, to gate or block it before it reaches the user)? They're pretty different jobs. Most of the frameworks below are built for the offline case. Live gating usually lands in the [guardrails](#guardrails--safety-monitoring) tools or a platform's online-scoring feature.

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [promptfoo](https://github.com/promptfoo/promptfoo) | 29.0k | MIT | Test/eval prompts, agents & RAG; red-teaming and CI/CD. |
| 🟢 [DeepEval](https://github.com/confident-ai/deepeval) | 20.5k | Apache-2.0 | "Pytest for LLMs" - 40+ metrics for LLM output evaluation. |
| 🟢 [Ragas](https://github.com/vibrantlabsai/ragas) | 16.7k | Apache-2.0 | Evaluation toolkit for LLM/RAG applications. |
| 🟢 [LM Evaluation Harness](https://github.com/EleutherAI/lm-evaluation-harness) | 14.8k | MIT | Few-shot benchmark evaluation of language models (EleutherAI). |
| 🟢 [Evidently](https://github.com/evidentlyai/evidently) | 8.2k | Apache-2.0 | ML + LLM observability/eval with 100+ metrics. |
| 🟢 [OpenCompass](https://github.com/open-compass/opencompass) | 7.7k | Apache-2.0 | Benchmark evaluation platform that runs open-weight and API models across a large set of public datasets, with rule-based and model-judged scoring. |
| 🟢 [Harbor](https://github.com/harbor-framework/harbor) | 8.5k | Apache-2.0 | Framework from the Terminal-Bench authors for running agents such as Claude Code, Codex CLI and OpenHands against benchmarks in sandboxed environments, many in parallel. |
| 🟢 [Giskard](https://github.com/Giskard-AI/giskard-oss) | 6.0k | Apache-2.0 | Open-source eval & testing for LLM agents. |
| 🔵 [Kiln](https://github.com/Kiln-AI/Kiln) | 5.4k | MIT (libs) / EULA (app) | Desktop app and Python library for evals, synthetic data, dataset management and fine-tuning; the libraries are MIT, the desktop app is free under a EULA. |
| 🟢 [SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator) | 5.2k | Apache-2.0 | Checks agent skills and plugins (quality gates, security scan, harness compatibility) and measures a skill's effect by comparing agent runs with and without it; ships CI templates (NVIDIA). |
| 🟢 [TruLens](https://github.com/truera/trulens) | 3.7k | MIT | Evaluation & tracking for LLM experiments and agents. |
| 🟢 [Inspect](https://github.com/UKGovernmentBEIS/inspect_ai) | 3.7k | MIT | LLM evaluation framework from the UK AI Safety Institute. |
| 🟢 [DeepTeam](https://github.com/confident-ai/deepteam) | 3.2k | Apache-2.0 | Red-teaming framework for LLMs & agents (by the DeepEval team). |
| 🟢 [EvalScope](https://github.com/modelscope/evalscope) | 3.9k | Apache-2.0 | Benchmark and custom evaluation for LLM, VLM and embedding models with a built-in stress-test mode for serving endpoints (ModelScope). |
| 🟢 [lighteval](https://github.com/huggingface/lighteval) | 2.6k | MIT | Hugging Face's evaluation toolkit: runs standard and custom benchmarks across transformers, vLLM and API backends. |
| 🟢 [openbench](https://github.com/groq/openbench) | 834 | MIT | Provider-agnostic harness from Groq for running standard LLM benchmarks against any model API. |
| 🟢 [OpenEvals](https://github.com/langchain-ai/openevals) | 1.3k | MIT | Ready-made evaluators for LLM apps. |
| 🟢 [UQLM](https://github.com/cvs-health/uqlm) | 1.2k | Apache-2.0 | Hallucination detection by uncertainty quantification: consistency, token-probability and judge-based scorers that return a confidence per response (CVS Health). |
| 🟢 [AutoEvals](https://github.com/braintrustdata/autoevals) | 1.1k | MIT | Library of model-graded and heuristic scorers (factuality, JSON validity, embedding similarity) usable without the Braintrust platform. |
| 🟢 [AgentEvals](https://github.com/langchain-ai/agentevals) | 780 | MIT | Evaluators for agent trajectories: did the agent take the expected tool-call path, with strict or LLM-judged matching. |
| 🟢 [Scenario](https://github.com/langwatch/scenario) | 1.1k | Apache-2.0 | Simulation-based agent testing: a simulated user drives multi-turn conversations against your agent in pytest/vitest, with judge-scored outcomes. |
| 🟠 [Braintrust](https://github.com/braintrustdata/braintrust-sdk-python) | SDK | Apache-2.0 | Tracing + prompt-centric evals; SDK OSS, platform commercial. |
| 🟠 [Azure AI Evaluation (Foundry)](https://github.com/Azure/azure-sdk-for-python/tree/main/sdk/evaluation/azure-ai-evaluation) | SDK | MIT | Microsoft Foundry's evaluation SDK: built-in quality + safety/risk evaluators; runs locally or in Foundry. |
| 🟢 [ClawBench](https://github.com/TIGER-AI-Lab/ClawBench) | 1.5k | Apache-2.0 | Live-web benchmark for browser and computer-use agents: isolated runs, request interception and replayable execution traces. |
| 🔵 [agent-qa](https://github.com/vostride/agent-qa) | 848 | FSL-1.1-ALv2 | Natural-language web and mobile regression testing with persistent memory and self-healing execution. |
| 🟢 [continuous-eval](https://github.com/relari-ai/continuous-eval) | 521 | Apache-2.0 | Data-driven, modular evaluation for LLM/RAG pipelines. |
| 🟠 [Galileo](https://github.com/rungalileo/galileo-python) | SDK | Apache-2.0 | Eval + observability platform; SDK OSS, platform commercial. |
| 🟠 [Openlayer](https://github.com/openlayer-ai/openlayer-python) | SDK | Apache-2.0 | Testing, eval & monitoring platform; SDK OSS, platform commercial. |
| 🟠 [TestMu AI Agent Testing](https://www.testmuai.com/agent-testing/) | - | commercial | Tests chat, voice and phone agents with simulated conversations and real phone calls; validates tool calls from Vapi, Retell, ElevenLabs and Agentforce. |

## MCP Server Testing

Check an MCP server before an agent depends on it: call it by hand, test it against the spec, scan it, or measure how well agents use it. Gateways that sit in front of MCP servers are under [LLM Gateways & Proxies](#llm-gateways--proxies).

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [MCP Inspector](https://github.com/modelcontextprotocol/inspector) | 11.6k | MIT / Apache-2.0 | Official interactive tester for MCP servers: connect over stdio or HTTP, call tools, read resources and inspect the raw protocol messages. |
| 🔵 [MCPJam Inspector](https://github.com/MCPJam/inspector) | 2.4k | Apache-2.0 (evals code excluded) | Tester for MCP servers and ChatGPT apps: inspect tools and the raw JSON-RPC traffic, and score tool use across client configurations and models. |
| 🟢 [MCP Scanner](https://github.com/cisco-ai-defense/mcp-scanner) | 1.2k | Apache-2.0 | Security scanner for MCP servers and tools from Cisco, combining YARA rules, LLM analysis and the Cisco AI Defense API; the engines also run separately. |
| 🟢 [MCP-Universe](https://github.com/SalesforceAIResearch/MCP-Universe) | 610 | Apache-2.0 | Salesforce framework for building agents and benchmarking them on tasks that use MCP servers. |
| 🟢 [MCP-Atlas](https://github.com/scaleapi/mcp-atlas) | 169 | MIT | Scale AI benchmark of 500 tool-use tasks across 36 real MCP servers in a Docker sandbox, scored by an LLM judge with per-task failure diagnostics. |
| 🟢 [MCP Conformance](https://github.com/modelcontextprotocol/conformance) | 163 | Apache-2.0 / MIT | Official suite that tests MCP clients and servers against a version of the specification. |

## Prompt Management & Experimentation

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [Agenta](https://github.com/Agenta-AI/agenta) | 5.0k | MIT | LLMOps platform: prompt playground, versioning, eval & observability. |
| 🟢 [Pezzo](https://github.com/pezzolabs/pezzo) | 3.3k | Apache-2.0 | Developer-first prompt design, versioning & observability. |
| 🟠 [PromptLayer](https://github.com/MagnivOrg/prompt-layer-library) | 792 | Apache-2.0 | Log, track, debug & replay prompts and LLM requests. |
| 🟢 [DSPy](https://github.com/stanfordnlp/dspy) | 39.7k | MIT | Programs instead of prompts: declare the pipeline, then optimizers tune the prompts and few-shots against your metric. |
| 🟢 [GEPA](https://github.com/gepa-ai/gepa) | 8.0k | MIT | Reflective prompt optimizer: an LLM reads failed traces and proposes prompt edits; also used as a DSPy optimizer. |
| 🟢 [ChainForge](https://github.com/ianarawjo/ChainForge) | 3.1k | MIT | Visual environment for comparing prompts and models across many inputs, with evaluators on the outputs. |
| 🟢 [Prompty](https://github.com/microsoft/prompty) | 1.3k | MIT | Prompt-as-file format with VS Code tooling: a `.prompty` holds model config, template and sample inputs, runnable and traceable from the editor. |
| 🟢 [Dotprompt](https://github.com/google/dotprompt) | 587 | Apache-2.0 | Google's executable prompt template format (`.prompt` files with frontmatter for model, schema and config), shared across Genkit SDKs. |

> Langfuse, Phoenix, Opik, Agenta and Zespan also version prompts - listed once under their best-fit category. DSPy and GEPA are optimizers rather than registries; they pair with any of the above.

## LLM Gateways & Proxies

Route to many providers through one endpoint; get logging, cost tracking & caching for free. [Helicone](#tracing--observability-platforms) also works as a proxy; it is listed once, under tracing.

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [LiteLLM](https://github.com/BerriAI/litellm) | 66.3k | MIT | Python SDK + proxy calling 100+ LLMs with unified cost tracking & logging. |
| 🟠 [Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/) | - | commercial | Managed AI gateway with analytics/logging/caching (no OSS repo). |
| 🟠 [Fruit AI Relay](https://www.cscxigua.com/pricing) | - | commercial | Hosted OpenAI- and Anthropic-compatible API relay for Claude, GPT, Gemini, DeepSeek and open-source models under one key; billed per token from a prepaid USD balance topped up via Alipay, with a per-request usage record in the dashboard. |
| 🟠 [OpenRouter](https://openrouter.ai/docs/quickstart) | - | commercial | Unified API/marketplace routing to many LLMs with usage analytics. |
| 🟠 [Routara](https://routara.ai/docs/provider-failover) | - | commercial | Hosted LLM gateway with same-model provider failover, tool argument checks and request-level settlement records. |
| 🟠 [Standard Compute](https://standardcompute.com) | - | commercial | Hosted OpenAI-compatible gateway for coding agents and teams: routes each request to the cheapest capable model with provider fallback, opt-in Europe/US region rules (company, team or key), no prompt training or storage, per-developer keys with monthly budgets and an audit log (no OSS repo). |
| 🟠 [Vidai Control Room](https://docs.vidaicontrol.com/) | - | commercial | Gateway run inside your own network: a log and cost of every call by team, agent or key, with budgets, PII masking and model rules. |
| 🟢 [Bifrost](https://github.com/maximhq/bifrost) | 10.7k | Apache-2.0 | Fast AI gateway routing to 1,000+ models with logging, cost tracking & governance. |
| 🟢 [Kong AI Gateway](https://github.com/Kong/kong) | 44.6k | Apache-2.0 | AI plugins for the Kong API gateway: multi-provider proxying, token-based rate limiting, prompt guards and request/response logging. |
| 🟢 [Higress](https://github.com/higress-group/higress) | 10.0k | Apache-2.0 | Envoy-based AI-native API gateway from Alibaba: provider routing, token rate limits, caching and OTel tracing for LLM traffic. |
| 🟢 [Manifest LLM Gateway](https://github.com/mnfst/llm-gateway) | 7.7k | MIT | OpenAI-compatible gateway that routes each request across API keys, subscriptions and local models, with full request logs, per-call cost, spend limits and fallback. |
| 🟢 [Plano](https://github.com/katanemo/plano) | 7.2k | Apache-2.0 | Out-of-process proxy for agent apps (formerly Arch Gateway): model routing, agent orchestration, filter chains for moderation, and OTel traces and metrics without code changes. |
| 🟢 [agentgateway](https://github.com/agentgateway/agentgateway) | 7.1k | Apache-2.0 | Rust proxy for agent traffic that understands MCP and A2A as well as LLM APIs; adds auth, rate limits and OTel metrics/traces per tool call. |
| 🟢 [Agent Router (Envoy AI Gateway)](https://github.com/theagentrouter/agent-router) | 2.6k | Apache-2.0 | Envoy Gateway extension for unified access to LLM providers with token-aware rate limiting and usage metrics. |
| 🟢 [otari](https://github.com/mozilla-ai/otari) | 1.2k | Apache-2.0 | Self-hosted gateway from Mozilla.ai: one OpenAI- and Anthropic-compatible endpoint for 40+ providers, with virtual keys, budgets checked before dispatch and usage tracking. |
| 🟢 [Apache APISIX](https://github.com/apache/apisix) | 17.5k | Apache-2.0 | API gateway with AI proxy plugins for LLM routing, rate limiting and token metrics. |
| 🟢 [vLLM Semantic Router](https://github.com/vllm-project/semantic-router) | 7.0k | Apache-2.0 | Routing layer that picks a model per request based on its content. |
| 🟢 [kgateway](https://github.com/kgateway-dev/kgateway) | 5.8k | Apache-2.0 | Envoy-based API gateway with AI gateway features for LLM traffic. |
| 🟢 [IBM ContextForge](https://github.com/IBM/mcp-context-forge) | 5.1k | Apache-2.0 | Gateway, registry and proxy in front of MCP, A2A and REST tools, with auth and observability. |
| 🔵 [TrustedRouter](https://github.com/Lore-Hex/quill-router) | 873 | Apache-2.0 | Hosted OpenAI-compatible LLM router with provider fallback, per-key spend limits and a usage and cost record for each request; prompts pass through gateways that run in attested confidential-computing enclaves. |
| 🟢 [MCP Gateway & Registry](https://github.com/agentic-community/mcp-gateway-registry) | 1.1k | Apache-2.0 | Central gateway and registry for MCP servers, with access control and usage logging. |
| 🟢 [Microsoft MCP Gateway](https://github.com/microsoft/mcp-gateway) | 950 | MIT | Reverse proxy and management layer for MCP servers on Kubernetes. |

## Instrumentation & Standards (OpenTelemetry GenAI)

The observability layer is standardizing on **OpenTelemetry** - emit these and your traces export to *any* OTel backend.

Two things changed in 2025-26 that older tutorials miss: the GenAI conventions moved out of the main semconv repo into their own, and `gen_ai.system` was renamed `gen_ai.provider.name`, with prompt/completion content moving from span events to the opt-in `gen_ai.input.messages` / `gen_ai.output.messages` attributes. The spec also now covers agent spans, tool calls and MCP.

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [OpenLLMetry](https://github.com/traceloop/openllmetry) | 7.6k | Apache-2.0 | OTel-based open-source observability for GenAI/LLM apps (Traceloop). |
| 🟢 [OpenInference](https://github.com/Arize-ai/openinference) | 1.4k | Apache-2.0 | OpenTelemetry instrumentation for AI observability (Arize). |
| 🟢 [OTel Python Contrib](https://github.com/open-telemetry/opentelemetry-python-contrib) | 1.1k | Apache-2.0 | OTel instrumentation modules, including GenAI. |
| 🟢 [OTel GenAI Semantic Conventions](https://github.com/open-telemetry/semantic-conventions-genai) | 640 | Apache-2.0 | The **GenAI semantic conventions** spec (`gen_ai.*` spans, metrics, events, agent and MCP conventions), now in its own repo with a Python reference implementation. |
| 🟢 [OpenLLMetry-JS](https://github.com/traceloop/openllmetry-js) | 415 | Apache-2.0 | The TypeScript sibling of OpenLLMetry: OTel instrumentations for the OpenAI, Anthropic, Bedrock, LangChain and LlamaIndex Node SDKs. |
| 🟢 [traceAI](https://github.com/future-agi/traceAI) | 283 | Apache-2.0 | OpenTelemetry instrumentations for LLM SDKs and agent frameworks across Python and TypeScript, exportable to any OTel backend (Future AGI). |
| 🟢 [hermes-otel](https://github.com/briancaffey/hermes-otel) | 99 | Apache-2.0 | OTel plugin for Hermes Agent that emits both `gen_ai.*` and OpenInference attributes, so traces land in most open or closed backends. |

## Guardrails & Safety Monitoring

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [Guardrails AI](https://github.com/guardrails-ai/guardrails) | 7.7k | Apache-2.0 | Add input/output guardrails and structured validation to LLMs. |
| 🟢 [NeMo Guardrails](https://github.com/NVIDIA-NeMo/Guardrails) | 7.9k | Apache-2.0 | Programmable guardrails for LLM conversational systems (NVIDIA). |
| 🟢 [Superagent](https://github.com/superagent-ai/superagent) | 6.9k | MIT | Agent safety SDK: runtime checks for prompt injection and unsafe tool calls, PII and secret redaction, repository threat scans and red-team scenarios. |
| 🟢 [Presidio](https://github.com/data-privacy-stack/presidio) | 12.9k | MIT | PII detection, redaction & anonymization; the standard for scrubbing prompts and traces. |
| 🟢 [garak](https://github.com/NVIDIA/garak) | 13.6k | Apache-2.0 | LLM vulnerability scanner: probes for prompt injection, jailbreaks & data leakage (NVIDIA). |
| 🟢 [AI-Infra-Guard](https://github.com/Tencent/AI-Infra-Guard) | 8.1k | Apache-2.0 | Tencent's red-teaming platform: scans agents, skills, MCP servers and AI infrastructure for known vulnerabilities and runs jailbreak evaluations against models. |
| 🔵 [Failproof](https://github.com/FailproofAI/failproofai) | 10.6k | MIT (open-core) | Learns failure modes from agent traces and turns them into enforceable policies. |
| 🟢 [PyRIT](https://github.com/microsoft/PyRIT) | 5.5k | MIT | Microsoft's risk-identification toolkit: automated multi-turn red-teaming of GenAI systems with pluggable attack strategies and scorers. |
| 🟢 [Snyk Agent Scan](https://github.com/snyk/agent-scan) | 3.4k | Apache-2.0 | Security scanner for AI agents, MCP servers and agent skills (formerly Invariant Labs mcp-scan). |
| 🟢 [SkillSpector](https://github.com/NVIDIA/SkillSpector) | 31.0k | Apache-2.0 | Scanner for agent skills (Claude Code, Codex, MCP) that flags prompt injection, data exfiltration and supply-chain risks before a skill is installed (NVIDIA). |
| 🟢 [Purple Llama](https://github.com/meta-llama/PurpleLlama) | 4.5k | mixed (Llama / MIT) | Meta's LLM security toolset: Llama Guard input/output classifiers, Prompt Guard for injection, and the CyberSecEval benchmarks. |
| 🟢 [ADR](https://github.com/uber/ADR) | 2.2k | Apache-2.0 | Uber's detection and response system for employee-facing coding agents: inventories AI tools on endpoints, records agent intent and tool use, flags risky sessions; includes ADR-Bench (MLSys 2026). |
| 🟠 [Necio](https://necio.app) | - | commercial | Scheduled black-box testing of deployed LLM apps and agents: sends prompt-injection, data-leakage and OWASP LLM Top 10 test conversations to a web chat, bot or API endpoint, grades each answer and flags behavioral drift against a stored baseline; no SDK, findings export to a SIEM (no OSS repo). |
| 🟠 [ValGuard](https://valguard.ai/docs/getting-started) | - | commercial | Hosted validation layer that checks LLM and agent responses and tool calls against deterministic rules (JSON schemas, tool-call allowlists, PII checks, token and cost budgets) before downstream code uses them; shadow mode and a free tier. |
| 🟠 [Latent](https://runlatent.ai/docs/) | - | commercial | Scores every LLM answer for hallucination risk from the model's internal activations at runtime, with a review queue and actions on flagged answers (hold, reroute, send to a judge); Python SDK for API models and a vLLM plugin for self-hosted ones. |

## Agent Harness & Context

Not observability tools themselves. These sit inside the agent loop and change what it sends, remembers and does, so they are the parts you end up tracing: browser and desktop actions show up as tool spans, and memory or compression plugins change the token counts and the context the model actually sees.

| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [claude-mem](https://github.com/thedotmack/claude-mem) | 124.4k | Apache-2.0 | Persistent memory for coding agents: records session activity, compresses it with a model and injects it into later sessions. Worth tracing because the injected context changes cost and behavior. |
| 🟢 [agent-browser](https://github.com/vercel-labs/agent-browser) | 57.0k | Apache-2.0 | Browser automation CLI for agents (Vercel Labs); each navigation, click and snapshot is a tool call to trace. |
| 🟢 [agent-desktop](https://github.com/vercel-labs/agent-desktop) | 29.7k | Apache-2.0 | Computer-use CLI for agents (Vercel Labs), the desktop counterpart to agent-browser. |
| 🟢 [billion-context](https://github.com/ranxianglei/billion-context) | 9.8k | MIT | Context-compression plugin for very long sessions. It claims about 5x fewer tokens, but no benchmark has been published, so measure it against your own traces. |
| 🟢 [ClickHouse Loom](https://github.com/ClickHouse/loom) | 407 | Apache-2.0 | Self-hosted shared memory, document search and code index for agents (MCP), stored in ClickHouse. Each memory write leaves an audit row, and a run records the memories the agent recalled and wrote, so what an agent was given is queryable with SQL next to its traces. |

Related collections: [google/skills](https://github.com/google/skills) and [scenario-labs/skills](https://github.com/scenario-labs/skills) are agent-skill packs for other domains, useful as a reference for how skill collections are laid out.

## Self-Hosted / Open-Source First

Need data residency / on-prem? These ship a genuinely self-hostable OSS core:
[Langfuse](https://github.com/langfuse/langfuse) (MIT) · [Arize Phoenix](https://github.com/Arize-ai/phoenix) · [Comet Opik](https://github.com/comet-ml/opik) (Apache-2.0) · [Helicone](https://github.com/Helicone/helicone) (Apache-2.0) · [OpenLIT](https://github.com/openlit/openlit) (Apache-2.0) · [PostHog](https://github.com/PostHog/posthog) (MIT, open-core) · [LangWatch](https://github.com/langwatch/langwatch) (Apache-2.0) · [MLflow](https://github.com/mlflow/mlflow) (Apache-2.0) · [Evidently](https://github.com/evidentlyai/evidently) (Apache-2.0) · [SigNoz](https://github.com/SigNoz/signoz) (open-core, OTel-native).

## Research & Benchmarks

The tooling above is grounded in a fast-moving literature. Key anchors:

- **LLM-as-a-Judge** - Zheng et al., 2023, *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena* ([arXiv:2306.05685](https://arxiv.org/abs/2306.05685)) - the basis for scalable, model-graded evaluation used by most eval tools.
- **HELM** - Liang et al., *Holistic Evaluation of Language Models* ([arXiv:2211.09110](https://arxiv.org/abs/2211.09110)) - canonical multi-metric evaluation.
- **SelfCheckGPT** - Manakul et al., 2023 ([arXiv:2303.08896](https://arxiv.org/abs/2303.08896)) - reference-free hallucination detection.
- **G-Eval** - Liu et al., 2023 ([arXiv:2303.16634](https://arxiv.org/abs/2303.16634)) - chain-of-thought, form-filling judge prompts; the template most "LLM-as-a-judge" metrics in the eval tools above are built on.
- **Ragas** - Es et al., 2023 ([arXiv:2309.15217](https://arxiv.org/abs/2309.15217)) - reference-free faithfulness / answer relevance / context precision for RAG, the metric set that became the Ragas library.
- **Prometheus 2** - Kim et al., 2024 ([arXiv:2405.01535](https://arxiv.org/abs/2405.01535)) - an open-weight judge model, for when sending evaluation traffic to a closed API is not an option.
- **τ-bench** - Yao et al., 2024 ([arXiv:2406.12045](https://arxiv.org/abs/2406.12045)) - tool-agent-user benchmark whose pass^k metric exposes how unreliable agents are across repeated runs of the same task.
- **Agent hallucination** - *MIRAGE-Bench* ([arXiv:2507.21017](https://arxiv.org/abs/2507.21017)); paper list: [EdinburghNLP/awesome-hallucination-detection](https://github.com/EdinburghNLP/awesome-hallucination-detection).
- **AgentSight** - Zheng et al., 2025 ([arXiv:2508.02736](https://arxiv.org/abs/2508.02736)) - eBPF tracing at the kernel/TLS boundary, correlating an agent's LLM traffic with the system calls it causes; the paper behind the [AgentSight](https://github.com/eunomia-bpf/agentsight) tool.
- **llmmas-otel** - Seyedghorban et al., ICST 2026 ([arXiv:2608.24271](https://arxiv.org/abs/2608.24271)) - a framework-agnostic tool combining OpenTelemetry tracing with fault injection to study how failures spread across LLM agents in software-engineering workflows.
- **Annotrace** - Huang et al., 2026 ([arXiv:2610.23284](https://arxiv.org/abs/2610.23284)) - a workbench for step-level human annotation of agent traces that reads six trace formats, including OTel GenAI, LangSmith and Langfuse.
- **Structural testing of LLM agents** - Kohl et al., 2026 ([arXiv:2601.18827](https://arxiv.org/abs/2601.18827)) - uses OpenTelemetry traces to assert on an agent's tool-call structure, applying classic structural-testing ideas to agents.
- **OTel GenAI semantic conventions** - the observability standard (see [Instrumentation & Standards](#instrumentation--standards-opentelemetry-genai)).

## Learning Resources

- [OpenTelemetry GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/README.md) - the standard for LLM telemetry; the old opentelemetry.io pages now just redirect here.
- [Arize Phoenix docs](https://docs.arize.com/phoenix) & [Langfuse docs](https://langfuse.com/docs) - practical tracing/eval concepts.
- Hamel Husain - [*Your AI Product Needs Evals*](https://hamel.dev/blog/posts/evals/).
- Hamel Husain & Shreya Shankar - [*Frequently Asked Questions (And Answers) About AI Evals*](https://hamel.dev/blog/posts/evals-faq/) - error analysis before metrics, binary over Likert, calibrate judges on human labels.
- Eugene Yan - [*Patterns for Building LLM-based Systems & Products*](https://eugeneyan.com/writing/llm-patterns/) - evals, RAG, guardrails, caching and monitoring as one connected design.
- Applied LLMs - [*What We've Learned From A Year of Building with LLMs*](https://applied-llms.org/) - six practitioners' operational lessons, including why evals and tracing are where most teams under-invest.
- Chip Huyen - [*Building LLM applications for production*](https://huyenchip.com/2023/04/11/llm-engineering.html).
- Loop & Retry - [*Measuring agent failure in production*](https://loopandretry.github.io/posts/measuring-agent-failure-in-production/) - which signals actually surface a broken agent in prod, and why request-level success rates hide the failures that matter.

## Guides & Tools (Original)

Original work in this repo, not just curated links:

- 🧰 **[Agent Skills](skills/)** - 26 ready-to-run workflows (instrument, evals, debug-from-traces, guardrails, PII-safe tracing, tool selection).
- 📖 **[LLM Observability for Finance & Regulated Industries](guides/llm-observability-for-finance.md)** - a guide for teams where observability is a *compliance control*, not a dashboard.
- 🛠️ **[`genai_trace.py`](tools/genai_trace.py)** - a minimal vendor-neutral OpenTelemetry GenAI tracer with a PII-redaction hook.

## How to Choose

- **Just need traces + cost, minimal code?** Start with a **gateway/proxy** (change base URL, zero SDK) or a tracing platform with OTel auto-instrumentation.
- **Need to *test* quality, not just watch it?** Add an **evaluation framework** (offline eval in CI + online LLM-as-a-judge).
- **Data residency / on-prem required?** Pick from [Self-Hosted](#self-hosted--open-source-first).
- **Want vendor-neutral, future-proof traces?** Emit **OTel GenAI semantic conventions** so you can swap backends.

A common production setup pairs a **gateway** (cost + routing) with an **evaluation tool** (quality) on top of an **OTel-native tracing** backbone.

### What it actually costs to run (self-hosted)

The feature tables above don't tell you what you're signing up to operate, and that's usually the
thing that decides it. Roughly three tiers:

| Tier | Backing services | Notes |
|---|---|---|
| **Single process** | SQLite or one Postgres | Phoenix, MLflow. One container, no OLAP store. Easiest to run. |
| **Postgres-class** | Postgres (+ object storage for artifacts) | MLflow with a tracking server, Latitude. Ordinary web-app operations. |
| **OLAP-class** | ClickHouse + Postgres + Redis/Valkey + S3-compatible blob storage | Langfuse v3/v4, Opik, Helicone, SigNoz. Four moving parts, not one. |

**Why ClickHouse keeps showing up:** high-volume span ingest with analytical queries over it is a
column-store workload, and Postgres degrades on it. It's driven by *tracing* throughput, not by
evals - if you don't need tracing, the whole tier is avoidable. ClickHouse is a hard requirement
for self-hosted Langfuse; there's no Postgres-only mode.

**Is a single, non-replicated ClickHouse enough?** For development and low-volume production,
yes - it runs fine on one node, and that's what the docker-compose quickstarts give you
(`CLICKHOUSE_CLUSTER_ENABLED=false`). Understand what you're trading: a single node has no
redundancy, so node loss means trace loss, which is why Langfuse labels single-container Docker
development-only rather than slow. For production they suggest 3 ClickHouse replicas plus 3
Keeper nodes, ~2 CPU / 8-16 GiB each; for the docker-compose route on a single VM they suggest
4 cores, 16 GiB and ~100 GiB of disk, and say outright that it has no HA, scaling or backups. Disk is the thing that bites - observability data grows
fast, so set a retention policy on day one and use a volume you can expand.

**If that's more than you want to operate:** stay in the single-process tier (Phoenix for
tracing + evals, MLflow if you're already on it), or run evals in CI with a framework that keeps
no server at all and reach for a hosted backend only when you actually need trace history.

Versions move - check the self-hosting docs before you size anything (the numbers above were checked against Langfuse's docs in October 2026).

## Contributing

Contributions welcome - see [`CONTRIBUTING.md`](CONTRIBUTING.md). Add a tool via PR with: name, link, one-line **neutral** description, correct category, and the OSS/commercial marker. Keep it factual and non-promotional - a wrong entry or dead link discredits the whole list.

## License

[![CC0](https://licensebuttons.net/p/zero/1.0/88x31.png)](LICENSE)

To the extent possible under law, the contributors have waived all copyright and related rights to this work.
