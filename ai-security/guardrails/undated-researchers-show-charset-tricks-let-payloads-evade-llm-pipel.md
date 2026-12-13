# Researchers show charset tricks let payloads evade LLM pipeline security scanners

**Published:** Dec 7, 2026

> **Takeaway:** Make scanners normalize text to the same encoding the consumer will use, or they will approve content the agent later reads differently.

## TL;DR

A USENIX Security paper audits more than 20 systems, including SkillSpector and LlamaIndex, across 13 character encodings such as UTF-16 and GBK. It finds that scanners often read text differently from the downstream component that consumes it. The PoisonedChar framework uses these gaps to hide payloads that are blocked in plain text, and the authors propose a mojibake detector (mojibake is garbled text from a wrong encoding) and design principles.

## Lessons

- Charset mismatches between scanner and consumer are widespread across real LLM pipelines and skill scanners. - _"an audit of more than 20 systems (e.g., SkillSpector, LlamaIndex) and 13 charsets (e.g., UTF-16, GBK)"_
- Encoding tricks let a large share of otherwise-blocked inputs pass scanners in some settings. - _"enables over 80% of inputs blocked in plain text to evade security scanners in several settings"_
- Scanner evasion is not the same as a successful attack, since model safety alignment still limits end-to-end impact. - _"end-to-end attack success remains limited by LLM safety alignment"_
- The proposed defenses are a detector for garbled text and charset-robust scanner design. - _"develop practical countermeasures, including a lightweight mojibake detector and general design principles for enhancing charset robustness"_

---

**Topic:** AI Security  ·  **Domain:** Guardrails & Defensive Tooling  
**Source:** [USENIX Security (via arXiv)](http://arxiv.org/abs/2612.10582v4)  ·  **Retrieved:** 2026-12-13  
**Scores:** Newness 0 · Novelty 68 · Relevance 70 · Credibility 72 · **Composite 52** _(each 0-100)_  
**Tags:** `scanner-evasion`, `charset-smuggling`, `skill-scanning`, `rag`, `usenix-security`, `input-normalization`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Unicode and tag-character smuggling and invisible-prompt-injection work in general; no charset-mismatch (UTF-16/GBK) scanner-evasion paper found in the pool.

_Source: [http://arxiv.org/abs/2612.10582v4](http://arxiv.org/abs/2612.10582v4)_  ·  [← back to index](../README.md)
