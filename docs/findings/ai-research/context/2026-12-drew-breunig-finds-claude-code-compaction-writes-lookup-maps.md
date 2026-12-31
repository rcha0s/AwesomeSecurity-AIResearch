# Drew Breunig finds Claude Code compaction writes lookup maps, not detailed summaries

**Published:** Dec 29, 2026

> **Takeaway:** Keep your traces, retest long-session behavior when the model or harness changes, and invest in making the repo reflect what you want rather than in model-specific quirks.

## TL;DR

After a hunch that Claude Code compaction got worse, the author compared his traces and Claude Code's public source. The compaction prompt dropped its analysis scratchpad on December 9th, and Opus 5.6 now writes much shorter Files and Code sections while echoing more raw user messages. Because Opus 5.6 also reads about twice as many files per call, the first turn after compaction holds 2.6x more file text than summary text, so the environment can override the conversation's intent.

## Lessons

- A harness prompt change shipped quietly. The analysis section was removed after two months of testing, and compaction got faster (median 62s to 36s on Opus 5.5) but changed what the summary retains. - _"After two months of testing, and seven candidate prompts, this section was removed for good on December 9th."_
- Post-compaction summaries became an index for grep and file reads instead of a record of work. Details must be re-fetched, and detached user messages lose context. - _"What’s left is a map tailored for `grep` and other file reading."_
- After compaction, the files the model re-reads can outweigh the summary, so repo state and scratch files steer the agent more than the conversation. Keep the environment clean and current. - _"Opus 5.6 has already read more than twice as much content from files as the summary."_

---

**Topic:** AI Research  ·  **Domain:** Retrieval, Prompting & Context  
**Source:** [source](https://www.dbreunig.com/2026/12/29/can-you-master-a-tool-you-can-t-understand.html)  ·  **Retrieved:** 2026-12-30  
**Scores:** Newness 18 · Novelty 58 · Relevance 72 · Credibility 52 · **Composite 51** _(each 0-100)_  
**Tags:** `compaction`, `claude-code`, `context-engineering`, `agent-traces`, `model-change`, `harness-behavior`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review)

_Source: [https://www.dbreunig.com/2026/12/29/can-you-master-a-tool-you-can-t-understand.html](https://www.dbreunig.com/2026/12/29/can-you-master-a-tool-you-can-t-understand.html)_  ·  [← back to index](../README.md)
