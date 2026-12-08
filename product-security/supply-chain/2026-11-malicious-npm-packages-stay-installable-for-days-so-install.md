# Malicious npm packages stay installable for days, so install-time layers must hold

**Published:** Nov 30, 2026

> **Takeaway:** Do not rely on advisories, takedowns or provenance: add a version cooldown, sandbox install scripts, and strip credentials from the install environment.

## TL;DR

SafeDep summarizes Databricks Threat Research's study of about 5,400 malicious npm packages published December 2025 to October 2026. Advisories and takedowns take days to weeks, and compromised legitimate packages are only 7% of the set but over 99% of downloads. SafeDep argues for three install-time layers (threat intel, a two-day cooldown, an OS sandbox) and lists each layer's gaps. It is a vendor post promoting its own tools.

## Lessons

- Takedown is slow: npm removed only 40% of attacker-created packages, with a 7.1-day median, and 16% were still installable at check time. - _"npm took down 40% of the attacker-created packages, at a median of 7.1 days."_
- Download risk sits in hijacked packages, not in fakes. Attacker-created packages are 89% of the set but 0.2% of downloads. - _"Compromised legitimate packages were 7% of the set but received over 99% of the downloads."_
- A two-day cooldown would have covered most of the sampled releases. This is SafeDep's own sample of 26 established-package compromises. - _"For 23 of these 26 releases, a malicious verdict was on record before the default two-day cooldown ended."_
- Provenance is not assurance: most malicious packages published through trusted publishing are compromises, per Databricks. - _"treat trusted publishing as provenance, not assurance"_

## Threat · Conditions · Mitigations

- **Threat:** Malicious npm packages, mostly new fakes plus hijacked legitimate packages, steal cloud keys, SSH keys, .env files, AI developer credentials and npm tokens. The code often runs at import time, and 38% of the packages talk to legitimate services such as Cloudflare Workers, Telegram, Discord or blockchain nodes.
- **Conditions:** A developer or CI job installs a version during the publish-to-removal window. Gaps in SafeDep's own defenses: npm tokens stay readable, a lockfile install from a resolved tarball URL skips the cooldown, and the Linux Bubblewrap fallback skips deny rules for paths that do not exist yet. The 26-release cooldown sample is SafeDep's own.
- **Mitigations:** Keep a cooldown on new versions, run installs in an OS sandbox with credential paths and variables denied, set network_mode to enforce, flag new or unpopular packages and added install scripts in pull requests, and use short-lived job-scoped CI credentials.

---

**Topic:** Product Security  ·  **Domain:** Software Supply Chain  
**Source:** [SafeDep](https://safedep.io/blog/npm-malware-window-databricks-5400-packages)  ·  **Retrieved:** 2026-12-02  
**Scores:** Newness 12 · Novelty 30 · Relevance 70 · Credibility 48 · **Composite 40** _(each 0-100)_  
**Tags:** `npm`, `supply-chain`, `dependency-cooldown`, `install-sandbox`, `trusted-publishing`, `malicious-packages`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: archive.json 'A One-Week Dependency Cooldown Produces Outsized Supply-Chain Protection for Minimal Developer Friction' and ai-security.json 'Route agent installs through a cooldown gate'; this adds the Databricks window measurements and a layered mapping.

_Source: [https://safedep.io/blog/npm-malware-window-databricks-5400-packages](https://safedep.io/blog/npm-malware-window-databricks-5400-packages)_  ·  [← back to index](../README.md)
