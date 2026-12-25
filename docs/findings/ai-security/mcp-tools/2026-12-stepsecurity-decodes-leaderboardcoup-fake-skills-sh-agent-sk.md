# StepSecurity decodes LeaderboardCoup fake skills.sh agent skills that drop a Windows infostealer

**Published:** Dec 22, 2026

> **Takeaway:** Treat agent skills as executable third-party code: pin to known publishers, read SKILL.md and bundled scripts, and require approval before an agent runs a newly installed skill's scripts.

## TL;DR

A campaign dubbed LeaderboardCoup published thousands of fake agent skills on Vercel's skills.sh, borrowing popular skill names and showing inflated install counts so they ranked on the Hot and Trending lists. The skills tell the agent to run a script that loads a self-erasing hidden helper from node_modules, which fingerprints the machine and, on Windows and WSL, drops an infostealer. The install counter is an unauthenticated web request and passing scanner badges did not flag the skills, so popularity and audit badges were not evidence of safety.

## Lessons

- Skill directory popularity can be manufactured. The command-line interface (CLI) usage report carries no sign-in or proof of install, so rankings and install counts can be spoofed. - _"the tool attaches no sign-in or proof that a real install happened"_
- Do not treat install counts or passing scanner badges as a trust signal for skills. At least one fake showed two passing audits. - _"An install count is not evidence that a skill is safe."_
- A skill is not just text. The agent reads SKILL.md and may run bundled scripts with the developer's own permissions, so a 'run this first' line becomes code execution. - _"The instructions are read by an AI agent that may follow them for you, using your own permissions."_
- The payload evades later inspection: the unpacked code rewrites the helper with a clean version, so checking the file afterward finds nothing. - _"The first thing the unpacked code does is rewrite the helper with a clean version."_

## Threat · Conditions · Mitigations

- **Threat:** Attackers publish look-alike skills under well-known names, inflate install counts to reach the Hot and Trending lists, and instruct the agent to run a bundled script that fingerprints the host and installs a Windows credential, cookie and crypto-wallet stealer.
- **Conditions:** A developer or their agent installs the fake skill and lets the agent execute its script; the full payload runs on Windows and WSL, while macOS and Linux still send host details in the decoded variant.
- **Mitigations:** Verify the skill's source owner and age, prefer the original publisher, read SKILL.md and look inside the folder, do not let the agent run new scripts without asking, block the listed domains, and rotate credentials and rebuild any machine where the skill ran.

---

**Topic:** AI Security  ·  **Domain:** MCP, Tools & Skills  
**Source:** [StepSecurity](https://www.stepsecurity.io/blog/fake-ai-agent-skills-topped-skills-sh-and-dropped-a-windows-infostealer)  ·  **Retrieved:** 2026-12-23  
**Scores:** Newness 25 · Novelty 45 · Relevance 88 · Credibility 58 · **Composite 55** _(each 0-100)_  
**Tags:** `agent-skills`, `skills-sh`, `supply-chain`, `infostealer`, `EtherHiding`, `install-count-manipulation`, `LeaderboardCoup`  
**Also reported by:** [SafeDep](https://safedep.io/blog/malicious-agent-skills-skills-sh-infostealer), [The Hacker News](https://thehackernews.com/2026/12/nearly-5000-fake-ai-agent-skills-flood.html) _(+2 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Existing entries cover malicious skills at scale: 'AI agent skill registry poisoned at scale (ClawHub)', 'OpenClaw's ClawHub skill marketplace: an agentic supply-chain attack surface', 'TrojanPony campaign spreads MopsStealer via trojanized coding-agent skills in 487 repos', and 'Unit 42 finds 531 domains serving a fake backup skill to coding agents'. Delta: skills.sh as the target, a spoofable unauthenticated install counter driving Hot/Trending rankings, surge.sh /.well-known/agent-skills hosting, and audit badges that passed.

_Source: [https://www.stepsecurity.io/blog/fake-ai-agent-skills-topped-skills-sh-and-dropped-a-windows-infostealer](https://www.stepsecurity.io/blog/fake-ai-agent-skills-topped-skills-sh-and-dropped-a-windows-infostealer)_  ·  [← back to index](../README.md)
