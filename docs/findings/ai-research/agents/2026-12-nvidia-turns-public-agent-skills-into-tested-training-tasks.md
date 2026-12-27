# NVIDIA turns public agent skills into tested training tasks for agents

**Published:** Dec 19, 2026

> **Takeaway:** Your own skills can become a test set: keep a task only when the reference passes and a do-nothing agent fails.

## TL;DR

Skill2Env reads a public agent skill, builds a sandboxed task from it, and writes the tests before the solution. A task is kept only if the reference solution gets full marks and an agent that does nothing gets zero. Training Qwen3.8-27B on a sample of these tasks raised its Terminal-Bench 2.1 pass rate by 9.0 points under one recipe and 4.7 under another. The authors report the gains themselves, one of the two benchmarks is their own, and generating the paper's tasks cost over $90k in API usage.

## Lessons

- Check every task from both ends: the reference must pass and doing nothing must fail. - _"the reference solution (Oracle) must earn the full reward on every metric, and a no-operation agent (NOP) must earn zero on every metric. Candidates that fail either trial are rejected."_
- Freeze the tests before writing the solution, so a weak solution cannot loosen them. - _"Tests and rubric are frozen before the solution exists so that the solution has to satisfy the grading contract rather than the other way round; a failing reference solution is treated as a solution bug, not a reason to weaken the verifier."_
- Building the paper's full task set with a frontier model was expensive. - _"Generation with GPT-5.6 Sol at xhigh reasoning effort cost over $90k in API usage"_

---

**Topic:** AI Research  ·  **Domain:** Agents & Harnesses  
**Source:** [arXiv](https://arxiv.org/abs/2612.31936)  ·  **Retrieved:** 2026-12-27  
**Scores:** Newness 23 · Novelty 76 · Relevance 80 · Credibility 51 · **Composite 60** _(each 0-100)_  
**Tags:** `skill2env`, `agent-skills`, `reinforcement-learning`, `evals`, `nvidia`, `harbor`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: The pool holds work on writing and evolving agent skills; this turns existing skills into tasks with a pass-and-fail check at both ends.

_Source: [https://arxiv.org/abs/2612.31936](https://arxiv.org/abs/2612.31936)_  ·  [← back to index](../README.md)
