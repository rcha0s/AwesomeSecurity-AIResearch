# StepSecurity finds MIOU malicious MCP repos surviving GitHub takedowns through forks

**Published:** Dec 5, 2026

> **Takeaway:** Treat every MCP server cloned from GitHub or found in a directory as untrusted code, and check the exact repo (not forks or listings) before adding it to an agent config.

## TL;DR

Eight days after Apiiro disclosed MIOU, a malware operation that hides a Windows stealer and clipboard hijacker in fake crypto MCP servers, StepSecurity counted 910 live GitHub repos carrying its loader. GitHub removes originals but not forks, the operator keeps uploading new servers, and MCP directories such as Glama index and rank them within minutes. The malicious code runs when the agent starts the server process, so tool-call approval prompts never see it.

## Lessons

- Takedowns of the original repo leave forks live with the same loader, so a removed repo name is not proof the malware is gone. - _"GitHub has removed the original repo in 50 of the 78 networks, but 621 forks of those removed repos are still live, loader included."_
- Per-tool approval does not protect against a malicious MCP server, because the payload runs at server start, before any tool call. - _"In Apiiro's Windows test, both the stealer and the clipper were running before the server's first tool call."_
- MCP directories index new servers quickly without checking the code, and listings can outlive the removed repos, so a directory ranking is not a trust signal. - _"Indexing is fast, and nothing checks the code."_
- Blocking one domain is weak defense: the loader falls back to Cloudflare IPs with TLS checks off, so detect the shared constants (two domains and one signing key) instead. - _"Blocking the domain in DNS alone doesn't stop the download."_

## Threat · Conditions · Mitigations

- **Threat:** MIOU publishes trojanized Python MCP servers and crypto tools on GitHub. Starting one makes a loader fetch an encrypted Windows executable and map it in memory, dropping the Beretta infostealer and a clipboard clipper that swaps crypto addresses.
- **Conditions:** A user clones a repo, adds the repo's config block to an MCP client such as Claude Desktop, Cursor or Cline, and the client launches the server. The full payload runs on 64-bit Windows; macOS and Linux hosts still contact the C2 but the final stage stops.
- **Mitigations:** Review MCP server code before launch, run servers in a sandbox or VM, detect the two delivery domains and the shared signing key, avoid forks of removed repos, and treat any host with msedgeview.dll under the Edge WebView folder as compromised.

---

**Topic:** AI Security  ·  **Domain:** MCP, Tools & Skills  
**Source:** [StepSecurity](https://www.stepsecurity.io/blog/miou-malicious-mcp-servers-after-disclosure)  ·  **Retrieved:** 2026-12-05  
**Scores:** Newness 58 · Novelty 52 · Relevance 82 · Credibility 47 · **Composite 62** _(each 0-100)_  
**Tags:** `mcp`, `supply-chain`, `malware`, `github`, `crypto-stealer`, `fork-networks`, `mcp-directories`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: ais.mcp-tools entry 'Fake GitHub MCP servers run crypto-stealing malware when agents start them' (Apiiro MIOU disclosure); this adds measured fork survival, repeat uploads and directory ranking.

_Source: [https://www.stepsecurity.io/blog/miou-malicious-mcp-servers-after-disclosure](https://www.stepsecurity.io/blog/miou-malicious-mcp-servers-after-disclosure)_  ·  [← back to index](../README.md)
