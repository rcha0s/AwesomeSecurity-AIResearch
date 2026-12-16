# Researcher publishes unpatched iOS sandbox escape after months without an Apple fix

**Published:** Dec 15, 2026

> **Takeaway:** Treat the iOS sandbox as bypassable until Apple ships a fix, and audit your own service methods so every exported entry point applies the same access check.

## TL;DR

A researcher using the handle lostfnm published "hotd0g", an unpatched iOS sandbox escape they say affects iOS 15.0 through 27.3 (RC). A Shortcuts helper service skips an access check that its sibling methods apply, and it does not verify the integrity value in file bookmarks. A path traversal in the Photos file provider extends the access to other apps' containers. The author says they reported it on 24 July and went public after five months without a fix, and The Register says Apple did not respond.

## Lessons

- One exported method of the Shortcuts helper service resolves caller-supplied file bookmarks without the access check that the other methods use. A near-identical sibling method does perform that check. - _"this method does not utilize the check that is used for all the other ones"_
- The bookmark integrity value is not checked on this path, so an attacker can keep a valid value and change what it points to. Integrity checks only help if every code path that consumes the data enforces them. - _"also resolves the blob on a path that never actually checks it, so we can keep a real blob, swap the provider and item to anything, and it will still resolve."_
- The impact comes from chaining. A second bug, a path traversal in the Photos file provider, widens the access from iCloud containers to other apps' data. The author says the chain excludes Keychain, TCC (privacy permissions) and live Health data. - _"it is vulnerable to a path traversal out of its own tree into"_
- The disclosure dispute shows how bounty rules can push researchers to publish. The author says they lose the payout if anyone releases the bug publicly before a patch, that there is no credit for being second, that others already have the exploit, and that Apple's fix estimate disappeared. - _"I know that I will not receive a payout if anyone releases this publicly before it's patched"_

## Threat · Conditions · Mitigations

- **Threat:** A malicious app on an affected iPhone could read and write files outside its sandbox: other apps' data containers, the Media folder and the mobile user's Library, but not Keychain, TCC or live Health data, according to the author's write-up. The author says an exploit is in the hands of at least two other people.
- **Conditions:** An attacker app must already run on the device. The author says iOS 15.0 to 27.3 (RC) is affected and that the stable 27.3 release is still unfixed. All of this is the researcher's claim, and no in-the-wild use is reported in the sources.
- **Mitigations:** No vendor fix at the time of writing; Apple did not respond to The Register. Interim steps: limit app installs to vetted sources, keep secrets in the Keychain, and track Apple's next iOS security advisory.

---

**Topic:** Product Security  ·  **Domain:** Mobile & Device Security  
**Source:** [@edent via Hacker News](https://github.com/lostfnm/hotd0g)  ·  **Author:** edent  ·  **Retrieved:** 2026-12-16  
**Scores:** Newness 0 · Novelty 65 · Relevance 70 · Credibility 60 · **Composite 50** _(each 0-100)_  
**Tags:** `ios`, `sandbox-escape`, `zero-day`, `xpc`, `shortcuts`, `path-traversal`, `bug-bounty`, `disclosure`  
**Also reported by:** [The Register](https://www.theregister.com/security/2026/12/15/researcher-forfeits-bug-bounty-publishes-ios-sandbox-escape-zero-day/5316850) _(+1 corroborating)_  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Pool entry 'Researcher publishes unpatched Zoom video decoder buffer overflow after Zoom closes report' covers a similar public-disclosure dispute, but for a client app. Pool entries on the iOS bad_query sandbox escape in spyware cover iOS sandbox escapes used in the wild. The delta is a fully documented, unpatched, non-exploit-chain sandbox escape from a missing access check, plus the bounty-rule friction. A 1,914-point HN thread suggests wide interest.

_Source: [https://github.com/lostfnm/hotd0g](https://github.com/lostfnm/hotd0g)_  ·  [← back to index](../README.md)
