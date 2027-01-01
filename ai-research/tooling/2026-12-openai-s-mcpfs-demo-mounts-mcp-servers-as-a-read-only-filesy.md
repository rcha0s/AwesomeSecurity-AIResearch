# OpenAI's mcpfs demo mounts MCP servers as a read-only filesystem

**Published:** Dec 1, 2026

> **Takeaway:** mcpfs lets anything with a shell, such as a coding agent, find and call MCP tools as files, but OpenAI says to use it only with servers you trust.

## TL;DR

OpenAI published mcpfs, a Linux tool that mounts one or more Model Context Protocol (MCP) servers as a read-only filesystem. Resources and skills become files, and each tool becomes a Bash script that takes named options or JSON. It runs as a local FUSE mount or is shared into a Linux virtual machine. OpenAI calls it a developer demo that is not production ready.

## Lessons

- Each tool is a script that documents itself, so an agent can read one tool's schema when it needs it. - _"Open one as text to read its name, description, and schemas in comments above the executable logic."_
- Tool search runs on a local copy of the catalog, so it can work without a server request. - _"Search reads the catalog snapshot locally, so it can run without making an MCP request."_
- In the virtual machine setup, any process that can run the mounted tools can act with the backend's MCP credentials, so limit who can reach the mount. - _"A process that can execute the mounted tools can act with the backend's MCP credentials."_
- Calls start to be cancelled after five seconds without a response, and a cancelled call may still have taken effect. Check remote state before you retry a write. - _"A timed-out tool may already have changed remote state."_

---

**Topic:** AI Research  ·  **Domain:** Tooling & Serving  
**Source:** [openai/mcpfs](https://github.com/openai/mcpfs)  ·  **Author:** openai  ·  **Retrieved:** 2026-12-29  
**Scores:** Newness 17 · Novelty 62 · Relevance 68 · Credibility 50 · **Composite 51** _(each 0-100)_  
**Tags:** `mcp`, `tool-design`, `filesystem`, `harness-engineering`, `openai`, `fuse`, `skills`  
**Source-checked (automated):** the lesson quotes were found in the source and a second model pass did not refute them (not human review) · closest prior art: No pool entry covers MCP exposed as a filesystem. The nearest are the claims that too many visible tools degrade agents and that tool responses should be concise.

_Source: [https://github.com/openai/mcpfs](https://github.com/openai/mcpfs)_  ·  [← back to index](../README.md)
