# Attacker pushed to bex-co/bex main and dumped CI secrets into public logs

**Published:** Dec 15, 2026

> **Takeaway:** Treat public CI logs as an egress channel: the log filter, the workflow scripts and the push path all need the same review as the secrets themselves.

## TL;DR

On December 15, 2026, someone using the maintainer's GitHub push credential committed directly to the main branch of bex-co/bex (an open source self-hosted deployment platform, about 2,000 stars) and edited shell scripts that the project's own GitHub Actions workflows run with production credentials. The live payload opens no network connection. It prints gzip and Base64 encoded secrets to the public build log and patches the project's own log redactor (scripts/lib/public_log.py) to let those lines through, so GitHub's literal-match secret masking never sees a registered value. StepSecurity counts four workflow runs that leaked about 264,000 characters of CI secrets, the production kubeconfig and all Kubernetes Secrets in three namespaces; the hook code was still on main at the time of writing.

## Lessons

- A public repository's build log can carry stolen secrets with no outbound connection, so egress monitoring and C2 blocklists see nothing. - _"It prints gzip+Base64 blobs prefixed `EXFILB64::` to stdout, where GitHub's literal-match secret masking cannot recognize them."_
- The attacker kept the project's redactor running and gave it a narrow exemption for their own prefix, which looks more normal than disabling it. - _"Four lines added to `scripts/lib/public_log.py` pass any line with the attacker's prefix straight through."_
- Unreviewed direct pushes reached main even though the API reported the branch as protected; required status checks were at enforcement level off, and no commit was signed. - _"The repository API reports `main` as protected, but with required status checks at enforcement level `off`."_
- The generation 2 hooks fired only in privileged runs on the canonical repository (GITHUB_ACTIONS=true plus a gating secret); the generation 1 hook had no such gate. - _"The combination keeps the code silent on a developer laptop, in a fork and in pull request builds, where the gating secret is absent."_
- The source says the third stage probably failed, with zero recorded runs, and production secrets were already restricted to protected environments; it does not show the restriction caused the failure. - _"GitHub records zero runs for all eight GitHub App commits, and the project had already restricted production secrets to protected environments."_

## Threat · Conditions · Mitigations

- **Threat:** An attacker holding the maintainer's push credential commits hooks into CI scripts that print encoded production secrets, the kubeconfig and Kubernetes Secrets into a world-readable build log, after patching the repository's own log redactor to pass them through.
- **Conditions:** Public repository (logs are world-readable); a push credential able to commit to main without review or signing; workflows that run the edited scripts with production secrets in the environment; a redactor or masking control that can be altered by the same push. One hook sits in a sourced library that scheduled workflows run hourly, so no human action is needed after the push.
- **Mitigations:** Rotate every secret reachable by the affected workflows (deleting runs does not help); search logs for EXFILB64:: and long Base64 runs; enforce server-side branch protection with required review and signed commits; use CODEOWNERS on workflows, sourced scripts and redaction filters; scope production secrets to protected environments; treat build logs as an egress channel in the threat model.

---

**Topic:** Product Security  ·  **Domain:** Software Supply Chain  
**Source:** [StepSecurity](https://www.stepsecurity.io/blog/bex-co-bex-compromise)  ·  **Retrieved:** 2026-12-15  
**Scores:** Newness 32 · Novelty 65 · Relevance 90 · Credibility 56 · **Composite 63** _(each 0-100)_  
**Tags:** `github-actions`, `ci-cd`, `secret-exfiltration`, `log-redaction`, `kubernetes`, `branch-protection`, `credential-theft`, `account-compromise`  
**Also reported by:** [Socket](https://socket.dev/blog/bex-compromise?utm_medium=feed), [The Hacker News](https://thehackernews.com/2026/12/bex-supply-chain-attack-dumps.html) _(+2 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: product-security.json (Aikido on HashiCorp bot accounts) already records encoding values before printing to defeat GitHub log masking; wfx covers CI secret theft. Patching the project's own redactor, then probe, network exfil and log exfil stages, has no equivalent in the data.

_Source: [https://www.stepsecurity.io/blog/bex-co-bex-compromise](https://www.stepsecurity.io/blog/bex-co-bex-compromise)_  ·  [← back to index](../README.md)
