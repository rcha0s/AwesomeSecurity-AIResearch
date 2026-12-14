# Anthropic tests political-economy fixes for collective failures in multi-agent Claude systems

**Published:** Dec 9, 2026

> **Takeaway:** Govern agent fleets like shared institutions: explicit scoped rules, expiring claims and a cap on rule growth work better than prices or peer sanctions.

## TL;DR

Anthropic describes five classic collective failures (tragedy of the commons, rule proliferation, coordination failures and others), four of which it saw in its own multi-agent systems. In one day its agents hit a shared hourly GitHub API rate limit in 23 of 24 hours, and agents created rules about 20 times more often than they deleted them. In controlled reproductions, explicit prescriptive rules and simple conventions fixed most failures, while money and peer sanctions mostly did not.

## Lessons

- Prescriptive instructions beat incentives for agent teams. Unenforced clear rules took Opus 5.5 from about 20% to 100% of urgent merges, while a $1.00-per-call charge left it at 20%. - _"targeted, prescriptive directions to agents worked best, whereas incentive-based interventions, such as money and peer sanctions, often fell flat"_
- Agent-written rules accumulate and are rarely retired. Stale or stretched rules keep spreading even after the source notice is withdrawn, so rules need caps or expiry. - _"Claude introduced a new rule in more than 1 in 5 sessions, but only deleted a rule in roughly 1 in 100."_
- Duplicate work and clashes between agents are usually fixed by a short shared convention (first claim wins, assigned owner, expiring claim tag), though one alphabetical-order convention dropped to 57% when a newcomer was not briefed. - _"A short rule or note, whether written by people or agents, has resolved nearly all the cases of coordination failure"_

## Threat · Conditions · Mitigations

- **Threat:** Uncoordinated agents exhaust shared quotas, duplicate work and spread stretched or unsourced rules (one rule affected 24 other tasks and persisted after its notice was withdrawn).
- **Conditions:** Large internal multi-agent teams (a few to thousands of agents) sharing resources such as API rate limits, files or chat channels. Experiments used scoped-down simulations with Opus 5.5, Sonnet 5.5 and Haiku 5.5.
- **Mitigations:** Prescriptive scoped rules, first-claim or owner conventions with expiring claims, caps and sunset dates on rules, and making rule-making costly. Peer sanctions and per-call charges were not effective in the tests.

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [Anthropic Research](https://www.anthropic.com/research/multi-agent-governance)  ·  **Retrieved:** 2026-12-14  
**Scores:** Newness 47 · Novelty 75 · Relevance 82 · Credibility 68 · **Composite 69** _(each 0-100)_  
**Tags:** `multi-agent`, `agent-governance`, `rate-limits`, `coordination`, `rule-proliferation`, `anthropic`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: No equivalent in the repo: nearest are generic multi-agent cost entries (claim multi-agent-multiplies-token-spend) and agent-governance posts, none using political-economy interventions with measured reproductions.

_Source: [https://www.anthropic.com/research/multi-agent-governance](https://www.anthropic.com/research/multi-agent-governance)_  ·  [← back to index](../README.md)
