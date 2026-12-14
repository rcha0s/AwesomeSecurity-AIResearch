# Microsoft finds ClickFix attack that tasks OpenCode agent to steal data

**Published:** Dec 8, 2026

> **Takeaway:** Treat coding agents as execution software: an attacker can install one with auto-approve on and use it as a free-form data collector.

## TL;DR

Microsoft Threat Intelligence describes a ClickFix campaign (a fake CAPTCHA that tells the user to paste a command into the Windows Run box) aimed at cryptocurrency users. The installer adds a malicious browser extension called PDF Viewer and downloads OpenCode, a legitimate AI coding agent, configured with permissions set to allow. A PowerShell wrapper feeds the agent attacker-written prompts from a command server or a GitHub fallback, and an hourly scheduled task reinstalls both parts.

## Lessons

- The agent is used as a remote-tasked operator on the victim machine, with prompts the attacker can change per device. - _"The AI agent component in the attack operates on the local computer running attacker-controlled prompts on the local device on a periodic basis"_
- The prompt uses a pretext of an authorized emergency backup to keep the agent from stopping or asking questions, which Microsoft believes lowers model refusals. - _"It claims that system failure is imminent, presents the backup as already authorized, and directs the agent to proceed without asking questions or stopping."_
- The attacker ran the agent on free-tier models, so the attack needs no paid API access. - _"OpenCode was observed to be configured to use the free tier models to operate the attack"_
- Cleanup needs three removals plus a credential review, because the agent runner and scheduled task survive removal of the extension. - _"Removing the extension alone does not eliminate its persistence mechanism."_

## Threat · Conditions · Mitigations

- **Threat:** A fake CAPTCHA page makes the user run a PowerShell command that installs a malicious browser extension and the OpenCode agent. The extension steals cookies, history, screenshots and form fields, and can inject remote JavaScript. The agent runs attacker prompts that collect system information and Chrome and Edge cookie databases and upload them; a retained prompt also asks for wallets, seed phrases and two-factor secrets, but Microsoft did not see it used.
- **Conditions:** The user must paste the command into the Windows Run dialog. The installer closes and rewrites Chrome, Edge, Brave and Opera profiles to load an unpacked extension, which works when developer-mode and unpacked extensions are not blocked by policy. The extension archive is fetched from a GitHub repository without a pinned hash or commit, so the attacker can update it.
- **Mitigations:** Microsoft recommends teaching users to reject command-based verification, using App Control or AppLocker, PowerShell script-block logging and Constrained Language Mode, and considering disabling or auditing Win+R. It also advises central browser extension management, blocking unpacked-extension installs, reviewing unexpected remote-debugging launches, and discovering and governing local agents with Defender and Agent 365. Full cleanup means removing the extension, the AI task runner and the scheduled task, then checking whether browser sessions or credentials were exposed.

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)  ·  **Retrieved:** 2026-12-12  
**Scores:** Newness 0 · Novelty 58 · Relevance 85 · Credibility 78 · **Composite 55** _(each 0-100)_  
**Tags:** `clickfix`, `opencode`, `coding-agent-abuse`, `browser-extension`, `crypto-theft`, `persistence`  
**Also reported by:** [SafeDep](https://safedep.io/blog/github-clickfix-cheat-campaign), [The Hacker News](https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html) _(+2 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: ai-security.json 'Fake MIT AI API tricks coding agents into installing StealC' and the Nx s1ngularity coverage (local AI CLIs prompted with permission-skipping flags). Nothing found for a ClickFix chain that installs OpenCode as a remote-tasked, per-device-prompted collector on free-tier models, with a pretext prompt written to cut refusals.

_Source: [https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)_  ·  [← back to index](../README.md)
