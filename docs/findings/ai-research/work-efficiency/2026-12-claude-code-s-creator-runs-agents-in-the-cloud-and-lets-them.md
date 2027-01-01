# Claude Code's creator runs agents in the cloud and lets them self-check

**Published:** Dec 23, 2026

> **Takeaway:** Teach the agent to check its own work and write your rules in the repo, then hand it recurring jobs.

## TL;DR

Boris Cherny, who created Claude Code, lists 12 habits. Nearly all the work runs in cloud sessions, with auto mode on, where a second Claude decides whether each tool call is allowed. A skill named verify lets Claude test its own work, and weekly routines handle upkeep such as flaky tests. Cherny has also started experimenting with product, design and security notes in the repo. These are the creator's own habits with their own product, with no measured results.

## Lessons

- Write a verify skill that tells the agent how to test the work end to end. - _"The best way to do this is to create a skill called "verify" with instructions."_
- Keep a written threat model in the repo so the agent does not assume the worst and act too cautiously. - _"Threat models are especially useful, since without them, Claude can assume the worst and be overly conservative."_
- State the goal, the data to use and how often to repeat it, and leave the steps out. - _"Good prompt: "fix the root causes for all our flakies. use the data from ci to find flakes. be exhaustive. do it weekly.""_
- Give speed work a number to hit and ask the agent to keep testing until it gets there. - _"make it so when I click the blue button the page loads in <500ms. keep iterating and testing till you hit that"_

---

**Topic:** AI Research  ·  **Domain:** Work Efficiency  
**Source:** [Boris Cherny on X](https://x.com/bcherny/status/2135821781680509089)  ·  **Retrieved:** 2026-12-27  
**Scores:** Newness 17 · Novelty 58 · Relevance 84 · Credibility 80 · **Composite 59** _(each 0-100)_  
**Tags:** `claude-code`, `coding-agents`, `verification`, `agent-skills`, `harness-engineering`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: The pool holds Addy Osmani's guide on targets and disproving subagents; this adds in-repo product, design and threat notes, weekly upkeep routines and cloud-only sessions.

_Source: [https://x.com/bcherny/status/2135821781680509089](https://x.com/bcherny/status/2135821781680509089)_  ·  [← back to index](../README.md)
