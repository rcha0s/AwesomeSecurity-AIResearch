# Aidan Steele tags laptop agent activity in CloudTrail via AWS identity propagation

**Published:** Dec 10, 2026

> **Takeaway:** You can separate human from agent AWS activity in CloudTrail today, and write IAM policies that deny agents sensitive roles, but only as best-effort control.

## TL;DR

Steele uses AWS enhanced trusted identity propagation (TIP) so CloudTrail records show whether a call came from an engineer or from an AI agent on that engineer's laptop. A custom identity provider (IdP) adds OpenID Connect claims for agent name, session and device. Agents are spotted from the environment variables they set, and macOS App Attest is used to trust the client. The demo is best-effort, was AI-generated and is not hardened.

## Lessons

- Agents announce themselves through environment variables, so a credential helper can tag sessions and carry the agent session ID into audit logs. - _"They leave a veritable treasure trove of contextual information in environment variables when launching tools."_
- Detection on the endpoint is only trustworthy if the client is attested, otherwise a subverted helper can lie; App Attest is the proposed answer. - _"That means you can trust code running in an somewhat untrusted environment."_
- Environment-based detection is bypassable by a hostile agent, so use it for operations and attribution, not as a hard boundary. - _"AI agent detection is best-effort. A particularly malicious agent could launch a tool with a clean environment, and reparent the child process."_
- Cached credentials should be bound to hardware-held keys so an agent on the same machine cannot simply read them. - _"Credentials cached on-disk are encrypted using another key stored in the Secure Enclave"_
- Attestation keys are not durable in the demo; a real deployment needs device management attestation. - _"App Attest keys are deleted upon reinstallation, so they are not durable."_

## Threat · Conditions · Mitigations

- **Threat:** Cloud audit logs cannot tell an engineer's own API calls from calls made by an AI agent acting with the same laptop credentials, so incidents such as a deleted S3 bucket cannot be traced to an agent session.
- **Conditions:** Agents running on engineer laptops with local AWS credentials; agent detection relies on environment variables; the demo uses macOS App Attest and a self-built identity provider.
- **Mitigations:** Vend credentials through an attested helper that adds agent claims via trusted identity propagation, use IAM policies that deny agent-tagged requests for sensitive roles, bind cached credentials to Secure Enclave keys, and use MDM device attestation in production.

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [tl;dr sec (curator link)](https://awsteele.com/blog/2026/12/01/agent-attribution-via-trusted-identity-propagation.html)  ·  **Retrieved:** 2026-12-10  
**Scores:** Newness 58 · Novelty 60 · Relevance 70 · Credibility 70 · **Composite 64** _(each 0-100)_  
**Tags:** `agent-identity`, `cloudtrail`, `aws`, `trusted-identity-propagation`, `attribution`, `app-attest`, `oidc`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: data/product-security.json 'Hunt ARTEX-style agent activity in CloudTrail' and data/ai-security.json 'Check that agent traffic is attributable and enforced in two places'; AWS's own trusted identity propagation announcement. Neither covers local agent tagging with attestation.

_Source: [https://awsteele.com/blog/2026/12/01/agent-attribution-via-trusted-identity-propagation.html](https://awsteele.com/blog/2026/12/01/agent-attribution-via-trusted-identity-propagation.html)_  ·  [← back to index](../README.md)
