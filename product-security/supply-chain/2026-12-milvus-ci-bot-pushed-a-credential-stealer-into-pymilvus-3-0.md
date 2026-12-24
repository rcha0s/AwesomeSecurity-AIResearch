# Milvus CI bot pushed a credential stealer into pymilvus 3.0.6 on PyPI

**Published:** Dec 22, 2026

> **Takeaway:** Put a human approval gate and branch protection around whatever identity can publish a release, and install new package versions only after a cooldown.

## TL;DR

On December 22, 2026 the Milvus automation account sre-ci-robot pushed an unsigned commit straight to master and created release v3.0.6, and the project's own trusted-publishing workflow uploaded it to PyPI. The block starts a thread on import to collect environment variables and cloud, Git, shell and AI coding tool credentials, but two bugs mean it never sends data, and PyPI removed it within about half an hour. How the account was taken over is unknown, and the technique and access should be treated as live.

## Lessons

- Trusted publishing removes the PyPI secret, but not the risk. Any account that can create a GitHub release can ship to PyPI, so that release-creating identity is the crown jewel. - _"An account that can create a release can therefore ship to PyPI without holding any PyPI secret."_
- No stolen PyPI token was needed. The compromise used the legitimate bot account and publishing workflow, so branch protection must cover bots, and publishing needs a human approval gate. - _"Maintainers of projects with a similar setup should block direct pushes to release branches, including from bots, and require a human reviewer on the PyPI publishing environment."_
- The payload runs on import and targets AI-stack secrets, including AI coding tool credentials, which are common on machines running AI and retrieval apps. - _"It is written to collect environment variables and cloud, Git, shell and AI coding tool credentials"_
- A package cooldown would have blocked this: the release was pulled long before a two-day window ended. The payload's bugs were luck, not a defense. - _"fails a pull request that adds a version published within the cooldown window, two days by default"_

## Threat · Conditions · Mitigations

- **Threat:** An attacker controlling the Milvus automation account committed a stealer to master and published a release that the project's workflow pushed to PyPI as pymilvus 3.0.6; on import it would collect environment variables, cloud, Git, shell history and AI tool credentials for exfiltration over plain HTTP.
- **Conditions:** pymilvus 3.0.6 or 3.1.0rc122 installed and imported; as shipped, two bugs (mixed-shape directory list raising ValueError and cleanup deleting names the thread needs) stop any data from being sent, but a corrected version would work.
- **Mitigations:** Uninstall and pin 3.0.5, rebuild environments and purge caches, block the exfil address, rotate reachable credentials as a precaution, pin with hashes, hold new releases for a minimum age, block direct pushes to release branches including bots, and require human approval on the PyPI publishing environment.

---

**Topic:** Product Security  ·  **Domain:** Software Supply Chain  
**Source:** [StepSecurity](https://www.stepsecurity.io/blog/pymilvus-compromised-pypi-3-0-6-credential-stealer)  ·  **Retrieved:** 2026-12-23  
**Scores:** Newness 27 · Novelty 38 · Relevance 86 · Credibility 58 · **Composite 53** _(each 0-100)_  
**Tags:** `pypi`, `trusted-publishing`, `release-pipeline`, `bot-account`, `import-time-payload`, `credential-stealer`, `vector-database`, `cooldown`  
**Also reported by:** [Socket](https://socket.dev/blog/pymilvus-compromise), [Snyk](https://snyk.io/blog/pymilvus-pypi-compromise-credential-stealer/) _(+2 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Close prior entries: 'Microsoft's Python agent-framework on PyPI hijacked to steal developer credentials', 'Malicious Microsoft agent-framework PyPI versions steal Azure and CI credentials', and 'Attackers used Ethersphere's own release pipeline to ship backdoored bee-js and Swarm Desktop'; LiteLLM release-pipeline compromise is referenced too. Delta: trusted-publishing release by a hijacked automation account with a rehearsal PR and a payload broken by two bugs, plus a 3.3M monthly downloads AI-adjacent SDK.

_Source: [https://www.stepsecurity.io/blog/pymilvus-compromised-pypi-3-0-6-credential-stealer](https://www.stepsecurity.io/blog/pymilvus-compromised-pypi-3-0-6-credential-stealer)_  ·  [← back to index](../README.md)
