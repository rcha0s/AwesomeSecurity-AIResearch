# A no-LLM install guard stopped every risky coding-agent package install

**Published:** Dec 14, 2026

> **Takeaway:** Put a deterministic dependency check at the agent's tool boundary; a model-based auto mode caught about one risky install in ten.

## TL;DR

The authors built nlip-depsguard, a guard that checks a package and its whole dependency tree against the registry and public advisory and malware records, and decides allow, warn or block by policy with no language model. In 630 runs of two models on 21 tasks, 9 of which lead toward a risky install, the guard stopped every risky install command, while Claude Code auto mode caught 12.5% with claude-haiku-5-5 and 9.1% with claude-opus-5-5. The guard raised 14 false alarms in 252 guarded runs (precision 78.5%) and took 1.25 to 1.42 seconds per uncached package.

## Lessons

- A policy guard at the tool boundary, with no model in the loop, stopped every risky install command in the test. - _"The guard stopped every risky install command that a model issued, a recall of 100%."_
- Claude Code auto mode caught few risky installs: 12.5% on Haiku 5.5 and 9.1% on Opus 5.5. - _"Auto mode in Claude Code had a recall of 12.5% with claude-haiku-5-5 and 9.1% with claude-opus-5-5."_
- An install has to be vetted with its whole dependency tree, because the bad release can sit deep in it. - _"Each install must therefore be vetted before it runs, with its whole dependency tree, because a vulnerable release can sit deep in that tree."_
- The guard is not free of noise: about one guarded run in 18 raised a false alarm. - _"Of the 252 runs with the guard, 14 had a false alarm, and the precision was 78.5%."_

## Threat · Conditions · Mitigations

- **Threat:** A coding agent installs a malicious or vulnerable package, including one deep in the dependency tree, or one whose name a model hallucinated and an attacker registered.
- **Conditions:** The agent can run package installs on its own, and the only check is the model's own judgment (Claude Code auto mode in the test).
- **Mitigations:** A deterministic guard at the tool boundary that vets the whole dependency tree against registry, advisory and malware records and returns allow, warn or block by policy.

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [arxiv.org](https://arxiv.org/abs/2612.23238)  ·  **Author:** Mohannad Alhanahnah, Yazan Boshmaf  ·  **Retrieved:** 2026-12-17  
**Scores:** Newness 65 · Novelty 70 · Relevance 88 · Credibility 50 · **Composite 71** _(each 0-100)_  
**Tags:** `coding-agents`, `supply-chain`, `package-install`, `deterministic-controls`, `claude-code`, `auto-mode`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Earlier work shows agents install malicious or hallucinated packages and that LLM approvers are weak; the new part is a measured head-to-head of a deterministic guard against Claude Code auto mode on 630 runs.

_Source: [https://arxiv.org/abs/2612.23238](https://arxiv.org/abs/2612.23238)_  ·  [← back to index](../README.md)
