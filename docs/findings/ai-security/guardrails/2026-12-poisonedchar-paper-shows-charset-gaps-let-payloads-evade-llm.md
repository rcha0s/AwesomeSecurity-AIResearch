# PoisonedChar paper shows charset gaps let payloads evade LLM pipeline scanners

**Published:** Dec 7, 2026

> **Takeaway:** A scanner only protects you if it decodes input the same way the consumer does, so differential-test the two with non-UTF-8 charsets.

## TL;DR

A USENIX Security paper (conditionally accepted for 2027, extended version) audits more than 20 systems, including SkillSpector and LlamaIndex, and 13 charsets such as UTF-16 and GBK. It finds that security scanners and the downstream components that consume the same input often handle charsets differently, so scanned content is not what gets consumed. The authors' PoisonedChar framework lets over 80% of inputs that a scanner blocks in plain text slip past it in several settings. End-to-end attack success stays limited by LLM safety alignment. This summary is based on the abstract only, since the full paper text was not available.

## Lessons

- Scanner and consumer can decode the same bytes differently. Check that the scanner sees what the downstream component will actually read. - _"we show that charset-induced violations of the "what you scan is what you consume" principle are widespread"_
- Re-encoding a payload that a scanner blocks in plain text can be enough to get it past the scanner, which makes the scanner an unreliable control for skills and knowledge-base content. - _"PoisonedChar enables over 80% of inputs blocked in plain text to evade security scanners in several settings"_
- The work measures scanner evasion, not jailbreaking. Model safety alignment still limits how far an evaded payload gets, so this is a gap in layered defense rather than a full compromise. - _"although end-to-end attack success remains limited by LLM safety alignment"_
- The authors propose a lightweight mojibake detector (mojibake is garbled text produced by decoding bytes with the wrong charset) and design principles for charset robustness in scanners and pipelines. - _"including a lightweight mojibake detector and general design principles for enhancing charset robustness in security scanners and LLM application pipelines"_

## Threat · Conditions · Mitigations

- **Threat:** Payloads that a security scanner would block can be re-encoded in another charset so the scanner misses them while the downstream consumer (a knowledge base, agent skill loader or similar) still reads them.
- **Conditions:** A scanner and its downstream consumer handle charsets differently; the abstract names UTF-16 and GBK as examples. Evasion rates above 80% were reported in several settings, not all, and end-to-end success is limited by LLM safety alignment.
- **Mitigations:** Make scanners decode and normalize input the way the consumer does, follow the authors' charset-robustness design principles, and add a mojibake detector as a second signal.

---

**Topic:** AI Security  ·  **Domain:** Guardrails & Defensive Tooling  
**Source:** [USENIX Security (via arXiv)](http://arxiv.org/abs/2612.10582v3)  ·  **Retrieved:** 2026-12-10  
**Scores:** Newness 58 · Novelty 60 · Relevance 70 · Credibility 72 · **Composite 64** _(each 0-100)_  
**Tags:** `charset`, `scanner-evasion`, `agent-skills`, `rag`, `smuggling`, `guardrails`, `usenix-security`, `llm-pipeline`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Invisible Unicode and tag-character smuggling entries and the SkillCheck-Free skill linter in data/ai-security.json, plus the Unit 42 ClawHub item on scanner evasion by inflating file size. Delta: scanner evasion through charset conversion differences, measured across 20+ systems and 13 charsets.

_Source: [http://arxiv.org/abs/2612.10582v3](http://arxiv.org/abs/2612.10582v3)_  ·  [← back to index](../README.md)
