# Study finds no detectable gain from expert personas in AI code review

**Published:** Dec 19, 2026

> **Takeaway:** Score an AI reviewer on whether it names the real flaw, because prompts that raise more alerts raise false alarms too.

## TL;DR

Researchers ran AI code reviewers on 540 C/C++ functions and scored whether each alert named the actual flaw. Changing the prompt moved how often three small open models flagged vulnerable functions, from 31.7% to 76.1%, and false alarms rose along with it. Among the vulnerable functions they flagged, the share where they named the right kind of flaw stayed between 19.3% and 22.8%. The paper is under review, and its main results come from 7-8B models reading single functions, so a persona may still help in other setups.

## Lessons

- Prompts mostly change how often a reviewer raises an alert, not how often it names the right flaw. - _"Correct identification of the CWE family stays between 19.3% and 22.8% of flagged vulnerable functions, and adding an expert persona to an otherwise identical prompt yields no statistically detectable improvement."_
- Most alerts the small models raised on vulnerable code named a different flaw. - _"Of the 4,680 pooled LLM responses that flag a vulnerable item, 20.7% identify the labeled CWE family, while 79.3% identify a different defect."_
- Commercial models also lose many correct verdicts once the flaw itself must be named. - _"Requiring defect identification cuts the correct responses of Claude-sonnet-5 from 2,640 to 1,733 of 4,860. The correct responses of Gpt-5-mini fall from 2,485 to 844."_

---

**Topic:** Product Security  ·  **Domain:** AI in the SDLC  
**Source:** [arXiv](https://arxiv.org/abs/2612.31867)  ·  **Retrieved:** 2026-12-27  
**Scores:** Newness 18 · Novelty 76 · Relevance 88 · Credibility 51 · **Composite 61** _(each 0-100)_  
**Tags:** `ai-code-review`, `vulnerability-detection`, `prompting`, `evals`, `sast`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: The pool holds work on AI review accuracy; this separates how loud a reviewer is from whether it names the real flaw.

_Source: [https://arxiv.org/abs/2612.31867](https://arxiv.org/abs/2612.31867)_  ·  [← back to index](../README.md)
