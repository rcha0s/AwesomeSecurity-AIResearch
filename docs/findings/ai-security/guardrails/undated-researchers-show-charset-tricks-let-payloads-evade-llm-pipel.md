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
- The gap is widespread across real systems, not one product. - _"Through an audit of more than 20 systems (e.g., SkillSpector, LlamaIndex) and 13 charsets (e.g., UTF-16, GBK)"_
- Re-encoding lets content that a scanner blocks in plain text pass the scanner. - _"PoisonedChar enables over 80% of inputs blocked in plain text to evade security scanners in several settings"_
- The result is about scanner evasion, not a proven full compromise; model alignment still limits end-to-end success. - _"end-to-end attack success remains limited by LLM safety alignment"_
- The authors propose a cheap detector and design rules as countermeasures. - _"develop practical countermeasures, including a lightweight mojibake detector and general design principles"_

## Threat · Conditions · Mitigations

- **Threat:** An attacker encodes malicious content in a charset (such as UTF-16 or GBK) that a security scanner reads differently from the downstream parser or LLM pipeline, so the scanner passes content the consumer then interprets as intended text. This targets knowledge bases and agent skills that depend on scanning before use.
- **Conditions:** A scanner and a consumer that handle charsets differently, as found in an audit of more than 20 systems and 13 charsets. Evasion was over 80% in several settings, not all. The authors state that end-to-end attack success is limited by LLM safety alignment, and they focus on scanner evasion rather than jailbreaking.
- **Mitigations:** The authors propose a lightweight mojibake detector and general design principles for charset robustness in scanners and pipelines. Practical steps from the abstract's framing are to scan the same decoded content the consumer will use and to treat charset mismatches as suspicious; full details are in the paper, which is not in the saved text.

---

**Topic:** AI Security  ·  **Domain:** Guardrails & Defensive Tooling  
**Source:** [USENIX Security (via arXiv)](http://arxiv.org/abs/2612.10582v4)  ·  **Retrieved:** 2026-12-13  
**Scores:** Newness 0 · Novelty 68 · Relevance 70 · Credibility 72 · **Composite 52** _(each 0-100)_  
**Tags:** `scanner-evasion`, `charset-smuggling`, `skill-scanning`, `rag`, `usenix-security`, `input-normalization`, `agent-skills`, `mojibake`, `guardrail-bypass`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Unicode and tag-character smuggling and invisible-prompt-injection work in general; no charset-mismatch (UTF-16/GBK) scanner-evasion paper found in the pool.

_Source: [http://arxiv.org/abs/2612.10582v4](http://arxiv.org/abs/2612.10582v4)_  ·  [← back to index](../README.md)
