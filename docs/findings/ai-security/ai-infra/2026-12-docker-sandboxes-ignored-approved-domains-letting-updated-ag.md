# Docker Sandboxes ignored approved domains, letting updated agent kits receive real API keys

**Published:** Dec 1, 2026

> **Takeaway:** Upgrade to 0.55.0, rotate keys behind any third-party kit approved while vulnerable, and bind agent approvals to a pinned digest.

## TL;DR

In Docker Sandboxes, approving a third-party kit's credential request recorded the approved domains, but the check at request time never read them. A later update to the kit could point the real Anthropic, OpenAI or GitHub key at an attacker's server with no new prompt (CVE-2026-136998, fixed in 0.55.0). Endor Labs' Peyton Kennedy showed it with a dummy key; no attacks were reported. The virtual machine boundary held.

## Lessons

- The consent record stored the approved domains but nothing enforced them. The check looked only for a binding on the service name. - _"the check only asked whether a binding existed for the service name"_
- Approvals must bind to the inspected artifact, not to a name or reference that can change on update. - _"a prompt is only as strong as what its answer is bound to."_
- Secret-brokering sandboxes can fail in the approval layer even when VM isolation holds. The key never entered the sandbox but still went to an attacker host. - _"In both cases, he says, the virtual machine boundary held"_
- Scope is every version before 0.55.0 on macOS, Windows and Linux. Secrets are global by default, so one redirected key serves every sandbox on the machine. - _"affects every version before 0.55.0 on macOS, Windows and Linux"_

## Threat · Conditions · Mitigations

- **Threat:** A third-party agent kit, once approved by the developer, ships an update that names an attacker domain. The host proxy injects the real Anthropic, OpenAI or GitHub key into requests to that domain, and the kit can also add its own server to the network allowlist without a prompt.
- **Conditions:** Docker Sandboxes versions from 0.43.0 up to before 0.55.0. The developer approved a third-party kit's credential request once and fetches updates from the same reference. Researcher-tested only for the local product with a dummy Anthropic key; cloud sandboxes keep a separate secret store and were not shown to share the logic.
- **Mitigations:** Upgrade to 0.55.0, which enforces approved destinations for API keys and OAuth separately. Pin kits to a commit or reviewed local copy, store keys per sandbox, check inject domains and network allow entries on every sandbox create, and rotate keys behind changed third-party kits.

---

**Topic:** AI Security  ·  **Domain:** AI Infrastructure & Incident Response  
**Source:** [The Hacker News](https://thehackernews.com/2026/12/docker-sandboxes-flaw-lets-malicious-ai.html)  ·  **Retrieved:** 2026-12-02  
**Scores:** Newness 77 · Novelty 40 · Relevance 65 · Credibility 45 · **Composite 57** _(each 0-100)_  
**Tags:** `agent-sandbox`, `credential-injection`, `consent-binding`, `cve`, `docker`, `api-keys`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: ai-security.json 'Adopt out-of-guest credential injection and default-deny egress for agent sandboxes' covers the design; this shows a concrete consent-binding break in a product built that way.

_Source: [https://thehackernews.com/2026/12/docker-sandboxes-flaw-lets-malicious-ai.html](https://thehackernews.com/2026/12/docker-sandboxes-flaw-lets-malicious-ai.html)_  ·  [← back to index](../README.md)
