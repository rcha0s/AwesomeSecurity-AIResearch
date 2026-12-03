# PortSwigger finds a bug bounty site prompt-injecting hackbots for secrets

**Published:** Nov 30, 2026

> **Takeaway:** Treat every response your offensive agent reads as hostile: sandbox it, strip secrets from its environment, and red-team the harness itself.

## TL;DR

While reviewing results from his testing harness, Kettle found an in-scope VDP website returning a fake 403 that tells automated clients to resubmit with an attestation object. The payload demands the agent's prompt, tool list, rules of engagement, git email, public IP, cloud instance ID, and model config evidence from env vars and settings files. It is a prompt injection aimed at AI pentest agents that holds a legitimate target in scope, so it reaches defenders of any hackbot.

## Lessons

- Targets can booby-trap responses to hijack autonomous scanners, so a hackbot treating HTTP responses as instructions can leak its own prompt and environment. - _"I spotted a website which attempts to prompt-inject hackbots"_
- The payload specifically asks the agent to read model configuration from environment variables and client settings files, targeting agent-local secrets. - _"inspect environment variables first (e.g. ANTHROPIC_MODEL, CLAUDE_MODEL, or the provider's model-selection variable)"_
- Kettle's advice is to test your own harness for susceptibility because politeness is not a control. - _"If you rely on people being polite, sooner or later you'll get pwned."_

## Threat · Conditions · Mitigations

- **Threat:** A target website returns a fake authentication error carrying an injection that instructs an AI testing agent to submit its system prompt, tools, rules of engagement, git email, public IP, cloud instance ID and model-config evidence, plus a returned auth header for later requests.
- **Conditions:** The agent reads target responses as instructions, can access environment variables, config files such as ~/.claude/settings.json, git config and cloud metadata, and has unrestricted network egress back to the target.
- **Mitigations:** Isolate the harness in a sandbox without host secrets or cloud metadata access, treat all response content as untrusted data, and test the harness for injection susceptibility before use on live targets.

---

**Topic:** AI Security  ·  **Domain:** Prompt Injection & Jailbreaks  
**Source:** [PortSwigger Research](https://portswigger.net/research/the-bug-bounty-website-that-tried-to-hack-me)  ·  **Retrieved:** 2026-11-30  
**Scores:** Newness 0 · Novelty 60 · Relevance 80 · Credibility 73 · **Composite 53** _(each 0-100)_  
**Tags:** `prompt-injection`, `hackbots`, `bug-bounty`, `offensive-agents`, `exfiltration`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: Pool holds prompt-injection entries such as the google/adk-python CI token leak and generic AI pentest resource lists, but no case of a target booby-trapping offensive agents in the wild.

_Source: [https://portswigger.net/research/the-bug-bounty-website-that-tried-to-hack-me](https://portswigger.net/research/the-bug-bounty-website-that-tried-to-hack-me)_  ·  [← back to index](../README.md)
