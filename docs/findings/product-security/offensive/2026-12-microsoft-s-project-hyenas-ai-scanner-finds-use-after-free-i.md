# Microsoft's Project Hyenas AI scanner finds use-after-free in Linux ksmbd

**Published:** Dec 17, 2026

> **Takeaway:** A lock around a table does not protect pointers you keep after unlocking, so audit the first use after unlock and who owns the reference.

## TL;DR

Microsoft researchers used Project Hyenas, a research prototype of its MDASH multi-agent code scanner, to find a use-after-free (CVE-2026-89788) in ksmbd, the Linux kernel SMB server. The bug: a new tree connection is added to the session table, the lock is released, and a logoff on a second channel can free the entry before the creating request finishes. The scanner flagged the open lifetime question, a validator rated it likely, and a kernel address sanitizer (KASAN) run in a QEMU guest confirmed a four-byte read of freed memory. The fix gives the creator its own reference.

## Lessons

- The bug class is lifetime, not locking: both insert and remove held the same lock, but the caller held no reference after unlock. - _"A lock can protect a table without protecting a pointer obtained from it."_
- The tool tracked an unresolved question across a function return instead of reporting a pattern match. A status check proves insertion worked, not who owns the object. - _"The status check establishes that insertion succeeded. It says nothing about who owns the tree at the instant of the read."_
- Dynamic confirmation was limited. The test harness forced thread ordering, so real-world exploitability is unknown. - _"The harness used privileged scheduling controls, so the evidence establishes the fault under the tested ordering. Its frequency in ordinary traffic remains unknown."_

## Threat · Conditions · Mitigations

- **Threat:** A use-after-free in the Linux kernel SMB server (CVE-2026-89788) can be hit by an authenticated SMB3 client that binds two channels to one session and races logoff against tree connect.
- **Conditions:** ksmbd enabled, an authenticated non-guest SMB3 client with two bound channels, and a winning race. The source says exploitability in ordinary traffic is unknown.
- **Mitigations:** Apply the mainline or stable backport that gives the tree creator its own reference. Where possible, do not expose ksmbd to untrusted networks.

---

**Topic:** Product Security  ·  **Domain:** Vulnerability Research & Red Teaming  
**Source:** [Microsoft Security Blog](https://www.microsoft.com/en-us/security/blog/2026/12/17/hyenas-found-missing-reference-ksmbd/)  ·  **Retrieved:** 2026-12-18  
**Scores:** Newness 27 · Novelty 45 · Relevance 68 · Credibility 68 · **Composite 51** _(each 0-100)_  
**Tags:** `ksmbd`, `linux-kernel`, `use-after-free`, `ai-vulnerability-research`, `mdash`, `project-hyenas`, `refcount`, `race-condition`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Microsoft FORGE Lab finds soundness bugs in Rust's standard library (archive) used the same Hyenas/MDASH scanner; Trend Micro's AI-found KSMBD reports are the closest ksmbd entry.

_Source: [https://www.microsoft.com/en-us/security/blog/2026/12/17/hyenas-found-missing-reference-ksmbd/](https://www.microsoft.com/en-us/security/blog/2026/12/17/hyenas-found-missing-reference-ksmbd/)_  ·  [← back to index](../README.md)
