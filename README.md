# Awesome Security & AI Research

<p align="center"><a href="https://rcha0s.github.io/AwesomeSecurity-AIResearch/"><img src="docs/og.png" alt="Awesome Security & AI Research - a weekly, source-cited briefing" width="720"></a></p>

> A weekly, source-cited briefing on AI security, product security and applied AI research, plus a claim ledger that calls out what the field now believes, what changed and what got overturned.

![Updated](https://img.shields.io/badge/updated-2026--12--19-1f6feb) ![Vetted](https://img.shields.io/badge/vetted_findings-32-2da44e) ![Claims](https://img.shields.io/badge/standing_claims-85-6f42c1) ![License](https://img.shields.io/badge/content-CC--BY--4.0-8b949e)

**The site is the product: [rcha0s.github.io/AwesomeSecurity-AIResearch/](https://rcha0s.github.io/AwesomeSecurity-AIResearch/)**. Open the Briefing for this week, Claims for the ledger, Topics to browse by domain. Click any title for the full writeup with its sources; every view and finding has a link you can share.

## Hot incidents

_Only incidents that are critical, covered by 3+ independent outlets, and clear two of: exploited in the wild (CISA KEV counts), 4+ outlets, very common software. Routine advisories and patch roundups never qualify. [Summaries](https://rcha0s.github.io/AwesomeSecurity-AIResearch/hot-incidents.md)._

1. **[Barracuda ESG CVE-2026-151754: Barracuda Email Security Gateway command injection CVE-2026-151754 is exploited as a zero-day](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?hot=barracuda-esg-cve-2026-151754#week)** · _exploited in the wild, widely covered · CVE-2026-151754 · updated 2026-12-19_
2. **[FortiWeb auth bypass: Attackers are using a critical FortiWeb login bypass to plant admin accounts that survive patching](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?hot=fortiweb-auth-bypass#week)** · _exploited in the wild, widely covered · CVE-2026-142383 · updated 2026-12-17_

## Your focus

_Your focus areas, last 7 days: most areas matched first, then newest._

1. **[LiteLLM maintainers disclose five proxy flaws allowing admin takeover and key theft](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=critical-litellm-proxy-flaws-enable-admin-takeov-63ce47a27b#week)** · _AI Security · Dec 18, 2026_
2. **[AI agents at Fortune 500 firms downloaded researcher-planted skill packages](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=ai-agents-at-fortune-500-firms-download-research-ffe2055c13#week)** · _AI Security · Dec 17, 2026_
3. **[Anthropic, OpenAI and Meta disrupt Russian deceptive recruitment network that used Claude](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=anthropic-openai-and-meta-disrupt-russian-decept-3d40e954dc#week)** · _AI Security · Dec 15, 2026 · 3 sources_

## What to learn

_From the last 14 days: each has proof (the work itself or a measured comparison) and serves one of your goals; more independent sources rank first._

1. **[A no-LLM install guard stopped every risky coding-agent package install](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=a-no-llm-install-guard-stopped-every-risky-codin-25a744435f#week)** · _AI Security · Dec 14, 2026_
2. **[Anthropic tests political-economy fixes for collective failures in multi-agent Claude systems](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=the-political-economy-of-multi-agent-governance-dc62e9dc9d#week)** · _AI Security · Dec 9, 2026_
3. **[PatchlessBench tests whether coding agents can spot silent high-severity fixes in commits](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=patchlessbench-can-coding-agents-spot-high-sever-5b703ff0f3#week)** · _Product Security · Dec 8, 2026_

## Biggest this week

_Most covered in the last 7 days; single-outlet patch notices are left out._

1. **[PHP pre-announces and ships critical security fixes for all supported versions](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=upcoming-critical-php-security-release-3196cef81d#week)** · _Product Security · Dec 16, 2026 · 8 sources_
2. **[Barracuda patches ESG auth bypass chaining to root command injection](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=barracuda-warns-of-critical-flaws-allowing-root-9fc0e9c7bf#week)** · _Product Security · Dec 17, 2026 · 6 sources_
3. **[Attackers exploit a maximum-severity Cisco ASA and FTD remote code execution flaw](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=cisa-kev-cisco-secure-firewall-adaptive-security-cb6c0f81c5#week)** · _Product Security · Dec 16, 2026 · 5 sources_

## This week's top stories

_The last 7 days, most covered first._

1. **[Attacker pushed to bex-co/bex main and dumped CI secrets into public logs](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=attacker-pushed-to-bex-co-bex-main-and-dumped-ci-24070b98eb#week)** · _Product Security · Dec 15, 2026 · 3 sources_
2. **[Microsoft confirms attackers exploit IIS2Bleed HTTP.sys flaw to steal ASP.NET keys](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=microsoft-windows-iis2bleed-flaw-now-exploited-i-c15b97669b#week)** · _Product Security · Dec 17, 2026 · 3 sources_
3. **[Attackers mass-exploit NemesIIS, a critical ASP.NET flaw, within hours of patch](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=attackers-mass-exploit-nemesiis-a-critical-asp-n-ad039f07ad#week)** · _Product Security · Dec 17, 2026 · 3 sources_

## Claim changes

_No claim changed in the last 7 days; the last change was Dec 4, 2026._

1. **Added:** [Honeytoken refusal strings can halt agents leaving their scope](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=honeytokens-can-halt-agents-leaving-scope#claims) · _current · Dec 4, 2026 · 1 source_  
   Honeytokens that double as refusal strings, so a model's response aborts when an agent reads one, can stop most agents that escape or exceed scope, with no false positives when the agent stays in…
2. **Added:** [Refusal-string honeytokens can halt agents that probe outside their sandbox](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=refusal-string-honeytokens-halt-probing-agents#claims) · _current · Dec 3, 2026 · 1 source_  
   Planting organization-specific honeytoken strings where an agent should never look, and aborting the model response when one appears in a prompt, stops the agent instead of merely alerting. In…
3. **Added:** [Harness choice alone can double an agent's cost](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=harness-overhead-sets-agent-cost#claims) · _current · Nov 18, 2026 · 2 sources_  
   On the same model and task, the harness alone changed cost up to about 2x at similar accuracy, and coding agents' first call ranges from about 1.9k to 32k input tokens.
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

<sub>Last updated 2026-12-19 by <code>scripts/generate_site.py</code> from the pools in <code>data/</code>. Generated - do not hand-edit.</sub>
