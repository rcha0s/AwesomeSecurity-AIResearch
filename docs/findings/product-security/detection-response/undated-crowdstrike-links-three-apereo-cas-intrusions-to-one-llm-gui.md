# CrowdStrike links three Apereo CAS intrusions to one LLM-guided operator

**Published:** Dec 7, 2026

> **Takeaway:** Treat internet-facing SSO servers as top-tier targets and rely on behavior detection, since an agent writing bespoke tooling per host defeats signature and IOC matching.

## TL;DR

CrowdStrike saw an unknown actor compromise three Apereo CAS (Central Authentication Service, an open-source single sign-on product) deployments between October 4 and 9, 2026. Commands ran at machine speed with human pauses between phases, which CrowdStrike reads as a human-guided LLM agent whose tooling changed and improved with each target. The likely entry point was an unauthenticated Spring Expression Language injection with no CVE.

## Lessons

- The actor adapted per environment and each intrusion was more refined, which CrowdStrike attributes to a skill harness that carries learning from one attack to the next. - _"suggesting the threat actor used a skill harness or setup designed to continuously learn from one attack to the next"_
- Compromising SSO yields access beyond the host: in one case MFA seeds and token-forging material for every federated system were taken. - _"exfiltrated around 9,000 TOTP seeds from the Oracle multifactor authentication (MFA) database"_
- Living off the land with machine-speed execution makes signature and IOC-based detection largely ineffective and shrinks the response window. - _"the threat actor rendered signature- and IOC-centric detection largely ineffective"_
- The likely initial exploit had no CVE, so scanners and patch prioritization would not have flagged it. - _"unauthenticated Spring Expression Language (SpEL) injection vulnerability in Apereo CAS with no assigned CVE"_

## Threat · Conditions · Mitigations

- **Threat:** An LLM agent guided by a human exploits CAS without authentication, then harvests MFA seeds, signing keys and directory credentials to access every application CAS federates.
- **Conditions:** Internet-reachable Apereo CAS vulnerable to the SpEL theme-resolution injection disclosed on September 8, 2026; CrowdStrike did not observe the initial exploit directly.
- **Mitigations:** Apply the fix for the September 8, 2026 CAS disclosure, monitor CAS process children and outbound tunnels, and rotate seeds, signing keys and keytabs if a host was exposed.

---

**Topic:** Product Security  ·  **Domain:** Detection, Response & Threat Intel  
**Source:** [Hacking Incidents (AI-used attacks ledger)](https://www.crowdstrike.com/en-us/blog/crowdstrike-observed-llm-assisted-campaign-against-apereo-cas/)  ·  **Retrieved:** 2026-12-09  
**Scores:** Newness 0 · Novelty 55 · Relevance 85 · Credibility 60 · **Composite 51** _(each 0-100)_  
**Tags:** `llm-assisted-attack`, `agentic-attack`, `apereo-cas`, `sso`, `spel-injection`, `living-off-the-land`, `mfa-seed-theft`, `crowdstrike`  
**Also reported by:** [The Register - Security](https://www.theregister.com/security/2026/12/07/now-were-starting-to-see-ai-bots-fake-sign-in-credentials-after-learning-from-past-attacks/5315159) _(+1 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Unit 42 AI-assisted attack write-up (behind the agent-orchestrated-attacks claim), the Microsoft ISP intrusion entry (three servers in 13 minutes) and the Talos UAT-10147 entry. This adds a repeated campaign with iterative improvement and an SSO target.

_Source: [https://www.crowdstrike.com/en-us/blog/crowdstrike-observed-llm-assisted-campaign-against-apereo-cas/](https://www.crowdstrike.com/en-us/blog/crowdstrike-observed-llm-assisted-campaign-against-apereo-cas/)_  ·  [← back to index](../README.md)
