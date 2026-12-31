# MnemBound benchmark shows multi-tenant agent memory fabricates events across tenant boundaries

**Published:** Dec 29, 2026

> **Takeaway:** Per-fragment access control and provenance do not make recall safe. Keep retrieval inside one tenant boundary. Have the memory store tell the verifier whether fragments share a boundary.

## TL;DR

The ACSAC 2026 paper names a memory failure it calls fragment-faithful, event-false recall: even with access control and valid provenance on every retrieved fragment, an agent can combine fragments from different tenants into an event that never happened in any one tenant. On a controlled benchmark of 14,400 responses from two open-weights models, retrieval that stayed inside one boundary gave 0 of 2,400 invalid recalls, while retrieval that crossed boundaries gave 2,378 of 2,400 (99.1%). The authors say the rate only applies once cross-tenant evidence reaches the context, and that a store-supplied signal of whether fragments share a boundary is needed to verify recall.

## Lessons

- Authorization and provenance checked per fragment do not guarantee the composed answer is correct, so a new class of cross-tenant failure exists even without any leak or attacker. - _"fragment-level authorization and provenance do not imply event-level correctness"_
- Keeping retrieval inside a single tenant boundary removed the failure entirely, while mixing tenants in context produced it almost every time on the benchmark. - _"boundary-preserving retrieval produces 0 of 2,400 boundary-invalid recalls, while cross-boundary retrieval produces 2,378 of 2,400 boundary-invalid recalls (99.1%)"_
- Prompt-level fixes and per-tenant formatting did not materially reduce the failure. The control has to be in retrieval, not in instructions. - _"Neither cautious prompting nor per-tenant block rendering materially reduces the failure."_
- Post-hoc verification needs a trusted signal from the store about whether the supplying fragments share a boundary; opaque provenance alone is not enough, and the signal need not reveal tenant identity. - _"reliable verification requires a trusted signal of whether the supplying fragments share a boundary, which a store can provide without revealing tenant identity"_
- The 99.1% figure is conditional on cross-tenant evidence already being in the context; it is not a measured rate for deployed systems. - _"This is a failure rate conditional on exposure: it measures what the agent does once evidence from several tenants reaches its context"_

## Threat · Conditions · Mitigations

- **Threat:** In a multi-tenant agent memory, evidence from several tenants reaches the agent's context and the agent composes an event that matches no single tenant, fabricating facts across confidentiality boundaries.
- **Conditions:** Retrieval returns fragments from more than one tenant boundary into the same context; access control and fragment provenance are enforced and give no warning. The reported rates come from a controlled benchmark on two open-weights instruction-tuned models.
- **Mitigations:** Keep retrieval inside one tenant boundary per recall, and have the store give the verifier a trusted same-boundary signal without revealing tenant identity; cautious prompting and per-tenant block rendering did not reduce the failure.

---

**Topic:** AI Security  ·  **Domain:** Memory, RAG & Data Poisoning  
**Source:** [Hugging Face Daily Papers](https://arxiv.org/abs/2612.46914)  ·  **Retrieved:** 2026-12-31  
**Scores:** Newness 0 · Novelty 60 · Relevance 62 · Credibility 46 · **Composite 44** _(each 0-100)_  
**Tags:** `agent-memory`, `multi-tenant`, `provenance`, `rag`, `benchmark`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Self-evolving LLM agents leak policy-denied data across contexts through learned memory (arXiv 2612.07857) and the memory-poisoning claims cover cross-session memory risk; the new part is the compositional event-level fabrication under valid access control and provenance, measured on a benchmark.

_Source: [https://arxiv.org/abs/2612.46914](https://arxiv.org/abs/2612.46914)_  ·  [← back to index](../README.md)
