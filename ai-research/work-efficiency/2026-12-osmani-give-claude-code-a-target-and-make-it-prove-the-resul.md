# Osmani: give Claude Code a target and make it prove the result

**Published:** Dec 25, 2026

> **Takeaway:** Hand over an outcome with a number, then have a second agent try to break the answer before you read it.

## TL;DR

Addy Osmani of the Claude Code team lists 12 ways to hand Claude bigger jobs. The core advice is to state the outcome and a number to hit, teach Claude to run the app itself, and have a second, fresh subagent try to disprove the first one's findings. In his demo, a slow export went from about 3.2 seconds to about 40 milliseconds with the same output. The examples are small demo projects run by the vendor's own staff, not a controlled test.

## Lessons

- Give the goal and a measurable target, and leave the steps to the agent. - _"In our example project, the CSV export below took about 3.2 seconds. Claude analyzed it, discovered three bottlenecks, and optimized it to take about 40 milliseconds, while verifying that the output was the same."_
- Send findings to a fresh subagent whose job is to prove them wrong by running the code. - _"Have one subagent list everything wrong with server.js. Then have a second, fresh subagent try to prove each finding wrong by running the code. Show me only the ones that survive, with what you ran."_
- Passing tests do not show that the app starts, so teach the agent to launch it. - _"The fact that tests pass does not mean your application actually starts."_
- Clean up CLAUDE.md when you change models, using the built-in audit. - _"You should clean up your CLAUDE.md periodically, at least when switching to a new model. Use the /doctor prompt-audit CLAUDE.md command to see which lines would be deleted or rewritten, and why. Nothing will change until you approve."_

---

**Topic:** AI Research  ·  **Domain:** Work Efficiency  
**Source:** [Addy Osmani on X](https://x.com/addyosmani/status/2136723307953262903)  ·  **Retrieved:** 2026-12-27  
**Scores:** Newness 21 · Novelty 60 · Relevance 84 · Credibility 55 · **Composite 57** _(each 0-100)_  
**Tags:** `claude-code`, `coding-agents`, `verification`, `subagents`, `software-factory`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: The pool holds Osmani's note on a verify skill for end-to-end tests; this adds outcome targets, a disproving subagent and stop-hook limits.

_Source: [https://x.com/addyosmani/status/2136723307953262903](https://x.com/addyosmani/status/2136723307953262903)_  ·  [← back to index](../README.md)
