# Anthropic's research model finds a long-hidden pre-boot flaw in EDK II firmware

**Published:** Nov 30, 2026

> **Takeaway:** Treat AI-speed discovery as shrinking the window before exploits exist: until vendors ship firmware updates, limit exposure by isolating provisioning networks and disabling network boot where unneeded.

## TL;DR

Anthropic used an unreleased internal research model to review the networking code in EDK II, the open-source base of most server firmware. It found a remote code execution flaw (CVE-2026-97631) in the network-boot (PXE) driver that dates to April 2008 and ran before Secure Boot. Google found it independently at about the same time, and the post argues that firmware patches take months to reach machines while AI shortens discovery to hours or days.

## Lessons

- The bug sat in code that had been audited and fuzzed, and was present in every EDK II release until the patch merged. - _"It dates back to April 2008 and, despite security audits and automated testing, was present in every EDK II release until the patch was merged."_
- Two teams found it independently, so attackers with similar tools could too; the post expects parallel discovery to become common. - _"our team and a team at Google discovered it independently at around the same time, which suggests that others with similar tools could have found it too."_
- The model found it without being told where to look or what counts as a flaw, unlike fuzzers and static analyzers. - _"Traditional fuzzers, static analyzers, and rule-based detectors typically need precise instructions on where to inspect and what counts as a flaw."_
- Discovery now takes hours or days, but the fix must pass through each firmware layer (reference code, silicon vendor, BIOS vendor, device maker), so deployment takes months. - _"Each party has to work out which of its products include the affected code, merge the patch into its own branch, and test the result before passing it on."_

## Threat · Conditions · Mitigations

- **Threat:** An unauthenticated attacker delivers a crafted, oversized ICMP error message to a machine while it boots over the network with PXE. The EDK II copy loop writes past a fixed 504-byte field, which corrupts firmware memory and can run code in the pre-boot environment, before the OS loads and before Secure Boot can block untrusted software.
- **Conditions:** The attacker needs network access to the target while it is network-booting, typically seconds to a few minutes per boot. The most realistic attacker is already on the same network segment, for example a compromised server waiting to be reimaged. ICMP errors are routable, so a non-isolated provisioning network widens reach. VMs that network-boot with OVMF are exposed to anything that can reach their virtual network. Systems that boot only from local disk are unaffected. Reach and timing alone can hang the boot; running code also requires tailoring the attack to the target's firmware build.
- **Mitigations:** Apply firmware updates from your device vendor when released (the fix is merged in EDK II reference code since October 15 but must flow downstream). Until then, isolate the networks used to set up machines and turn off network boot where it is not needed.

---

**Topic:** Product Security  ·  **Domain:** Vulnerability Research & Red Teaming  
**Source:** [Anthropic Research](https://www.anthropic.com/research/server-firmware-vulnerability)  ·  **Retrieved:** 2026-12-02  
**Scores:** Newness 0 · Novelty 42 · Relevance 80 · Credibility 69 · **Composite 47** _(each 0-100)_  
**Tags:** `uefi`, `edk2`, `firmware`, `pxe`, `ai-assisted-vuln-research`, `parallel-discovery`, `coordinated-disclosure`, `patch-latency`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Existing entries 'EDK2 network boot flaw lets attackers run code before Secure Boot' and 'Critical UEFI firmware flaw threatens most servers worldwide' cover the same CVE as news; this adds the AI-discovery method, independent Google discovery, and the multi-layer firmware patch pipeline.

_Source: [https://www.anthropic.com/research/server-firmware-vulnerability](https://www.anthropic.com/research/server-firmware-vulnerability)_  ·  [← back to index](../README.md)
