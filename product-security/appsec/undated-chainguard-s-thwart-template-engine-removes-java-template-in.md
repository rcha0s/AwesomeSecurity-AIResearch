# Chainguard's Thwart template engine removes Java template injection by design

**Published:** Nov 24, 2026

> **Takeaway:** Template injection comes from what the old engines allow templates to do, so the fix is a different interface, not a better sandbox; the migration claims are the vendor's own.

## TL;DR

Chainguard released Thwart, a Spring template engine that compiles templates to Java at build time, so nothing interprets a template at runtime. It is not a drop-in replacement. Chainguard says its Athena data shows 13 injection bugs for every memory-safety bug in the Java, Python and JavaScript libraries it confirmed, though that data skews toward the application layer.

## Lessons

- Thwart compiles templates to Java at build time, so server-side template injection is impossible by construction, according to Chainguard. - _"Because nothing interprets a template at runtime, server-side template injection is impossible by construction."_
- Chainguard's Athena data shows 13 injection bugs for every memory-safety bug, in data it says is skewed toward the application layer. - _"That's thirteen injection bugs for every memory-safety bug."_
- In Chainguard's own test, a coding agent migrated 18 open source apps onto Thwart with no human help, and all 18 built and passed their own tests. - _"a fresh coding agent migrated 18 real open source apps, written against six different template engines, with no human help"_

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [Chainguard Unchained](https://www.chainguard.dev/unchained/project-theseus-thwart-removes-template-injection-from-java-web-apps)  ·  **Retrieved:** 2026-11-29  
**Scores:** Newness 0 · Novelty 55 · Relevance 68 · Credibility 47 · **Composite 44** _(each 0-100)_  
**Tags:** `template-injection`, `java`, `spring`, `chainguard`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Chainguard Athena entries in the pool; no Thwart or Project Theseus entry found.

_Source: [https://www.chainguard.dev/unchained/project-theseus-thwart-removes-template-injection-from-java-web-apps](https://www.chainguard.dev/unchained/project-theseus-thwart-removes-template-injection-from-java-web-apps)_  ·  [← back to index](../README.md)
