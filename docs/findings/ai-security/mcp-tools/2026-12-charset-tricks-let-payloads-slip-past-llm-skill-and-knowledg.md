# Charset tricks let payloads slip past LLM skill and knowledge scanners

**Published:** Dec 7, 2026

> **Takeaway:** Make scanners normalize content to the same encoding the downstream consumer uses, or they will approve content they never actually read.

## TL;DR

Researchers found that security scanners and the LLM pipelines behind them often read the same file under different character encodings. They audited more than 20 systems, including SkillSpector and LlamaIndex, across 13 charsets such as UTF-16 and GBK. Their PoisonedChar framework got over 80% of inputs that were blocked in plain text through after a charset transformation in several settings.

## Lessons

- Scanners and downstream consumers disagree on charset handling, so the 'what you scan is what you consume' rule is widely broken in LLM pipelines. - _"Through an audit of more than 20 systems (e.g., SkillSpector, LlamaIndex) and 13 charsets (e.g., UTF-16, GBK)"_
- Re-encoding a blocked payload can flip the scanner verdict to allowed at a high rate, so a plain-text-only test of a scanner overstates its coverage. - _"In several evaluated settings, more than 80% of inputs blocked in plain text were allowed after transformation by PoisonedChar."_
- The authors propose a lightweight mojibake (garbled-text) detector and general design principles to make scanners robust to charsets. - _"including a lightweight mojibake detector and general design principles for enhancing charset robustness in security scanners and LLM application pipelines"_

## Threat · Conditions · Mitigations

- **Threat:** Attackers encode malicious skill or knowledge-base content in a charset the scanner misreads but the LLM pipeline decodes correctly.
- **Conditions:** A scanner and its downstream consumer handle charsets differently; the paper measured this in more than 20 audited systems.
- **Mitigations:** Normalize content to a single encoding before scanning, scan the decoded form the consumer will use, and add a mojibake detector.

---

**Topic:** AI Security  ·  **Domain:** MCP, Tools & Skills  
**Source:** [USENIX Security (via arXiv)](http://arxiv.org/abs/2612.10582v1)  ·  **Retrieved:** 2026-12-08  
**Scores:** Newness 65 · Novelty 72 · Relevance 78 · Credibility 72 · **Composite 72** _(each 0-100)_  
**Tags:** `charset`, `scanner-evasion`, `agent-skills`, `rag`, `poisonedchar`, `usenix-security`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: 'ASCII Smuggling Crosses Over From AI Prompt-Injection Research Into Mainstream Phishing Evasion' and 'Build a tuned Unicode Tags-block detector' (data/ai-security.json) cover Unicode hiding, not charset mismatch between scanner and consumer.

_Source: [http://arxiv.org/abs/2612.10582v1](http://arxiv.org/abs/2612.10582v1)_  ·  [← back to index](../README.md)
