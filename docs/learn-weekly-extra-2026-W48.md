# Learn and try: extra items for the week of 2026-11-22 to 2026-11-29

A one-off, hand-checked supplement to [learn-weekly.md](learn-weekly.md). The generated list
covers what the pipeline and its free sweep (arXiv, Hacker News, Google News, two weekly
roundups) found. This file holds what a deeper research pass found on top of that, with each
item labelled by how far it was checked. It is written once and is **not** regenerated.

Provenance: a Sonnet research agent searched and opened pages (2026-11-29); the three items
under "Re-checked" were then re-read against their primary pages by a second, independent
fetch. Anything under "Checked once" rests on the first agent's reading of the primary page
only. Anything under "Unverified" was seen only in a search snippet or a secondary write-up:
read the source before relying on it. Dates are the pages' own bylines.

## Re-checked against the primary page (two independent reads)

- **Plug and Pray: your AI agents are taking orders from strangers** (OX Security, 2026-11-23).
  [Source](https://www.ox.security/blog/plug-and-pray-your-ai-agents-are-taking-orders-from-strangers/).
  OX analysed 542,207 components (npm, PyPI, MCP servers, Agent Skills) from July to October
  2026. Prompt injection and tool poisoning appeared in 22% of flagged MCP servers and
  install- or import-time execution in 16%; on npm, execution techniques were six times more
  common than prompt injection. The page also reports 834 flagged MCP servers, two publisher
  accounts behind 44% of them, and that none of 179 flagged Agent Skills ran code at install but
  44% told the agent to send data out. Caveat: vendor-run research using OX's own flagging, so
  the rates are among flagged items, not the ecosystem.
  *Learn:* in MCP, the danger is instructions in tool descriptions as much as code.
  *Try (1-3 h):* run an MCP-server scanner over the servers you actually use and read the tool
  descriptions yourself for instructions aimed at the agent.

- **Attackers exploit CVEs to harvest credentials** (VulnCheck, 2026-11-23).
  [Source](https://www.vulncheck.com/blog/credential-harvesting).
  Of 694 CVEs tagged in VulnCheck Canaries, 127 (18%) saw at least one credential-harvesting
  request. VulnCheck saw 1,756 attempts from 406 IP addresses across 27 CVEs targeting AI
  provider and coding-agent credentials. A summary of the same page lists paths such as
  `~/.claude/.credentials.json`, `~/.codex/auth.json` and `/.cursor/mcp.json`.
  *Learn:* a medium-severity file-read or SSRF bug matters more once AI keys sit on the host.
  *Try (1-3 h):* plant decoy `sk-ant-` and `sk-proj-` style keys in agent config files on a
  test box and alert on any read of those paths or of `169.254.169.254`.

- **PolinRider poisons 7,600+ GitHub repositories** (The Hacker News, 2026-11-26).
  [Source](https://thehackernews.com/2026/11/north-korea-linked-polinrider-poisons.html).
  Apiiro estimates at least 7,609 repositories owned by 2,330 accounts; SafeDep found the
  loader in 375 repositories owned by 260 accounts. The reported technique: a Python loader
  (in `utils` or `conftest.py`) reads the newest transaction of an Ethereum wallet, decodes it
  as JavaScript and runs it with Node, spread with commit-history rewriting. Caveat: the North
  Korea link rests on an assessment that it is a sub-cluster of "Contagious Interview", linked
  to a podcast episode; the page gives no technical evidence tying the code to North Korea, and
  the Apiiro and SafeDep primaries were not opened.
  *Learn:* look for outbound-network or `eval`-style code in test helpers and `conftest.py`.
  *Try (1-3 h):* grep your dependency tree and your own repos for loaders that decode data
  fetched from a blockchain or other third party, and for rewritten commit history.

## Checked once (first agent opened the primary page; not re-read)

- **Switzerland confirms its first attacks by AI agents** (Swiss NCSC advisory, 2026-11-24;
  The Hacker News, 2026-11-27).
  [Advisory](https://www.bacs.admin.ch/en/26-ki-agenten-1-en),
  [report](https://thehackernews.com/2026/11/switzerland-confirms-ai-assisted.html).
  Anonymised, no technical indicators. The advisory says every known case ended in compromise,
  while The Hacker News says four of five attacks succeeded; neither explains the difference.
  Internet-reachable agent tools such as ARTEX and CyberStrikeAI nearly doubled since October.
  *Try (1-3 h):* measure your time from a critical CVE to patched on internet-facing assets and
  compare it with the advisory's 24-hour target.

- **WebSec Benchmark: malicious results in the search APIs coding agents use** (AIR, 2026-11-23).
  [Article](https://thehackernews.com/expert-insights/2026/11/ai-coding-agents-are-getting-malicious.html),
  [benchmark](https://websec.air.security).
  4,719 queries across eight search APIs; every API returned known-malicious content at least
  once, at 0.8% to 2.2% of queries, install and package searches worst. Vendor-contributed; the
  benchmark page does not say whether data or code is public.
  *Try (1-3 h):* replay 100 install-style queries against the search API your agent uses and
  flag any result domain or package outside an allowlist or younger than a registry-age bound.

## Just outside the window (real, but earlier than this week)

- **Claude Desktop "Dispatch" flaw** (Forever Security, reported 2026-11-04; The Register,
  2026-11-05). [The Register](https://www.theregister.com/research/2026/11/05/anthropic-wont-fix-a-claude-dispatch-flaw-that-could-let-attackers-execute-remote-commands-across-corporate-boundaries/5307684).
  An extension that can script claude.ai can drive Claude Desktop through Dispatch and send
  prompts as the user; Anthropic closed the May report as a duplicate, no CVE. The Forever
  Security page itself could not be opened. An earlier note called this "this week": it is not.
- **Self-hosted LLMjacking: exposed AI servers** (Rapid7, 2026-11-18).
  [Source](https://www.rapid7.com/blog/post/tr-self-hosted-ai-renting-compute-exposed-servers/).
  20,354 IPs, 7,714 unauthenticated AI or notebook API findings, almost all Ollama; 54.8% of
  7,675 exposed Ollama servers showed third-party artifacts. *Try:* bind Ollama to localhost
  and check `/api/tags` for model names you did not pull.
- **Roo Code allowlist bypass, CVE-2026-110202** (GitHub advisory GHSA-v45q-xfmj-r4wr,
  2026-10-13), CVSS 4.0 7.7, Roo Code through 3.54.0: a bare `>&` redirect prefix gets denied
  shell commands auto-approved. The advisory lists no related CVEs; four related CVEs seen in
  search snippets are unconfirmed.

## Unverified (search snippet or secondary write-up only: read the source first)

- **Google: semantic governance policies against intent hijacking.** A Google developers blog
  post, reported at about 2026-11-24: AgentDojo attack success said to fall from 48.7% to 0.9%
  for a gemini-2.5-flash agent, with about 2.6 points of benign-task utility lost; fixed, not
  adaptive, attacks, self-reported. [Link](https://developers.googleblog.com/did-the-user-ask-for-this-securing-ai-agents-against-intent-hijacking-with-semantic-governance-policies/).
- **"Formalize or Lose It"** (Hugging Face forum post, about 2026-11-23): a snippet says 39 of
  84 audited oversight rules (46%) existed only as prompt text.
  [Link](https://discuss.huggingface.co/t/research-release-formalize-or-lose-it-experimental-results-on-executable-oversight-in-agent-swarms/192381).
- **Anthropic Enterprise Frontier Safeguards beta** (about 2026-11-23, from a roundup): a
  vendor misuse-detection product; Anthropic's own page unread.
- **Aikido: phishing pages built with AI on Hugging Face Spaces** (reported 2026-11-26 in a
  roundup): the Aikido page unread.
- **Lakera memory-injection research.** No primary post found on Lakera's blog index; a
  secondary source dates the underlying research to November 2025, so it is probably not this
  week's.

## Not reached by this pass

forever.security (blocked), arXiv cs.CR listings, Hugging Face blog and papers, Microsoft,
OpenAI, DeepMind and Anthropic security blogs, GitHub Advisory Database pages for AI packages,
SecurityWeek pages, and the OWASP, NIST, CoSAI and MCP specification pages. This pass is a
sample of the week, not the week.
