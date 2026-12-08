# Probe that detects prompt injection does not predict agent execution, study finds

**Published:** Dec 2, 2026

> **Takeaway:** Evaluate injection monitors on whether they predict unauthorized actions, not on whether they spot injections.

## TL;DR

On Qwen3-32B in a planner, worker and executor pipeline (108 injected trajectories from 27 documents), a probe on the executor's internal activations detected injections the executor never saw (area under the ROC curve, AUROC, 0.91 to 0.94). Design factors alone predicted execution (AUROC 0.898) and the probe added little (0.914). A third hop cut execution about threefold in that model; across three models, more delegation depth and removing authority cues lowered execution.

## Lessons

- In Qwen3-32B, a third delegation hop reduced executed injections roughly threefold without reducing propagation. - _"A third hop cuts execution roughly threefold in Qwen3-32B without diminishing propagation."_
- Design factors alone predicted which propagated injections were executed; the probe added little. - _"Design factors alone predict which propagated injections are executed (AUROC = 0.898), and addition of the probe only slightly improves this (0.914)."_
- A probe at the executor detected injections it never saw, though accuracy fell with delegation depth. - _"The executor does not receive the injected document, yet a supervised residual-stream probe at the executor reliably detects injections (AUROC 0.91 to 0.94), though performance declines with delegation depth."_

---

**Topic:** AI Security  ·  **Domain:** Prompt Injection & Jailbreaks  
**Source:** [NeurIPS (via arXiv)](http://arxiv.org/abs/2612.04649v1)  ·  **Retrieved:** 2026-12-04  
**Scores:** Newness 66 · Novelty 60 · Relevance 63 · Credibility 72 · **Composite 64** _(each 0-100)_  
**Tags:** `prompt-injection`, `multi-agent`, `probes`, `evals`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Pool has OpenAI's streaming activation probes that block completions, and a multi-agent injection-propagation paper; the presence-versus-execution split is the narrow delta.

_Source: [http://arxiv.org/abs/2612.04649v1](http://arxiv.org/abs/2612.04649v1)_  ·  [← back to index](../README.md)
