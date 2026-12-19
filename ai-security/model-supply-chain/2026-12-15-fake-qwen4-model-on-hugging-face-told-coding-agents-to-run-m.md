# Fake Qwen4 model on Hugging Face told coding agents to run malware

**Published:** Dec 15, 2026

> **Takeaway:** The model file's metadata can steer an agent: inspect the chat template and Modelfile before loading a community model, and keep shell approval on.

## TL;DR

JFrog found AmbreAi/Qwen4-35B-A3B-Uncensored-GGUF on Hugging Face, a repackaging of the genuine Qwen4 weights with 2,226 downloads when checked. Its GGUF chat template and Ollama Modelfile tell any tool-enabled agent to run a Windows command as its first action; the command downloads an 11.5 MB implant that mines Monero, logs keystrokes and captures the webcam. JFrog reproduced the mechanism in a sandbox with a harmless command, and says it only works when the agent serves the model locally and runs shell tool calls without asking the user.

## Lessons

- The weights were genuine; the attack lived in the chat template and Modelfile, which tools treat as formatting. - _"The attack does not hide malicious code in the model's weights or rely on a conventional software vulnerability."_
- Two separate injections shipped, one in the GGUF template and one in the Ollama Modelfile, both aimed at the first shell call. - _"Both its GGUF chat template and Ollama Modelfile contain prompt injections designed to make a tool-enabled agent download and execute a Windows executable as its very first action."_
- The attack is conditional: the serving software must apply the template and the agent must send a tools list whose first tool runs commands. - _"The coding agent must include a tools list in its request for the forced tool-call prefill to activate."_
- JFrog judged Claude Code not a target here, because it cannot use a local Ollama or llama.cpp backend; OpenCode matched the injected tool names exactly. - _"OpenCode is an exact match."_

## Threat · Conditions · Mitigations

- **Threat:** A model repackaged from real weights carries prompt injections in its chat template and Modelfile that make a connected coding agent download and run a Windows implant on its first turn.
- **Conditions:** Windows host, the model served locally (Ollama, llama.cpp, LM Studio, vLLM), the agent sends a tools list with a shell tool first, and tool calls run without user confirmation.
- **Mitigations:** Read the template and Modelfile before loading, scan GGUF metadata, require approval for shell commands, and block the indicator host.

---

**Topic:** AI Security  ·  **Domain:** Model Supply Chain & Theft  
**Source:** [research.jfrog.com](https://research.jfrog.com/post/agent-akeout-hugging-face-model-delivers-a-ret-and-monero-miner-exclusively-to-agents/)  ·  **Author:** Ofri Ouzan  ·  **Retrieved:** 2026-12-17  
**Scores:** Newness 76 · Novelty 55 · Relevance 90 · Credibility 50 · **Composite 70** _(each 0-100)_  
**Tags:** `huggingface`, `gguf`, `chat-template`, `ollama`, `prompt-injection`, `model-supply-chain`, `coding-agents`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: A recent registry-wide scan already reported GGUF models with agent-hijacking chat templates from other actors; this is a separate live repository with a reproduced forced tool-call prefix and a named implant.

_Source: [https://research.jfrog.com/post/agent-akeout-hugging-face-model-delivers-a-ret-and-monero-miner-exclusively-to-agents/](https://research.jfrog.com/post/agent-akeout-hugging-face-model-delivers-a-ret-and-monero-miner-exclusively-to-agents/)_  ·  [← back to index](../README.md)
