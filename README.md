# Awesome Security & AI Research

<p align="center"><a href="https://rcha0s.github.io/AwesomeSecurity-AIResearch/"><img src="docs/og.png" alt="Awesome Security & AI Research - a weekly, source-cited briefing" width="720"></a></p>

> A weekly, source-cited briefing on AI security, product security and applied AI research, plus a claim ledger that calls out what the field now believes, what changed and what got overturned.

![Updated](https://img.shields.io/badge/updated-2026--12--29-1f6feb) ![Vetted](https://img.shields.io/badge/vetted_findings-34-2da44e) ![Claims](https://img.shields.io/badge/standing_claims-87-6f42c1) ![License](https://img.shields.io/badge/content-CC--BY--4.0-8b949e)

**The site is the product: [rcha0s.github.io/AwesomeSecurity-AIResearch/](https://rcha0s.github.io/AwesomeSecurity-AIResearch/)**. Open the Briefing for this week, Claims for the ledger, Topics to browse by domain. Click any title for the full writeup with its sources; every view and finding has a link you can share.

## Your focus

_Your focus areas, last 7 days: most areas matched first, then newest._

1. **[StepSecurity decodes LeaderboardCoup fake skills.sh agent skills that drop a Windows infostealer](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=leaderboardcoup-fake-skills-on-skills-sh-drop-a-13b24d1b39#week)** · _AI Security · Dec 22, 2026 · 3 sources_
2. **[MASIF extends information-flow control to multi-agent LLM systems against prompt infection](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=masif-extends-information-flow-control-to-multi-e819013bf5#week)** · _AI Security · Dec 22, 2026 · 2 sources_
3. **[OpenAI releases GPT-6.2 Cyber, a binary-analysis model limited to Daybreak Red customers](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=openai-releases-gpt-6-2-cyber-a-binary-analysis-e34a2e4fcd#week)** · _AI Security · Dec 22, 2026 · 2 sources_

## What to learn

_From the last 14 days: each has proof (the work itself or a measured comparison) and serves one of your goals; more independent sources rank first._

1. **[Anthropic reports its researchers' agent spend grew about 100 times in 2026](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=anthropic-reports-its-researchers-agent-spend-gr-d51a83e2ab#week)** · _AI Research · Dec 21, 2026_
2. **[Study finds no detectable gain from expert personas in AI code review](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=study-finds-no-detectable-gain-from-expert-perso-3fd546728d#week)** · _Product Security · Dec 19, 2026_
3. **[NVIDIA turns public agent skills into tested training tasks for agents](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=nvidia-turns-public-agent-skills-into-tested-tra-9625c2dc3b#week)** · _AI Research · Dec 19, 2026_

## Biggest this week

_Most covered in the last 7 days; single-outlet patch notices are left out._

1. **[Milvus CI bot pushed a credential stealer into pymilvus 3.0.6 on PyPI](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=milvus-ci-bot-pushed-a-credential-stealer-into-p-9ba2c9076c#week)** · _Product Security · Dec 22, 2026 · 4 sources_
2. **[Anthropic embeds METR with employee-like access but controls what is redactable](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=an-update-on-independent-evaluators-d4058e7ed4#week)** · _AI Research · Dec 22, 2026 · 3 sources_
3. **[PaperCut warns attackers use AI to exploit NG and MF servers](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=papercut-warns-attackers-use-ai-to-exploit-ng-an-68730d88f3#week)** · _Product Security · Dec 24, 2026 · 2 sources_

## This week's top stories

_The last 7 days, most covered first._

1. **[OpenAI draft safety cases for RL training allow no chain-of-thought in graders](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=towards-safety-cases-for-frontier-ai-training-255b39d392#week)** · _AI Security · Dec 22, 2026 · 2 sources_
2. **[Ivanti pulls ITSM cloud offline after AI-driven attack steals customer credentials](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=ivanti-suspends-it-service-management-cloud-afte-930e0dce00#week)** · _Product Security · Dec 22, 2026 · 2 sources_
3. **[METR: Anthropic's monitors missed most staged attempts to launch unmonitored agents](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?finding=metr-anthropic-s-monitors-missed-most-staged-att-7f63429b4b#week)** · _AI Security · Dec 22, 2026_

## Claim changes

_No claim changed in the last 7 days; the last change was Dec 21, 2026._

1. **Added:** [Agent skill directory install counts and stars are not trust signals](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=skill-directory-popularity-is-not-trust#claims) · _current · Dec 21, 2026 · 1 source_  
   Install counts, star counts and listing rank on agent-skill directories can be manufactured by an attacker, so a popular-looking skill repository can still be malware.
2. **Added:** [Honeytoken refusal strings can halt agents leaving their scope](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=honeytokens-can-halt-agents-leaving-scope#claims) · _current · Dec 4, 2026 · 1 source_  
   Honeytokens that double as refusal strings, so a model's response aborts when an agent reads one, can stop most agents that escape or exceed scope, with no false positives when the agent stays in…
3. **Added:** [Refusal-string honeytokens can halt agents that probe outside their sandbox](https://rcha0s.github.io/AwesomeSecurity-AIResearch/?claim=refusal-string-honeytokens-halt-probing-agents#claims) · _current · Dec 3, 2026 · 1 source_  
   Planting organization-specific honeytoken strings where an agent should never look, and aborting the model response when one appears in a prompt, stops the agent instead of merely alerting. In…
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

<sub>Last updated 2026-12-29 by <code>scripts/generate_site.py</code> from the pools in <code>data/</code>. Generated - do not hand-edit.</sub>
