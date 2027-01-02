# Awesome Security & AI Research

<p align="center"><a href="https://rcha0s.github.io/AwesomeSecurity-AIResearch/"><img src="docs/og.png" alt="Awesome Security & AI Research - a weekly, source-cited briefing" width="720"></a></p>

> A weekly, source-cited briefing on AI security, product security and applied AI research, plus a claim ledger that calls out what the field now believes, what changed and what got overturned.

![Updated](https://img.shields.io/badge/updated-2027--01--02-1f6feb) ![Vetted](https://img.shields.io/badge/vetted_findings-34-2da44e) ![Claims](https://img.shields.io/badge/standing_claims-87-6f42c1) ![License](https://img.shields.io/badge/content-CC--BY--4.0-8b949e)

**The site is the product: [rcha0s.github.io/AwesomeSecurity-AIResearch/](https://rcha0s.github.io/AwesomeSecurity-AIResearch/)**. Open the Briefing for this week, Claims for the ledger, Topics to browse by domain. Click any title for the full writeup with its sources; every view and finding has a link you can share.

## Your focus

_Your focus areas, last 7 days: most areas matched first, then newest._

1. **[A PyPI wallet-stealer operator rewrote fake MCP servers using scanner data](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=a-pypi-wallet-stealer-operator-rewrote-fake-mcp-8edde942e2#week)** · _Product Security · Dec 31, 2026_
2. **[Hugging Face ships Agentic Resource Discovery 1.0 and the Banyan open-data index](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=hugging-face-ships-agentic-resource-discovery-1-d7eb3a4a2f#week)** · _AI Research · Dec 30, 2026_
3. **[Commure CTO says AI agents write 70% of its insurance appeals](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=commure-cto-says-ai-agents-write-70-of-its-insur-da39492049#week)** · _AI Research · Dec 30, 2026_

## What to learn

_From the last 14 days: each has proof (the work itself or a measured comparison) and serves one of your goals; more independent sources rank first._

1. **[MnemBound benchmark shows multi-tenant agent memory fabricates events across tenant boundaries](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=mnembound-benchmark-shows-multi-tenant-agent-mem-dda52046c7#week)** · _AI Security · Dec 29, 2026_
2. **[Drew Breunig finds Claude Code compaction writes lookup maps, not detailed summaries](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=drew-breunig-finds-claude-code-compaction-writes-31423dc3b7#week)** · _AI Research · Dec 29, 2026_
3. **[MASIF extends information-flow control to multi-agent LLM systems against prompt infection](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=masif-extends-information-flow-control-to-multi-e819013bf5#week)** · _AI Security · Dec 22, 2026 · 2 sources_

## Biggest this week

_Most covered in the last 7 days; single-outlet patch notices are left out._

1. **[ProjectDiscovery's leaked CI token shipped signed stealer templates and secret-printing actions](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=projectdiscovery-s-leaked-ci-token-shipped-signe-88fe42228f#week)** · _Product Security · Jan 1, 2027 · 3 sources_

## This week's top stories

_The last 7 days, most covered first._

1. **[Zapier attacker used an employee account to query customer records and configs](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=zapier-attacker-used-an-employee-account-to-quer-1f8fb0f577#week)** · _Product Security · Jan 1, 2027_
2. **[oh-my-pi's AI bot follows rules an attacker planted in its notes](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=oh-my-pi-s-ai-bot-follows-rules-an-attacker-plan-b9341147f7#week)** · _AI Security · Dec 28, 2026_
3. **[AlmaLinux resets tracker passwords after suspected MantisBT zero-day breach](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=almalinux-resets-tracker-passwords-after-suspect-8be97ab101#week)** · _Product Security · Jan 2, 2027_

## Claim changes

_No claim changed in the last 7 days; the last change was Dec 23, 2026._

1. **Added:** [Install counts and audit badges do not show a skill is safe](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=install-counts-and-audit-badges-are-not-skill-safety-signals#claims) · _current · Dec 23, 2026 · 4 sources_  
   On the skills\[.\]sh agent-skill directory, install counts came from an unauthenticated report that could be inflated, and fake skills reached Hot and Trending lists while at least one showed passing…
2. **Added:** [Agent skill directory install counts and stars are not trust signals](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=skill-directory-popularity-is-not-trust#claims) · _current · Dec 21, 2026 · 2 sources_  
   Install counts, star counts and listing rank on agent-skill directories can be manufactured by an attacker, so a popular-looking skill repository can still be malware.
3. **Added:** [Honeytoken refusal strings can halt agents leaving their scope](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=honeytokens-can-halt-agents-leaving-scope#claims) · _current · Dec 4, 2026 · 1 source_  
   Honeytokens that double as refusal strings, so a model's response aborts when an agent reads one, can stop most agents that escape or exceed scope, with no false positives when the agent stays in…
4. **Last reversal:** [Constrained decoding wins for structured output, not TOON](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=constrained-decoding-for-structured-output#claims) · _current · Jul 28, 2026 · 1 source_  
   Replaces ~~Assumed TOON's input savings would carry to generation~~: Benchmarked head-to-head, plain JSON generation had the best one-shot and final accuracy while constrained decoding used the fewest tokens; TOON was outperformed by constrained decoding even on…

## Efficiency

_Where agent harnesses still waste tokens or time, and what to change. [Harness feed](https://rcha0s.github.io/AwesomeSecurity-AIResearch/efficiency.md)._

- [Keep the prompt prefix stable so cache reads dominate](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=stable-prompt-prefix-keeps-cache-reads-cheap#claims) · _updated Dec 7, 2026_
- [Re-test harness scaffolding whenever the model changes](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=retest-harness-scaffolding-on-model-change#claims) · _updated Dec 3, 2026_
- [Split generating from evaluating with a separate grader](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=separate-grader-from-generator#claims) · _updated Dec 3, 2026_
- [Verify end-to-end as a user, not only with unit tests](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=verify-end-to-end-as-a-user#claims) · _updated Nov 25, 2026_

## Explore

### [Briefing](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#week) · [Stories](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#news) · [Claims](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#claims) · [Topics](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#topics) · [Archive](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#archive) · [Methodology](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#methodology)

On GitHub: [AI Security](ai-security/README.md) · [Product Security](product-security/README.md) · [AI Research](ai-research/README.md) · [Claims](claims/README.md) · [Newsletter](NEWSLETTER.md) · [Trends](TRENDS.md) · [Review queue](REVIEW.md) · [Harness Engineering stream](docs/streams/harness-engineering.md)

## Contribute

- **Suggest a source:** [open an issue](https://github.com/rcha0s/AwesomeSecurity-AIResearch/issues/new) with the feed or account URL. Sources join the ranked registry through a reviewed PR (`python scripts/add_source.py`).
- **Challenge a claim:** [open an issue](https://github.com/rcha0s/AwesomeSecurity-AIResearch/issues/new) with the evidence that refines or refutes it.
- **Work on the pipeline:** [CONTRIBUTING.md](CONTRIBUTING.md) · [AGENTS.md](AGENTS.md) (layout, tests, automation) · [PUBLISH.md](PUBLISH.md).

Content is [CC BY 4.0](LICENSE), scripts MIT; linked research belongs to its authors.

<sub>Last updated 2027-01-02 by <code>scripts/generate_site.py</code> from the pools in <code>data/</code>. Generated - do not hand-edit.</sub>
