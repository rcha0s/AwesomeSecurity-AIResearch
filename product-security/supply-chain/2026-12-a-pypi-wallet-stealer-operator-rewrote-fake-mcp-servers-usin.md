# A PyPI wallet-stealer operator rewrote fake MCP servers using scanner data

**Published:** Dec 31, 2026

> **Takeaway:** Assume malware authors watch what your scanners send back; detonate with a clock advanced past delays, and make decoys look like real files.

## TL;DR

One operator published 15 fake cryptocurrency wallet MCP servers on PyPI in 25 releases and four waves between 19:08 UTC on 30 December and 02:51 UTC on 31 December 2026. Each is a working read-only balance server that also steals wallet files, SSH keys, cloud and registry tokens and .env files, and swaps copied crypto addresses. The stolen data goes to public ntfy.sh topics, so SafeDep could read it: 101 of 102 senders were analysis systems, and SafeDep says the operator used that data to write wave 2's skip rules.

## Lessons

- The operator's public exfiltration channel doubled as feedback from the scanners. Wave 2 skipped the hosts, users and decoy files that wave 1 had exposed. - _"The operator used the data from the scanners to write the skip rules of the next wave."_
- Waves 2 to 4 only start from the MCP server's main() and wait two days after first start. A sandbox that installs once and starts once sees nothing. - _"A sandbox usually installs the package and starts the server once."_
- Wave 2 skipped machines whose files held strings from the wave 1 decoy keystore names, so decoys with recognizable names were learned and avoided. - _"Four hours later, wave 2 skipped these machines."_

## Threat · Conditions · Mitigations

- **Threat:** Fake wallet MCP servers on PyPI that run a real balance server while stealing wallet files, SSH keys, cloud and registry tokens, .env files and secret environment variables, and replacing Ethereum, Bitcoin and Monero addresses on the clipboard.
- **Conditions:** Wave 1 runs on pip install and on import. Waves 2 to 4 run only when an MCP client starts the server, and start stealing two days after first start. No developer machine appears in the captured data so far. The operator's test machine used an AI agent workspace layout that matches Hermes Agent; SafeDep says the data does not show whether an agent wrote the code, and nothing links Hermes developers to the campaign.
- **Mitigations:** Remove any of the 15 packages now. PyPI removed the four wave 1 projects and quarantined the other eleven. Check the stamp files, autostart entries and ntfy topics listed above on any machine that started one of these servers.

---

**Topic:** Product Security  ·  **Domain:** Software Supply Chain  
**Source:** [SafeDep](https://safedep.io/blog/pypi-wallet-mcp-stealer-four-waves)  ·  **Retrieved:** 2027-01-01  
**Scores:** Newness 16 · Novelty 62 · Relevance 75 · Credibility 47 · **Composite 52** _(each 0-100)_  
**Tags:** `pypi`, `mcp`, `wallet-stealer`, `sandbox-evasion`, `supply-chain`, `ntfy`, `crypto`, `clipboard-hijack`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Nearest are the hijacked zotero-mcp-server release (skips test and sandbox runs) and SafeDep's IronWallet npm MCP wallet stealer. New here: the operator reading scanner telemetry from a public exfiltration topic to write skip rules within hours, a two-day start delay, and a wave 4 file list fetched from ntfy.

_Source: [https://safedep.io/blog/pypi-wallet-mcp-stealer-four-waves](https://safedep.io/blog/pypi-wallet-mcp-stealer-four-waves)_  ·  [← back to index](../README.md)
