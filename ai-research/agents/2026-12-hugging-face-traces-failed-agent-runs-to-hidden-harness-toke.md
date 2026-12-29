# Hugging Face traces failed agent runs to hidden harness token limits

**Published:** Dec 7, 2026

> **Takeaway:** Before you blame the model, check that your harness's token cap and compaction threshold match the model's real context window.

## TL;DR

Hugging Face trained small add-on weights (LoRA adapters) that teach one open model, Inkling 2 Mini, to work in six agent harnesses. During training and evaluation it found harness defaults that looked like model failures. A compaction setting made DeepSeek Harness compact 452 times across 19 trials, and a hidden output cap in Pi cut off 17 of 89 runs. The Pi adapter solved 70.8% of 89 Terminal-Bench 2.1 tasks in at least one of three tries, against 56.2% for the base model, under a one-hour limit.

## Lessons

- A compaction default sized for a much larger context window can eat the run. In DeepSeek Harness, agents spent 72% of attempt time compacting, and 41 of 86 attempts timed out until the extra headroom was set to zero. - _"a default 65k compaction headroom sized for a 1M context window collapsed the compaction threshold to 32k on a 131k window"_
- Pi gave models outside its catalog a hidden output cap. The fix was to write `maxTokens` into `models.json`. - _"models outside its catalog inherited a hidden 16,384-token per-call cap that cut 17 of 89 Terminal-Bench rollouts mid-reasoning (all 17 failed)"_
- The time limit decides what a harness benchmark measures. With four hours instead of one, the base model reached a similar pass rate, and the adapter's gain was in tokens and tool calls. - _"With a four-hour limit, the base model caught up to a similar pass rate, but the adapter still solved the same tasks using 38% fewer output tokens and 22% fewer tool calls."_
- If you train an adapter, drop the tasks the model always or never solves. They carry no learning signal for this method (GRPO), which compares attempts at the same task. - _"filtering cut the average zero-advantage rate from 53.4% on unfiltered coding and 45.5% on unfiltered hard tasks down to 23.2%"_

---

**Topic:** AI Research  ·  **Domain:** Agents & Harnesses  
**Source:** [Hugging Face Blog](https://huggingface.co/blog/harness-adapters-for-all)  ·  **Retrieved:** 2026-12-29  
**Scores:** Newness 20 · Novelty 65 · Relevance 80 · Credibility 50 · **Composite 56** _(each 0-100)_  
**Tags:** `harness-engineering`, `compaction`, `token-limits`, `coding-agents`, `harness-adapters`, `grpo`, `terminal-bench`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Pool entry 'Hugging Face trains one LoRA adapter for Qwen4-35B-A3B across three reasoning levels' covers the adapter idea and its token savings. New here: named harness defaults (compaction headroom, hidden output cap) with measured failure counts, and the time-limit effect.

_Source: [https://huggingface.co/blog/harness-adapters-for-all](https://huggingface.co/blog/harness-adapters-for-all)_  ·  [← back to index](../README.md)
