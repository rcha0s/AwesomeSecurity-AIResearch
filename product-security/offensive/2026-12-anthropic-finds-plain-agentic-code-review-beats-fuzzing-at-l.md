# Anthropic finds plain agentic code review beats fuzzing at logic bugs

**Published:** Dec 2, 2026

> **Takeaway:** Before buying specialized tooling, point a coding agent at your own code and ask it to hunt logic bugs.

## TL;DR

Anthropic built a benchmark of 21 patched logic bugs and compared four ways to use LLMs to find them. Claude Code as a plain agentic code reviewer rediscovered 11 of 21 without hints, as did informal correctness proofs at a similar rate, while fuzzing with LLM-written asserts and LLM-driven symbolic execution found none in the blind setting. Newer models found more logic bugs, though all runs used outdated target versions, and 127 findings not already fixed or known are being reported to maintainers.

## Lessons

- A standard agentic harness beat fuzzing and symbolic execution approaches. - _"running Claude within a standard agentic harness (Claude Code) outperforms techniques that rely on fuzzing or symbolic execution."_
- Agentic review rediscovered 11 of 21 bugs without hints; the more complex techniques rediscovered none in that setting. - _"The former rediscovered 11 out of 21 bugs without Claude being provided any hints or information; the more complex techniques rediscovered none in the same setting."_
- The fuzzing and symbolic execution variants only scored when given the violated invariant, and then the model's own source review did the finding. - _"LLM oracles for fuzzing and LLM-driven symbolic execution score zero bugs unless"_

---

**Topic:** Product Security  ·  **Domain:** Vulnerability Research & Red Teaming  
**Source:** [Anthropic Research](https://www.anthropic.com/research/finding-logic-bugs)  ·  **Retrieved:** 2026-12-06  
**Scores:** Newness 66 · Novelty 62 · Relevance 78 · Credibility 68 · **Composite 69** _(each 0-100)_  
**Tags:** `logic-bugs`, `agentic-code-review`, `fuzzing`, `vulnerability-research`, `llm-oracles`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Anthropic's earlier posts on Claude finding memory-safety issues and attack chains; new here are the head-to-head against LLM-oracle fuzzing and symbolic execution and the blind versus informed split.

_Source: [https://www.anthropic.com/research/finding-logic-bugs](https://www.anthropic.com/research/finding-logic-bugs)_  ·  [← back to index](../README.md)
