# Charset tricks let payloads slip past LLM pipeline security scanners

**Published:** Dec 7, 2026

> **Takeaway:** A scanner verdict on a knowledge-base file or agent skill only counts if the scanner decodes the content exactly as the downstream consumer will.

## TL;DR

A USENIX Security paper audits more than 20 systems (including SkillSpector and LlamaIndex) and 13 charsets such as UTF-16 and GBK. It finds that scanners and the components that later read the same content often handle character sets differently, so what is scanned is not what is consumed. The authors' PoisonedChar framework built payloads on three attack vectors, and in several settings over 80% of inputs blocked in plain text got through after transformation.

## Lessons

- The paper names three charset-processing gaps between security scanners and downstream consumers as an overlooked attack surface in LLM application pipelines. - _"an attack surface arising from three significant yet overlooked charset-processing gaps between security scanners and downstream consumers"_
- The gap is widespread: the audit covered more than 20 systems, including a skill scanner and a RAG framework, across 13 charsets. - _"Through an audit of more than 20 systems (e.g., SkillSpector, LlamaIndex) and 13 charsets (e.g., UTF-16, GBK)"_
- Transformed payloads defeat scanners at a high rate in some settings, well above what plain-text payloads achieve. - _"more than 80% of inputs blocked in plain text were allowed after transformation by PoisonedChar"_
- Proposed countermeasures are a lightweight mojibake (garbled-text) detector and charset-robustness design principles for scanners and pipelines. - _"including a lightweight mojibake detector and general design principles for enhancing charset robustness in security scanners and LLM application pipelines"_

## Threat · Conditions · Mitigations

- **Threat:** An attacker encodes a malicious skill or knowledge-base file so the scanner reads it as harmless while the downstream consumer decodes it into a working payload.
- **Conditions:** The scanner and the consumer decode the same bytes with different charset handling; only the abstract is available, so exact affected product versions are unknown.
- **Mitigations:** Normalize or reject unexpected charsets before scanning, scan the decoded form the consumer will see, and add a mojibake detector as the authors propose.

---

**Topic:** AI Security  ·  **Domain:** MCP, Tools & Skills  
**Source:** [USENIX Security (via arXiv)](http://arxiv.org/abs/2612.10582v2)  ·  **Retrieved:** 2026-12-09  
**Scores:** Newness 0 · Novelty 60 · Relevance 78 · Credibility 72 · **Composite 52** _(each 0-100)_  
**Tags:** `charset-smuggling`, `scanner-bypass`, `agent-skills`, `rag`, `llm-pipeline`, `poisonedchar`, `usenix-security`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Nearest pool entry is the Microsoft ASCII-smuggling piece (invisible tag characters, human vs. model view); this paper targets scanner-vs-consumer charset decoding mismatches, which is a different mechanism. Existing scanner claims cover cross-skill cascades and model-scanner sufficiency, not charset gaps.

_Source: [http://arxiv.org/abs/2612.10582v2](http://arxiv.org/abs/2612.10582v2)_  ·  [← back to index](../README.md)
