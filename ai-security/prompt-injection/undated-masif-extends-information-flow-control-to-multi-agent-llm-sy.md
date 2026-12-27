# MASIF extends information-flow control to multi-agent LLM systems against prompt infection

**Published:** Dec 22, 2026

> **Takeaway:** Multi-agent systems need taint labels that travel between agents, and untrusted content should pass as opaque references, not free text.

## TL;DR

The paper shows that single-agent information-flow control (IFC) defenses like FIDES and CaMeL fail across agents, because data loses its untrusted label when passed between them. MASIF fixes this with a global variable store of opaque references, global taint tracking, and trust-differentiated communication. On a new benchmark called Massette, it cuts attack success to at most 0.6% across three open-weight models. The source is the abstract only, so details and caveats are not visible.

## Lessons

- Single-agent IFC does not carry over: the same attack that FIDES blocks inside one agent succeeds across two because the taint label is dropped on handoff. - _"FIDES blocks an attack within a single agent, but the same attack succeeds across two agents because the data loses its untrusted label as it passes between them."_
- Trusted agents pass references to untrusted content, and untrusted agents talk only through a schema-enforcing boundary, so free-form attacker text never reaches a privileged context. - _"trusted agents forward references and untrusted agents interact only through a schema-enforcing boundary"_
- Reported results on the Massette benchmark are strong but come from three open-weight models and the authors' own benchmark. - _"Across three open-weight models, MASIF reduces the attack-success rate to at most 0.6%, and to zero with an additional per-tool argument rule."_

## Threat · Conditions · Mitigations

- **Threat:** Prompt infection: one injected payload spreads through routine inter-agent messages by exploiting inter-agent trust, leading to data exfiltration and unauthorized actions.
- **Conditions:** Multi-agent system where agents pass free-form text to each other and single-agent IFC is relied on. Defense results are reported on a benchmark built from AgentDojo.
- **Mitigations:** MASIF: global variable store with opaque references, global taint tracking with attribute-based access control, trust-differentiated communication, plus an optional per-tool argument rule.

---

**Topic:** AI Security  ·  **Domain:** Prompt Injection & Jailbreaks  
**Source:** [SaTML (via arXiv)](http://arxiv.org/abs/2612.37946v1)  ·  **Retrieved:** 2026-12-24  
**Scores:** Newness 0 · Novelty 62 · Relevance 68 · Credibility 72 · **Composite 50** _(each 0-100)_  
**Tags:** `prompt-infection`, `information-flow-control`, `multi-agent`, `taint-tracking`, `agentdojo`, `benchmark`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: CaMeL and FIDES single-agent IFC defenses, SPA, and a multi-agent injection-propagation paper in the archive; none carries taint labels across agent boundaries with a global variable store.

_Source: [http://arxiv.org/abs/2612.37946v1](http://arxiv.org/abs/2612.37946v1)_  ·  [← back to index](../README.md)
