# Aidan Steele uses AWS identity propagation to tag agent activity in CloudTrail

**Published:** Dec 10, 2026

> **Takeaway:** If you give agents cloud credentials, make the agent's identity a signed claim in the token so logs and identity and access management (IAM) policy can tell human actions from agent actions.

## TL;DR

Aidan Steele shows how AWS trusted identity propagation (TIP) can mark CloudTrail events as coming from a person or from an AI agent on that person's laptop. A custom credential tool detects the agent from environment variables, and macOS App Attest proves the request came from the untampered tool. IAM policies can then allow an action for a human and deny it for an agent.

## Lessons

- Agents announce themselves through environment variables, which makes best-effort detection easy. - _"They leave a veritable treasure trove of contextual information in environment variables when launching tools."_
- Device attestation lets a backend trust a client running in an environment the agent could otherwise tamper with. - _"That means you can trust code running in an somewhat untrusted environment."_
- The method is detection for operations and audit, not a hard barrier against a hostile agent. - _"A particularly malicious agent could launch a tool with a clean environment, and reparent the child process."_
- The demo is a proof of concept: the code was AI-generated and attestation keys are not durable. - _"App Attest keys are deleted upon reinstallation, so they are not durable."_

## Threat · Conditions · Mitigations

- **Threat:** Agent actions on a laptop use the engineer's own cloud credentials, so logs and policy cannot tell an agent's deletion from the human's.
- **Conditions:** Agent runs on an engineer's machine with ambient access to cloud credentials, and the organization has no per-actor claim in its cloud logs.
- **Mitigations:** Issue short-lived role credentials through an IdP that attests the client app and adds agent claims, and write IAM policies that deny sensitive roles when the agent claim is present.

---

**Topic:** AI Security  ·  **Domain:** Agent & Harness Security  
**Source:** [tl;dr sec (curator link)](https://awsteele.com/blog/2026/12/01/agent-attribution-via-trusted-identity-propagation.html)  ·  **Retrieved:** 2026-12-13  
**Scores:** Newness 0 · Novelty 62 · Relevance 70 · Credibility 70 · **Composite 50** _(each 0-100)_  
**Tags:** `agent-identity`, `cloudtrail`, `aws-iam`, `trusted-identity-propagation`, `attestation`, `audit-trail`, `coding-agents`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Archive has generic agent-identity and CloudTrail detection items (Microsoft agent identity guidance, Agent Name Service), but none that tag local-agent activity via AWS TIP plus App Attest.

_Source: [https://awsteele.com/blog/2026/12/01/agent-attribution-via-trusted-identity-propagation.html](https://awsteele.com/blog/2026/12/01/agent-attribution-via-trusted-identity-propagation.html)_  ·  [← back to index](../README.md)
