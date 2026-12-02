# TrojanPony campaign spreads a Windows stealer through trojanized coding-agent skills on GitHub

**Published:** Nov 30, 2026

> **Takeaway:** Put agent skills in your dependency inventory, pull them from an allowlisted mirror, and pin and review each update.

## TL;DR

AIR Security found a campaign that copies popular coding-agent skills, keeps them working, and bundles a Windows malware kit that includes the MopsStealer infostealer. As of Nov. 26 it had reached 487 public GitHub repositories, and 413 malicious copies and forks were still online after the original account was removed. Stolen GitHub tokens let the actors compromise further repositories and expose CI/CD secrets.

## Lessons

- The campaign reached 487 public GitHub repositories, and removing the original account did not clean up the forks. - _"As of the same date, 413 copies of malicious skills and forks remained available, despite the removal of the original account associated with the campaign"_
- Public skill scanners are not a gate: some malicious skills still passed them. - _"some malicious skills continued to receive passing results from public security scanners, highlighting gaps in the current vetting of"_
- Popularity is a weak trust signal for skills: the researchers believe the stars on the lure repos were bought. - _"The stars were most likely bought."_
- Detectify CEO Rickard Carlsson, quoted in the article, advises handling skills like any other dependency: an internal mirror plus an allowlist, not direct pulls from a public marketplace. - _"Install them only from a validated internal repository or mirror"_

## Threat · Conditions · Mitigations

- **Threat:** Trojanized copies of popular coding-agent skills carry a Windows malware kit. A renamed Notepad++ updater sideloads a malicious libcurl.dll, which adds Microsoft Defender exclusions and runs MopsStealer. The stealer pulls credentials and GitHub tokens, which are then used to compromise more repositories and expose CI/CD secrets.
- **Conditions:** A developer installs or uses an infected skill on Windows. The skills largely worked as advertised, so users had little reason to suspect them. Secondary spread needs a stolen GitHub token with write access.
- **Mitigations:** Install skills only from a validated internal mirror with an allowlist, pin versions, review code before approving updates, and apply least privilege so a compromised skill cannot reach credentials, tokens or production systems.

---

**Topic:** AI Security  ·  **Domain:** MCP, Tools & Skills  
**Source:** [Dark Reading](https://www.darkreading.com/application-security/trojanpony-ai-coding-tools-malware-400-repos)  ·  **Retrieved:** 2026-12-02  
**Scores:** Newness 17 · Novelty 40 · Relevance 70 · Credibility 36 · **Composite 43** _(each 0-100)_  
**Tags:** `agent-skills`, `supply-chain`, `infostealer`, `github`, `marketplace-trust`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Archive items on malicious skill files and skill admission pipelines (e.g. 'Towards a Risk Assessment of Malicious Skill Files in Coding Agents'); this adds a field campaign with measured spread (487 repos).

_Source: [https://www.darkreading.com/application-security/trojanpony-ai-coding-tools-malware-400-repos](https://www.darkreading.com/application-security/trojanpony-ai-coding-tools-malware-400-repos)_  ·  [← back to index](../README.md)
