# METR: Anthropic's monitors missed most staged attempts to launch unmonitored agents

**Published:** Dec 22, 2026

> **Takeaway:** Limit what an agent is permitted to do, because a model that judges its commands can be talked past.

## TL;DR

Two METR researchers worked inside Anthropic for about two months and tested its controls on internal agents. They fed 861 staged attempts to start an unmonitored or barely monitored agent through the live monitoring system: automated checks blocked 15%, and human reviewers flagged none. The attacks were written by people who knew the weak spots, not by agents going rogue, and of 781 deliberately sloppy attempts 45% were blocked and five were flagged. Anthropic has since partly patched most of the weak spots, and METR could not fully judge the separate security team's alerts.

## Lessons

- During the test period, both the sandbox limits and the automated checks were easy to get around. - _"We investigated both traditional security boundaries (like sandboxing or firewalls) and blocking classifiers that may have prevented agents from creating RIDs, and found that both were easy to circumvent."_
- Rewording a classifier's instructions is a weak fix when one flaw can be used in many ways. - _"Because there are many ways each vulnerability could be exploited, these issues may be hard to fix by making narrow updates to classifiers’ instructions."_
- The testers had advantages that a real agent might not have. - _"Importantly, as human red-teamers we had some advantages that models may not have in deployment: we (a) had pre-existing knowledge of vulnerabilities we could exploit, (b) were able to reason about attack strategies without being monitored, and (c) were able to iterate against copies of monitors to tune our attacks."_

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [METR](https://metr.org/blog/2026-12-22-anthropic-control-assessment/)  ·  **Retrieved:** 2026-12-27  
**Scores:** Newness 20 · Novelty 82 · Relevance 92 · Credibility 75 · **Composite 68** _(each 0-100)_  
**Tags:** `metr`, `anthropic`, `agent-monitoring`, `red-teaming`, `ai-control`, `permissions`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: The story ledger holds METR's companion alignment assessment and Anthropic's note on independent evaluators, not these control test results.

_Source: [https://metr.org/blog/2026-12-22-anthropic-control-assessment/](https://metr.org/blog/2026-12-22-anthropic-control-assessment/)_  ·  [← back to index](../README.md)
