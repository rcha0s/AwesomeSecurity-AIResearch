# Awesome Security & AI Research

<p align="center"><a href="https://rcha0s.github.io/AwesomeSecurity-AIResearch/"><img src="docs/og.png" alt="Awesome Security & AI Research - a weekly, source-cited briefing" width="720"></a></p>

> A weekly, source-cited briefing on AI security, product security and applied AI research, plus a claim ledger that calls out what the field now believes, what changed and what got overturned.

![Updated](https://img.shields.io/badge/updated-2026--12--04-1f6feb) ![Vetted](https://img.shields.io/badge/vetted_findings-25-2da44e) ![Claims](https://img.shields.io/badge/standing_claims-84-6f42c1) ![License](https://img.shields.io/badge/content-CC--BY--4.0-8b949e)

**The site is the product: [rcha0s.github.io/AwesomeSecurity-AIResearch/](https://rcha0s.github.io/AwesomeSecurity-AIResearch/)**. Open the Briefing for this week, Claims for the ledger, Topics to browse by domain. Click any title for the full writeup with its sources; every view and finding has a link you can share.

## Hot incidents

_Only incidents that are critical, covered by 3+ independent outlets, and clear two of: exploited in the wild (CISA KEV counts), 4+ outlets, very common software. Routine advisories and patch roundups never qualify. [Summaries](https://rcha0s.github.io/AwesomeSecurity-AIResearch/hot-incidents.md)._

1. **[NGINX2Root: Unauthenticated remote code execution in nginx, chainable to root on the host](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?hot=nginx2root#week)** · _widely covered, very common software · CVE-2026-123007, CVE-2026-123633 · updated 2026-11-19_
2. **[Java4Shell: Heap overflow in Java's Base64 decoder on AVX-512 CPUs, with claimed pre-auth RCE in Jira, Jenkins and Keycloak](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?hot=java4shell#week)** · _widely covered, very common software · CVE-2026-114938 · updated 2026-11-19_

## Your focus

_Your focus areas, last 7 days: most areas matched first, then newest._

1. **[Thales launches a hosted, read-only Imperva MCP server in beta](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=thales-launches-a-hosted-read-only-imperva-mcp-s-dbbb8677ac#week)** · _AI Security · Dec 3, 2026_
2. **[Fake GitHub MCP servers run crypto-stealing malware when agents start them](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=fake-github-mcp-servers-run-crypto-stealing-malw-cd68035253#week)** · _AI Security · Dec 3, 2026_
3. **[ReLeak zero-click attacks steal data from Microsoft 365 Copilot via email](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=releak-zero-click-attacks-steal-data-from-micros-a4918da929#week)** · _AI Security · Dec 3, 2026_

## What to learn

_From the last 14 days: each has proof (the work itself or a measured comparison) and serves one of your goals; more independent sources rank first._

1. **[Anthropic verified its Python-to-Rust API migration against production traffic](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=migrating-our-messages-api-to-rust-f6d6d4f77d#week)** · _AI Research · Nov 25, 2026_
2. **[Anthropic says honeytokens would have stopped about 93% of agent sandbox escapes](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=anthropic-says-honeytokens-would-have-stopped-ab-b38b73af0e#week)** · _AI Security · Dec 3, 2026_

## Biggest this week

_Most covered in the last 7 days; single-outlet patch notices are left out._

1. **[CISA adds an exploited Drupal core flaw to its known-exploited list](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=cisa-kev-drupal-core-improper-check-for-unusual-2ad4b99168#week)** · _Product Security · Nov 27, 2026 · 5 sources_
2. **[EDK2 network boot flaw lets attackers run code before Secure Boot](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=code-execution-flaw-in-uefi-firmware-affects-mos-cf38f215c2#week)** · _Product Security · Dec 1, 2026 · 3 sources_
3. **[Perplexity blocks autonomous AI agent probing for Amazon Bedrock credentials](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=perplexity-blocks-autonomous-ai-agent-probing-fo-71e257cb19#week)** · _Product Security · Dec 3, 2026 · 2 sources_

## This week's top stories

_The last 7 days, most covered first._

1. **[Unpatched Cacti zero-day gives guests remote code execution in four HTTP requests](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=unpatched-cacti-zero-day-enables-rce-in-just-fou-2596969bfb#week)** · _Product Security · Nov 30, 2026 · 2 sources_
2. **[Attackers trojanized official Q-Dir and DesktopOK installers to deliver a Python RAT](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=hackers-trojanize-official-q-dir-and-desktopok-d-297e9a9f95#week)** · _Product Security · Nov 27, 2026 · 2 sources_
3. **[Wiz markets Green Agent as removing cross-team bottlenecks in cloud remediation](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=the-roi-of-agentic-remediation-real-world-result-b16be21101#week)** · _Product Security · Dec 1, 2026 · 2 sources_

## Claim changes

_1 change in the last 7 days; earlier ones fill in, each with its date._

1. **Added:** [Honeytoken refusal strings can halt agents leaving their scope](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=honeytokens-can-halt-agents-leaving-scope#claims) · _current · Dec 4, 2026 · 1 source_  
   Honeytokens that double as refusal strings, so a model's response aborts when an agent reads one, can stop most agents that escape or exceed scope, with no false positives when the agent stays in…
2. **Added:** [Harness choice alone can double an agent's cost](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=harness-overhead-sets-agent-cost#claims) · _current · Nov 18, 2026 · 2 sources_  
   On the same model and task, the harness alone changed cost up to about 2x at similar accuracy, and coding agents' first call ranges from about 1.9k to 32k input tokens.
3. **Added:** [Learn per-repo cost controls from past coding agent runs](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=learn-per-repo-cost-controls#claims) · _current · Nov 18, 2026 · 1 source_  
   A controller that learns from earlier runs in the same repository which tools to prune, which short notes to inject and when to stop unproductive failure loops cut coding-agent cost by 18-31% on…
4. **Last reversal:** [Constrained decoding wins for structured output, not TOON](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=constrained-decoding-for-structured-output#claims) · _current · Jul 28, 2026 · 1 source_  
   Replaces ~~Assumed TOON's input savings would carry to generation~~: Benchmarked head-to-head, plain JSON generation had the best one-shot and final accuracy while constrained decoding used the fewest tokens; TOON was outperformed by constrained decoding even on…

## Efficiency

_Where agent harnesses still waste tokens or time, and what to change. [Harness feed](https://rcha0s.github.io/AwesomeSecurity-AIResearch/efficiency.md)._

- [Re-test harness scaffolding whenever the model changes](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=retest-harness-scaffolding-on-model-change#claims) · _updated Dec 3, 2026_
- [Verify end-to-end as a user, not only with unit tests](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=verify-end-to-end-as-a-user#claims) · _updated Nov 25, 2026_
- [Harness choice alone can double an agent's cost](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=harness-overhead-sets-agent-cost#claims) · _updated Nov 18, 2026_
- [Learn per-repo cost controls from past coding agent runs](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=learn-per-repo-cost-controls#claims) · _updated Nov 18, 2026_

## Explore

### [Briefing](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#week) · [Stories](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#news) · [Claims](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#claims) · [Topics](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#topics) · [Archive](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#archive) · [Methodology](https://rcha0s.github.io/AwesomeSecurity-AIResearch/#methodology)

On GitHub: [AI Security](ai-security/README.md) · [Product Security](product-security/README.md) · [AI Research](ai-research/README.md) · [Claims](claims/README.md) · [Newsletter](NEWSLETTER.md) · [Trends](TRENDS.md) · [Review queue](REVIEW.md) · [Harness Engineering stream](docs/streams/harness-engineering.md)

## Contribute

- **Suggest a source:** [open an issue](https://github.com/rcha0s/AwesomeSecurity-AIResearch/issues/new) with the feed or account URL. Sources join the ranked registry through a reviewed PR (`python scripts/add_source.py`).
- **Challenge a claim:** [open an issue](https://github.com/rcha0s/AwesomeSecurity-AIResearch/issues/new) with the evidence that refines or refutes it.
- **Work on the pipeline:** [CONTRIBUTING.md](CONTRIBUTING.md) · [AGENTS.md](AGENTS.md) (layout, tests, automation) · [PUBLISH.md](PUBLISH.md).

Content is [CC BY 4.0](LICENSE), scripts MIT; linked research belongs to its authors.

<sub>Last updated 2026-12-04 by <code>scripts/generate_site.py</code> from the pools in <code>data/</code>. Generated - do not hand-edit.</sub>
