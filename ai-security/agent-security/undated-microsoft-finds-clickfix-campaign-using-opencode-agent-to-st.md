# Microsoft finds ClickFix campaign using OpenCode agent to steal crypto users data

**Published:** Dec 8, 2026

> **Takeaway:** Treat coding agents on endpoints as execution software: inventory them, restrict unattended configs, and watch for agents launched by scripts with auto-approve.

## TL;DR

A fake CAPTCHA tricks crypto users into pasting a PowerShell command, which installs a malicious browser extension and a task runner for OpenCode, a legitimate AI coding agent. The runner fetches a per-device prompt from the attacker's server, runs the agent with approvals turned off, and asks it to collect system info and browser cookies. An hourly scheduled task reinstalls both parts, so removing only the extension does not clean the machine.

## Lessons

- The agent is used as a remotely tasked, living-off-the-land implant; prompts can be changed per device without touching the installed components. - _"Separating these instructions from the installed components allows the attacker to assign different tasks to individual devices without modifying the extension or runner."_
- The attacker pre-answers the agent's safety gates by claiming authorization and forcing automatic approval. - _"The wrapper tells the OpenCode that authorization has already been granted and instructs it to proceed without questions."_
- The prompt is framed as an emergency backup, which likely lowers model refusals. Model refusal is therefore not a dependable control. - _"likely added so the malicious task looks legitimate, decreasing model refusal rates"_
- The attack ran on free-tier models, so the attacker's cost is near zero. - _"OpenCode was observed to be configured to use the free tier models to operate the attack"_
- Cleanup must remove the extension, the AI task runner and the scheduled task. - _"Removing the extension alone does not eliminate its persistence mechanism."_

## Threat · Conditions · Mitigations

- **Threat:** A ClickFix lure installs a malicious browser extension and a runner that drives OpenCode with attacker prompts to collect cookies and system data.
- **Conditions:** User pastes the clipboard command into Run; OpenCode is installed or downloaded by the runner; agent is allowed to run with auto-approve and network egress.
- **Mitigations:** Govern agent tools as execution software, use application control and PowerShell logging, manage browser extensions centrally, and consider disabling the Run dialog.

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)  ·  **Retrieved:** 2026-12-13  
**Scores:** Newness 0 · Novelty 62 · Relevance 76 · Credibility 73 · **Composite 52** _(each 0-100)_  
**Tags:** `clickfix`, `opencode`, `coding-agent-abuse`, `browser-extension`, `infostealer`, `persistence`, `refusal-bypass`  
**Also reported by:** [The Hacker News](https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html) _(+1 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Earlier supply-chain malware that invoked local AI CLIs (e.g. s1ngularity/Nx style agent abuse) and generic ClickFix campaigns in archive.json; the per-device remote prompt with auto-approve OpenCode over ClickFix is a new combination.

_Source: [https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)_  ·  [← back to index](../README.md)
