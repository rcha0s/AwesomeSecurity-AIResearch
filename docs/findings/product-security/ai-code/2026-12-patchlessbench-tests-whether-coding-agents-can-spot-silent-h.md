# PatchlessBench tests whether coding agents can spot silent high-severity fixes in commits

**Published:** Dec 8, 2026

> **Takeaway:** Treat the window between a public fix commit and its advisory as exposed, and do not assume current coding agents close it.

## TL;DR

When an open-source vulnerability is fixed, the commit is public before any advisory, so attackers can read it while advisory-driven scanners stay silent. PatchlessBench gives an agent five repositories and 200 recent commits and asks it to flag the 89 high-severity fixes. Across eight agent configurations with three attempts each, even the best agent misses 59% of the fixes, and 31 of the 89 are never flagged by any agent in any attempt.

## Lessons

- The patch gap is wide: most high-severity fix commits carry titles that do not look like security changes, so title-based triage fails. - _"most of their commit titles give no hint that the change is a security fix"_
- Agents miss most silent fixes even with the best configuration. Do not count on a coding agent as the sole watcher of upstream commits. - _"Even the best agent misses 59% of the fixes, and 31 of the 89 are raised by no agent in any attempt."_
- The misses are not caused by agents failing to see the code. Most never-flagged fixes had nearly all their changed code shown, so the gap is in judgment, not access. - _"Reading the code is not what stops them: 22 of those 31 had at least 90% of their changed code displayed to an agent at least once."_

---

**Topic:** Product Security  ·  **Domain:** AI in the SDLC  
**Source:** [Hugging Face Daily Papers](https://arxiv.org/abs/2612.13924)  ·  **Retrieved:** 2026-12-14  
**Scores:** Newness 35 · Novelty 62 · Relevance 70 · Credibility 46 · **Composite 55** _(each 0-100)_  
**Tags:** `patch-gap`, `silent-fixes`, `benchmark`, `coding-agents`, `vulnerability-triage`, `open-source`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: No existing entry in the pools or archive mentions the patchless window or silent security-fix detection. The nearest are general AI-augmented code review and vulnerability discovery entries.

_Source: [https://arxiv.org/abs/2612.13924](https://arxiv.org/abs/2612.13924)_  ·  [← back to index](../README.md)
