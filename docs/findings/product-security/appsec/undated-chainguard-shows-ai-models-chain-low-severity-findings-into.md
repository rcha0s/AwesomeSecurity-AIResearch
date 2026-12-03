# Chainguard shows AI models chain low-severity findings into high-severity attack paths

**Published:** Nov 30, 2026

> **Takeaway:** Shorten SLAs for low and medium findings and run an LLM chain-finding pass over your backlog before an attacker does.

## TL;DR

Chainguard gave two frontier models a SARIF export of its open low and medium findings plus read-only source and asked for attack chains an outside attacker could use. Across three runs the models produced 17 chains in about 30 minutes of runtime each, and Chainguard verified two chains made only of lows. One started from a malicious Python package whose test output prompt-injected an AI build-config agent, the other from a failing pull request whose logs made a failure bot recommend a re-run that skipped the approval check. Chainguard concludes lows deserve near-critical fix clocks and recommends running the same exercise on your own backlog.

## Lessons

- Severity scored per bug underestimates risk when a model can link findings cheaply; four lows became a critical and three lows became a high. - _"Chaining lows used to take a skilled attacker real time and effort. Now it takes one prompt and about 30 minutes of runtime."_
- AI agents that consume build and test logs treat attacker-controlled output as instructions when nothing separates data from directives, turning an agent's tools into the attacker's tools. - _"Nothing separated what the logs said from what the agent was told to do."_
- The same exercise is available to defenders: feed a model your open findings and source and ask for external attack chains, then fix the cheap links. - _"Give a model your open findings and your source, and ask it for chains an outside attacker could use."_

## Threat · Conditions · Mitigations

- **Threat:** Attackers (or models) chain individually low-severity bugs, including prompt injection of CI-adjacent AI agents, into code execution in build pipelines or poisoned shipped libraries.
- **Conditions:** Organizations that triage by single-bug severity with long SLAs for lows, and that run AI agents or bots reading attacker-influenced build or test logs with write-capable tools.
- **Mitigations:** Fix lows and mediums on a short clock; run LLM chain-finding over your own findings and source; separate log content from agent instructions, sanitize bot comments, constrain agent tools to the workspace, and enforce approval checks on re-run handlers.

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [Chainguard Unchained](https://www.chainguard.dev/unchained/low-severity-isnt-low-risk-anymore)  ·  **Retrieved:** 2026-11-30  
**Scores:** Newness 0 · Novelty 55 · Relevance 78 · Credibility 47 · **Composite 47** _(each 0-100)_  
**Tags:** `vulnerability-management`, `attack-chains`, `llm-offensive`, `prompt-injection`, `ci-cd`, `severity-scoring`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: The archive entry on Anthropic's unreleased model building five attack chains and Project Zero's severity-independent disclosure policy are nearest, but neither verifies LLM chaining of a defender's own low-severity backlog or prompt-injected CI bots.

_Source: [https://www.chainguard.dev/unchained/low-severity-isnt-low-risk-anymore](https://www.chainguard.dev/unchained/low-severity-isnt-low-risk-anymore)_  ·  [← back to index](../README.md)
