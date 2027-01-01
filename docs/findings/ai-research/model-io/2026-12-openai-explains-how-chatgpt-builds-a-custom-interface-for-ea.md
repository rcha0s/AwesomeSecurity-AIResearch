# OpenAI explains how ChatGPT builds a custom interface for each answer

**Published:** Dec 18, 2026

> **Takeaway:** To let a model generate interfaces, give it familiar syntax and good defaults, sandbox what it writes, and try to leak data out of it.

## TL;DR

OpenAI describes Intelligent UI, a response format in which the model writes Markdown, JSX (HTML-like component markup) and JavaScript that ChatGPT compiles and shows while the answer is still streaming. The model's code runs on the user's device in an isolated sandbox with a limited API. OpenAI attacked its own design with automated red-teaming, including attempts to send synthetic data to a decoy endpoint, and hardened it until its best models no longer succeeded. Early load tests more than doubled server CPU use, which OpenAI says it later cut to a low single-digit percentage increase.

## Lessons

- Building on syntax the model already knows leaves training effort for judgment. - _"This meant that as we trained each model for Intelligent UI, it could lean more on familiar knowledge and allow us to spend our time teaching it taste and judgment instead of a new syntax."_
- Strong component defaults save tokens and leave the model fewer choices to get wrong. - _"The more layout, styling, and behavior each component supplies by default, the fewer decisions the model has to get right on that single pass and fewer tokens it has to spend on the details."_
- Interface code written by a model is untrusted and needs its own sandbox, away from the page. - _"The code runs in the sandbox and sends safe UI updates through the runtime to the renderer, which applies them to the answer."_
- OpenAI tested the sandbox by having its own models try to send data out, and fixed what worked. - _"Any successful attempts were then hardened until our most sophisticated models could no longer succeed."_

---

**Topic:** AI Research  ·  **Domain:** Model I/O & Cost  
**Source:** [OpenAI Blog](https://openai.com/index/how-we-built-intelligent-ui)  ·  **Retrieved:** 2026-12-27  
**Scores:** Newness 17 · Novelty 58 · Relevance 64 · Credibility 73 · **Composite 52** _(each 0-100)_  
**Tags:** `generative-ui`, `jsx`, `streaming`, `sandbox`, `token-efficiency`, `chatgpt`, `openai`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: The pool covers structured output and artifacts, but no lab account of a streamed, compiled interface format.

_Source: [https://openai.com/index/how-we-built-intelligent-ui](https://openai.com/index/how-we-built-intelligent-ui)_  ·  [← back to index](../README.md)
