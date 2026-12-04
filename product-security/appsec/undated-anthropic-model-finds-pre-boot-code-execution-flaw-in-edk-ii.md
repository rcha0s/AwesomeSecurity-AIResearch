# Anthropic model finds pre-boot code execution flaw in EDK II firmware

**Published:** Nov 30, 2026

> **Takeaway:** AI-speed bug discovery outruns firmware patch pipelines, so shrink pre-boot network exposure now instead of waiting for vendor updates.

## TL;DR

Anthropic used an unreleased internal research model to find CVE-2026-97631, an overflow in the EDK II PXE driver's ICMP error copy loop that allows pre-boot code execution. The flaw dates to 2008 and survived audits and fuzzing, and Google found it independently at about the same time. The fix merged upstream on October 15, but it needs months to pass through the firmware vendor chain.

## Lessons

- AI review can find latent bugs without signatures, harnesses or crash dumps, so legacy code that fuzzers and audits cleared is no longer presumed safe, and attackers have the same capability. - _"Traditional fuzzers, static analyzers, and rule-based detectors typically need precise instructions on where to inspect and what counts as a flaw."_
- Discovery and patch generation now take hours or days, but firmware fixes pass through many vendor layers, leaving a long exposure window. Operators can only reduce exposure, for example by isolating provisioning networks or turning off network boot. - _"Most operators can’t patch firmware themselves, so until an update for their specific device is released, the best they can do is limit their exposure"_
- ICMP errors are routable, so an unisolated provisioning network widens the set of hosts that can reach the vulnerable pre-boot code. - _"ICMP errors are routable, so if the provisioning network isn’t isolated, a host elsewhere can reach the flaw too"_

## Threat · Conditions · Mitigations

- **Threat:** An unauthenticated attacker delivers a crafted oversized ICMP error to a machine PXE-booting on EDK II firmware. The copy loop overruns the fixed 504-byte Mode.IcmpError field, corrupting firmware memory and allowing code execution before the OS loads and before Secure Boot.
- **Conditions:** The target must be booting over the network with PXE, and the attacker must reach it from the same segment or a routable path and know its address and timing. Code execution also needs tailoring to the target's firmware build; reach and timing alone can hang the boot. Systems that boot only from local disk are unaffected.
- **Mitigations:** Apply vendor firmware updates once available (upstream fix merged October 15). Until then isolate provisioning networks, disable network boot where it is not needed, and expect the downstream patch to take months.

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [Anthropic Research](https://www.anthropic.com/research/server-firmware-vulnerability)  ·  **Retrieved:** 2026-11-30  
**Scores:** Newness 0 · Novelty 35 · Relevance 75 · Credibility 69 · **Composite 43** _(each 0-100)_  
**Tags:** `firmware`, `edk2`, `uefi`, `pxe`, `ai-vulnerability-discovery`, `coordinated-disclosure`, `memory-safety`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: product-security.json already has 'EDK2 network boot flaw lets attackers run code before Secure Boot' covering the same CVE-2026-97631; this is the first-party discoverer post adding disclosure/patch-lag and AI-discovery context.

_Source: [https://www.anthropic.com/research/server-firmware-vulnerability](https://www.anthropic.com/research/server-firmware-vulnerability)_  ·  [← back to index](../README.md)
