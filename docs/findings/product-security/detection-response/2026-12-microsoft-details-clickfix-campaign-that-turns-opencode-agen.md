# Microsoft details ClickFix campaign that turns OpenCode agent into data stealer

**Published:** Dec 8, 2026

> **Takeaway:** Treat any coding agent that appears outside your approved install path as potential attacker tooling, and hunt for it like other remote-execution software.

## TL;DR

Microsoft Threat Intelligence describes a ClickFix campaign (a fake CAPTCHA that tells the user to paste a command into the Windows Run dialog) aimed at cryptocurrency users. It installs a malicious browser extension and also downloads OpenCode, a legitimate AI coding agent, then runs attacker-supplied prompts on the device with all permissions set to allow. An hourly scheduled task reinstalls both parts, so removing only the extension does not clean the machine.

## Lessons

- The attacker keeps the task prompt on a remote server, so each device can be given different instructions without changing any installed file. File hashes of the runner say little about what the agent does. - _"Separating these instructions from the installed components allows the attacker to assign different tasks to individual devices without modifying the extension or runner."_
- The fallback prompt uses a fake emergency-backup pretext that says authorization is already granted and tells the agent not to ask questions. Microsoft thinks this framing is meant to lower model refusal rates. - _"It claims that system failure is imminent, presents the backup as already authorized, and directs the agent to proceed without asking questions or stopping."_
- Cleanup must remove every persistence piece (extension, task runner, scheduled task) and then check whether sessions or credentials were exposed. - _"Removing the extension alone does not eliminate its persistence mechanism."_
- The installer pulls the extension from a GitHub repository without pinning a hash or commit, so the attacker can push a new version at the next hourly run. - _"The extension archive is not pinned to a specific hash or commit, so the repository can supply an updated package during a later maintenance pass."_

## Threat · Conditions · Mitigations

- **Threat:** A fake CAPTCHA gets the user to run PowerShell, which installs a browser extension (cookies, history, screenshots, form fields, remote script injection) and an OpenCode task runner that copies Chrome and Edge cookie databases and uploads them. A retained second prompt asks for wallet files, seed phrases, private keys and two-factor secrets, but Microsoft did not see it used.
- **Conditions:** The user pastes the clipboard command into the Windows Run dialog; Chrome, Edge, Brave or Opera profiles are present; script execution and unpacked extension installs are not blocked; outbound access to the attacker's server and GitHub is allowed.
- **Mitigations:** Teach users to reject command-based verification, restrict scripts and executables with Application Control or AppLocker, enable PowerShell script-block logging, centrally manage browser extensions and block developer-mode installs, govern agent tools as execution software, and remove the extension, task runner and scheduled task together before checking for exposed sessions and credentials.

---

**Topic:** Product Security  ·  **Domain:** Detection, Response & Threat Intel  
**Source:** [Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)  ·  **Retrieved:** 2026-12-10  
**Scores:** Newness 58 · Novelty 55 · Relevance 70 · Credibility 83 · **Composite 65** _(each 0-100)_  
**Tags:** `clickfix`, `ai-coding-agent`, `opencode`, `browser-extension`, `persistence`, `infostealer`, `windows`, `social-engineering`  
**Also reported by:** [BleepingComputer](https://www.bleepingcomputer.com/news/security/clickfix-attacks-install-opencode-ai-agent-to-steal-victims-data/), [The Hacker News](https://thehackernews.com/2026/12/hackers-turn-opencode-ai-coding-agent.html), [SafeDep](https://safedep.io/blog/github-clickfix-cheat-campaign) _(+3 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: ClickFix and fake-installer write-ups are common, including the fake AI installer entry already in data/product-security.json. Delta here: the attacker installs a legitimate local coding agent and uses it as a prompt-driven payload runner on free-tier models, instead of shipping a fixed stealer script.

_Source: [https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)_  ·  [← back to index](../README.md)
