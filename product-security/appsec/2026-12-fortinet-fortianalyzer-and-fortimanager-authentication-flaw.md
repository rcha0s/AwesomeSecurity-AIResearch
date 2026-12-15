# Fortinet FortiAnalyzer and FortiManager authentication flaw is exploited, CISA warns

**Published:** Dec 10, 2026

> **Takeaway:** Inventory FortiAnalyzer and FortiManager versions now, patch or isolate management interfaces, and triage exposed devices for compromise.

## TL;DR

CISA added CVE-2026-147577 to its Known Exploited Vulnerabilities (KEV) catalog on December 10, 2026. It is an improper authentication flaw (CWE-287) in Fortinet FortiAnalyzer, FortiManager and their Cloud variants, versions 8.0.1 through 8.0.2 and 7.6.8. An unauthenticated attacker can run unauthorized code or commands with crafted HTTP or HTTPS requests; the CNA vector is network, low complexity, no privileges, high impact on confidentiality, integrity and availability. CISA set a three-day due date of December 13, 2026.

## Lessons

- The flaw needs no credentials: crafted web requests to the management interface are enough to run commands, so internet-reachable Fortinet management planes are the exposure to find first. - _"may allow an unauthenticated attacker to execute unauthorized code or commands via crafted HTTP or HTTPS requests."_
- Affected builds are a narrow, current set (8.0.1 to 8.0.2 and 7.6.8) across both on-premises and Cloud products, so check the exact version of every FortiAnalyzer and FortiManager instance. - _"FortiManager 8.0.1 through 8.0.2, FortiManager 7.6.8"_
- CISA's required action pairs patching with forensics triage and tells agencies to stop using the product if mitigations are unavailable; treat exposed instances as possibly compromised, not just unpatched. - _"Follow applicable BOD 26-04 guidance for cloud services or discontinue use of the product if mitigations are unavailable."_

## Threat · Conditions · Mitigations

- **Threat:** Unauthenticated remote attacker sends crafted HTTP or HTTPS requests to FortiAnalyzer or FortiManager and runs unauthorized code or administrative commands on the device. CISA lists it as exploited in the wild.
- **Conditions:** FortiAnalyzer, FortiAnalyzer Cloud, FortiManager or FortiManager Cloud at 8.0.1 through 8.0.2 or 7.6.8, with the HTTP or HTTPS service reachable by the attacker.
- **Mitigations:** Apply mitigations per Fortinet's advisory (FortiGuard PSIRT), restrict network access to the management interfaces, and follow CISA's BOD 26-04 guidance and forensic triage requirements; stop using the product if mitigations are unavailable.

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [CISA Known Exploited Vulnerabilities](https://nvd.nist.gov/vuln/detail/CVE-2026-147577)  ·  **Retrieved:** 2026-12-10  
**Scores:** Newness 44 · Novelty 20 · Relevance 50 · Credibility 63 · **Composite 42** _(each 0-100)_  
**Tags:** `cisa-kev`, `fortinet`, `fortimanager`, `fortianalyzer`, `authentication-bypass`, `exploited-in-the-wild`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: none found for this CVE; earlier Fortinet management-plane KEV entries exist in data/product-security.json

_Source: [https://nvd.nist.gov/vuln/detail/CVE-2026-147577](https://nvd.nist.gov/vuln/detail/CVE-2026-147577)_  ·  [← back to index](../README.md)
