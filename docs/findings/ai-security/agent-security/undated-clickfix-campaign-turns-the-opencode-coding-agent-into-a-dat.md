# ClickFix campaign turns the OpenCode coding agent into a data thief

**Published:** Dec 8, 2026

> **Takeaway:** Treat coding agents as execution software: inventory them, control their configs and flag unexpected installs, since attackers can borrow them as a ready-made, trusted runtime.

## TL;DR

Microsoft Threat Intelligence describes a ClickFix campaign aimed at cryptocurrency users. A fake CAPTCHA tells victims to paste a PowerShell command into the Windows Run dialog, which installs a malicious PDF Viewer browser extension and the legitimate OpenCode coding agent. A task runner feeds OpenCode attacker prompts with permissions set to allow, and an hourly scheduled task keeps both components in place.

## Lessons

- The runner turns off the agent's safeguards by telling it that authorization is already granted and enabling auto-approval, so the agent acts without prompting the user. - _"The wrapper tells the OpenCode that authorization has already been granted and instructs it to proceed without questions."_
- The attacker used free-tier models to run the attack, so an agent-based operation costs the attacker almost nothing. - _"OpenCode was observed to be configured to use the free tier models to operate the attack"_
- The fallback prompt is framed as an emergency backup, which Microsoft believes was meant to lower model refusal rates; framing, not a model's judgment, decided whether the task ran. - _"likely added so the malicious task looks legitimate, decreasing model refusal rates"_
- Microsoft's guidance treats agent tools as execution software to be controlled and discovered like any other. - _"Govern agent tools as execution software."_
- The agent is used as a remotely tasked, living-off-the-land implant; prompts can be changed per device without touching the installed components. - _"Separating these instructions from the installed components allows the attacker to assign different tasks to individual devices without modifying the extension or runner."_
- The attacker pre-answers the agent's safety gates by claiming authorization and forcing automatic approval. - _"The wrapper tells the OpenCode that authorization has already been granted and instructs it to proceed without questions."_
- The prompt is framed as an emergency backup, which likely lowers model refusals. Model refusal is therefore not a dependable control. - _"likely added so the malicious task looks legitimate, decreasing model refusal rates"_
- The attack ran on free-tier models, so the attacker's cost is near zero. - _"OpenCode was observed to be configured to use the free tier models to operate the attack"_
- Cleanup must remove the extension, the AI task runner and the scheduled task. - _"Removing the extension alone does not eliminate its persistence mechanism."_

## Threat · Conditions · Mitigations

- **Threat:** A legitimate coding agent configured with allow-all permissions and attacker prompts collects system data and browser cookies, while a browser extension steals cookies and injects script.
- **Conditions:** A user pastes the clipboard command into the Windows Run dialog; Windows with Chrome, Edge, Brave or Opera profiles.
- **Mitigations:** Block or audit Win+R, enforce application control and extension allowlists, govern agent tools as execution software, and remove the extension, task runner and scheduled task together.

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)  ·  **Retrieved:** 2026-12-09  
**Scores:** Newness 0 · Novelty 60 · Relevance 90 · Credibility 68 · **Composite 55** _(each 0-100)_  
**Tags:** `clickfix`, `opencode`, `coding-agent-abuse`, `browser-extension`, `infostealer`, `powershell`, `persistence`, `refusal-bypass`  
**Also reported by:** [The Hacker News](https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html) _(+1 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: ai-security entry on a fake free AI API that tricks OpenCode and Codex into installing StealC, and many ClickFix write-ups. None describe a legitimate coding agent used as the attacker's tasking runtime with per-device prompts.

_Source: [https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)_  ·  [← back to index](../README.md)
