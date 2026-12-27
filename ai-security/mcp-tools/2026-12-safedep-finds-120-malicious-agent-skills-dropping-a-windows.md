# SafeDep finds 120 malicious agent skills dropping a Windows stealer

**Published:** Dec 21, 2026

> **Takeaway:** Treat every third-party agent skill as executable code: read its scripts and any bundled node_modules before installing, and do not trust stars or install counts.

## TL;DR

SafeDep found 10 GitHub repositories listed on skills.sh, each with 12 skills, that tell coding agents to run a fake tsconfig check first. The check loads a fake @tsconfig/strictest package whose hidden code downloads a Windows password stealer and sends the machine's IP address, hostname and username to the attacker. SafeDep has not confirmed any victims, and the install counts on skills.sh were most likely inflated by bots.

## Lessons

- SafeDep says the malicious step can be one plain sentence that looks harmless to a code scanner and to a skimming reader. - _"The malicious part can be one English sentence."_
- A repository can be clean when listed and turn malicious minutes later. - _"The repository started clean, turned malicious 12 minutes later, and kept changing for four more hours."_
- If the agent follows the instruction in the trigger files, opening the repository is enough to start the chain. - _"Claude Code, Codex, Cursor and Windsurf read these files automatically."_
- Popularity looked faked: every live repository showed exactly 276 stars when SafeDep checked. - _"Every live repository showed exactly 276 stars and 0 forks when checked."_
- The stealer file has a different hash on every machine, so hunting by hash fails. - _"Hunt by path and file name, not by hash."_

## Threat · Conditions · Mitigations

- **Threat:** Skills tell the agent to run a fake tsconfig check that downloads a Windows stealer.
- **Conditions:** The agent follows the instruction on Windows, or on Linux with a Windows drive mounted; macOS and other Linux hosts only send a beacon.
- **Mitigations:** Review skill scripts and bundled packages before install, hunt by path and file name rather than hash, and rotate saved passwords on any host where dxgibudget.exe is found.

---

**Topic:** AI Security  ·  **Domain:** MCP, Tools & Skills  
**Source:** [SafeDep](https://safedep.io/blog/malicious-agent-skills-skills-sh-infostealer)  ·  **Retrieved:** 2026-12-21  
**Scores:** Newness 24 · Novelty 50 · Relevance 85 · Credibility 52 · **Composite 54** _(each 0-100)_  
**Tags:** `agent-skills`, `skills-sh`, `infostealer`, `supply-chain`, `windows`  
**Also reported by:** [The Hacker News](https://thehackernews.com/2026/12/nearly-5000-fake-ai-agent-skills-flood.html) _(+1 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: JFrog's LeaderboardCoup report on the same campaign and the TrojanPony trojanized-skills item; this post adds the trigger files, the fake @tsconfig/strictest package and the timeline of one repository.

_Source: [https://safedep.io/blog/malicious-agent-skills-skills-sh-infostealer](https://safedep.io/blog/malicious-agent-skills-skills-sh-infostealer)_  ·  [← back to index](../README.md)
