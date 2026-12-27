# Calif shows a flaw letting nearby attackers push AirDrop files unprompted

**Published:** Dec 25, 2026

> **Takeaway:** Update every device on an Apple Account to the fixed release, and set AirDrop to Receiving Off where you cannot.

## TL;DR

Security firm Calif found that a certificate parsing bug in Apple's BoringSSL build (CVE-2026-114015) let a nearby attacker pose as an iPhone's owner over AirDrop. The phone then accepted and opened a PDF with no prompt, even in Contacts Only mode. Apple fixed it in iOS 27.3.1, but its advisory mentioned only traffic interception. Calif also says a stolen AirDrop key still works after the patch. It did not release the exploits it says it chained after the PDF, and nobody has verified that takeover independently.

## Lessons

- A parse failure was treated as a skip, not a stop, so a broken certificate in front of genuine owner records passed the identity check. - _"A certificate that failed to parse was silently dropped, and the next certificate in line was treated as the real one"_
- Apple's advisory understated the impact: the fix text covered interception, not the AirDrop consent bypass. - _"The advisory that accompanied the fix described only a risk of traffic interception."_
- The unified log shows the bypass: the certificate error is followed by a same-account match and an accepted transfer. - _"the error Failed to extract certificate #0 is followed by Found same account match"_
- Calif says the patch does not cover a stolen key, because the AirDrop private key sits outside the Secure Enclave; this needs a prior compromise of another device on the account and rests on Calif's own research. - _"An iPhone's AirDrop private key is an RSA key readable by the sharingd process and not stored in the Secure Enclave"_

## Threat · Conditions · Mitigations

- **Threat:** A nearby attacker with an owner's certificate and validation record poses as the owner, and the phone accepts and opens a file with no prompt.
- **Conditions:** Attacker in wireless range, AirDrop enabled, an unpatched iPhone, and the owner's account certificate and signed validation record (no private key needed).
- **Mitigations:** Install iOS 27.3.1 or the matching fixed release on all devices on the account, and use Receiving Off where you cannot update. Lockdown Mode showed a prompt in testing.

---

**Topic:** Product Security  ·  **Domain:** Mobile & Device Security  
**Source:** [The Hacker News](https://thehackernews.com/2026/12/researchers-exploit-ios-certificate.html)  ·  **Retrieved:** 2026-12-25  
**Scores:** Newness 24 · Novelty 68 · Relevance 70 · Credibility 44 · **Composite 54** _(each 0-100)_  
**Tags:** `ios`, `airdrop`, `boringssl`, `certificate-validation`, `cve-2026-114015`, `calif`, `consent-bypass`, `zero-click`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Apple fixes iOS flaw possibly exploited, but not the public sandbox escape; no prior AirDrop entry. Loose analogue: Canonical LXD and MicroCloud accepted forged client certificate chains.

_Source: [https://thehackernews.com/2026/12/researchers-exploit-ios-certificate.html](https://thehackernews.com/2026/12/researchers-exploit-ios-certificate.html)_  ·  [← back to index](../README.md)
