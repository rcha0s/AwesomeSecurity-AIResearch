# Researchers show charset tricks let payloads slip past LLM pipeline security scanners

**Published:** Dec 7, 2026

> **Takeaway:** Scan the exact decoded text the model will see; a scanner that reads a different charset than the consumer can be bypassed by re-encoding.

## TL;DR

A USENIX Security paper audited more than 20 systems (including SkillSpector and LlamaIndex) and 13 character sets (including UTF-16 and GBK). It found the scanner and the downstream consumer often decode the same bytes differently. The authors' PoisonedChar framework lets over 80% of inputs that a scanner blocks in plain text evade it in several settings, though end-to-end attack success is limited by model safety alignment.

## Lessons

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
**Source:** [USENIX Security (via arXiv)](http://arxiv.org/abs/2612.10582v4)  ·  **Retrieved:** 2026-12-12  
**Scores:** Newness 0 · Novelty 65 · Relevance 65 · Credibility 72 · **Composite 50** _(each 0-100)_  
**Tags:** `charset-smuggling`, `scanner-evasion`, `agent-skills`, `rag`, `mojibake`, `usenix-security`, `guardrail-bypass`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: No charset/mojibake/UTF-16/GBK entry found. Nearest: ai-security.json 'ASCII Smuggling Crosses Over From AI Prompt-Injection Research Into Mainstream Phishing Evasion' (line ~3344) and product-security.json 'Ghost Bits Unicode trick lets payloads slip past WAFs' (line ~8919), both scanner/parser differentials via Unicode, so a variation but with a new charset-level scanner-vs-consumer angle for skill and knowledge-base scanners.

_Source: [http://arxiv.org/abs/2612.10582v4](http://arxiv.org/abs/2612.10582v4)_  ·  [← back to index](../README.md)
