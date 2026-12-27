# CircleCI MCP server run_evaluation_tests tool allows shell command injection

**Published:** Dec 9, 2026

> **Takeaway:** Upgrade @circleci/mcp-server-circleci to 0.16.1 or later, keep request tokens required, and treat MCP tool arguments as untrusted input to any shell or CI config.

## TL;DR

GHSA-m9x7-h9px-p447 (CVE-2026-95856, CVSS v4 9.5) affects @circleci/mcp-server-circleci before 0.16.1. The run_evaluation_tests tool builds a CircleCI pipeline config from caller input, and the promptFiles fileName parameter was an unconstrained string placed unquoted into shell commands. A caller could run arbitrary shell in the CircleCI job with the server's CircleCI token and every secret bound to the pipeline. In the documented shared-token remote mode the server needed no authentication, so the attacker could be an unauthenticated network client (remote code execution, RCE).

## Lessons

- Tool parameters that an agent or caller controls must be constrained by schema. An unconstrained string that reaches a shell is command injection, now reachable through an MCP tool call. - _"interpolated, unquoted, into shell commands inside that configuration"_
- A remote MCP deployment mode that skips authentication turns a tool-level injection into unauthenticated RCE; the same sink was also reachable by any caller over stdio or per-user-token mode. - _"the server requires no authentication, so the caller can be an unauthenticated network client."_
- The fix layers a strict allowlist schema, quoting at the interpolation sites and fail-closed auth by default, accepting a breaking change for existing shared-token deployments. - _"rejecting shell metacharacters and path traversal before the handler runs"_
- Impact depends on what the CI job can reach: the injected shell gets the server's CI token and pipeline secrets, which hand over trigger, rerun and rollback control. - _"Remote command execution in the CircleCI runner of the configured account, reachable over the network with no credentials"_

## Threat · Conditions · Mitigations

- **Threat:** A caller sets promptFiles fileName to shell metacharacters; the server places it unquoted into a generated CircleCI pipeline config and submits it, so the injected shell runs in the CircleCI job with the server's token and all pipeline secrets. In shared-token remote mode no authentication is needed.
- **Conditions:** @circleci/mcp-server-circleci earlier than 0.16.1, with run_evaluation_tests reachable: unauthenticated over the network in shared-token remote mode, or by any caller under stdio or per-user-token remote mode.
- **Mitigations:** Upgrade to 0.16.1 (filename allowlist, single-quoting, authentication required by default). If you cannot upgrade, set REQUIRE_REQUEST_TOKEN=true in remote deployments; TLS alone does not mitigate it.

---

**Topic:** AI Security  ·  **Domain:** MCP, Tools & Skills  
**Source:** [GitHub Advisory Database](https://github.com/advisories/GHSA-m9x7-h9px-p447)  ·  **Retrieved:** 2026-12-10  
**Scores:** Newness 24 · Novelty 40 · Relevance 70 · Credibility 70 · **Composite 50** _(each 0-100)_  
**Tags:** `mcp`, `command-injection`, `circleci`, `rce`, `ci-cd`, `authentication`, `npm`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: none found for a CI-config command injection in an MCP tool; general MCP tool command injection advisories exist

_Source: [https://github.com/advisories/GHSA-m9x7-h9px-p447](https://github.com/advisories/GHSA-m9x7-h9px-p447)_  ·  [← back to index](../README.md)
