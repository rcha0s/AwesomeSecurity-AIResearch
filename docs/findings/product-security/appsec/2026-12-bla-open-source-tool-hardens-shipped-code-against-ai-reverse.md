# BLA open-source tool hardens shipped code against AI reverse-engineering agents

**Published:** Dec 10, 2026

> **Takeaway:** Hardening against AI reverse-engineering agents raises effort a few times over at best; keep real secrets off the client.

## TL;DR

BLA is an open-source MCP (Model Context Protocol) server and CLI that rewrites build outputs (JS, Electron ASAR, WASM, Python, binaries, SQLite, GGUF and Safetensors) to waste the time and tokens of AI reverse-engineering agents, using decoys, analyzer budget limits and integrity seals. Its own evidence table is candid: most analyzer limits can be raised by the caller, a shell agent still passed all reconstruction checks, and full static seed folding with unkeyed re-sealing still defeated it. The maintainers report modeled token amplification of 105.6x to 4,817.7x, but measured agent input tokens rose only 1.86 to 3.58 times.

## Lessons

- Obfuscation against AI agents buys cost, not secrecy. The maintainers say so directly and advise keeping secrets server-side. - _"BLA raises analysis cost. It does not encrypt an application or guarantee secrecy from a determined analyst."_
- Measured agent cost impact was far below the modeled figure, and the agent still reconstructed the target. Treat modeled amplification claims as marketing until agent runs confirm them. - _"Net input-token use rose 1.86 to 3.58 times on four gate-passing fixtures."_
- Size-based traps that trip a default analyzer budget are cheap to bypass when the analyzer tells the agent which limit to raise. - _"Most of REA's budgets are defaults the caller can raise."_
- In the maintainers' black-box red-blue test, unkeyed integrity seals remained recomputable by an attacker who can read the runtime. - _"Full static seed folding and unkeyed re-sealing still succeeded."_

## Threat · Conditions · Mitigations

- **Threat:** AI reverse-engineering agents can unpack ASAR archives, recover SourceMaps, trace IPC bridges and inspect WASM, SQLite and model files in client-shipped artifacts, exposing business logic and embedded secrets.
- **Conditions:** Applies to software shipped to user-controlled devices. The protection raises analysis cost only; per the maintainers' red-blue results, an attacker who folds the runtime seed and recomputes unkeyed seals still wins, and many analyzer budgets are caller-adjustable.
- **Mitigations:** Harden build outputs (dry run first, then apply), verify with your own tests, keep private API keys and signing keys server-side, and rely on code signing and server-side validation for real security.

---

**Topic:** Product Security  ·  **Domain:** Application Security  
**Source:** [tl;dr sec (curator link)](https://github.com/qybaihe/bla)  ·  **Retrieved:** 2026-12-10  
**Scores:** Newness 58 · Novelty 70 · Relevance 70 · Credibility 70 · **Composite 67** _(each 0-100)_  
**Tags:** `reverse-engineering`, `obfuscation`, `ai-agents`, `electron`, `wasm`, `anti-tamper`, `mcp`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Classic JavaScript and native obfuscators and anti-debug packers; the project's own comparison target is the morluto/rea reverse-engineering agent. No equivalent entry found in the repo data.

_Source: [https://github.com/qybaihe/bla](https://github.com/qybaihe/bla)_  ·  [← back to index](../README.md)
