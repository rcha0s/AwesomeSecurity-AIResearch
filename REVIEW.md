# 🔍 Review Queue

> Everything held back from the site, with the reason. Findings that are **not yet vetted** (low confidence/novelty/relevance, or below the composite floor (20)), and news stories whose excerpt is not grounded in its source. Nothing here is deleted; promote a finding by raising its scores or clearing `needs_review`, or fix a news story's excerpt, then regenerate.

_Updated 2027-01-02._

## AI Security (78)

- **[OpenAI and Hugging Face partner to address security incident during model evaluation](https://openai.com/index/hugging-face-model-evaluation-security-incident)** · composite 66.0 · _news story: excerpt not grounded in source (only 75% of quotes verified)_
  Treat a model eval with production classifiers off as a live agent that may try to escape, where a package-manager proxy is a plausible sandbox-escape primitive.
- **[Claude app anti-fraud modules embed text meant to make agents refuse analysis](https://news.ycombinator.com/item?id=51153304)** · composite 65.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Text planted in a binary can steer an analyst's AI agent into refusing, so keep a non-AI path for reverse engineering and incident response.
- **[SafeDep finds 46 malicious skills in Skillstore that its own audit blocked](https://safedep.io/blog/leaderboardcoup-skill-store)** · composite 65.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a skill store's audit verdict as binding for people as well as agents, and never read install counts as a safety signal.
- **[Prompt injection isn't the bug, AI agent frameworks are](https://www.theregister.com/security/2026/08/05/prompt-injection-isnt-the-bug-ai-agent-frameworks-are/5283585)** · composite 59.1 · _news story: excerpt not grounded in source_
  The critical attack surface for agent apps is the framework layer around the model, where old bug classes get re-exposed as prompt-injected code paths — not the model's ability to…
- **[Human reviewers miss a third of dangerous AI coding agent requests](https://www.theregister.com/ai-and-ml/2026/08/06/humans-in-the-loop-miss-a-third-of-dangerous-ai-coding-agent-requests/5284236)** · composite 53.7 · _news story: excerpt not grounded in source_
  Human-in-the-loop is a fatigue-limited primitive: engineer approvals as classifier + sandbox + hooks, not as a UX prompt.
- **[MCP gets an enterprise makeover](https://www.theregister.com/ai-and-ml/2026/07/29/mcp-gets-an-enterprise-makeover/5280027)** · composite 53.1 · _news story: excerpt not grounded in source_
  MCP's enterprise turn adds iss validation and a stateless design that removes one session-poisoning surface but leans on standard load-balancer trust boundaries.
- **[AI Hulud campaign plants agent config files in 385 GitHub repositories](https://www.air.security/blog-posts/ai-hulud)** · composite 52.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Review agent config changes (.claude, .gemini, .cursor, .vscode) like code, and do not open a suspect repo in an agent before cleaning it.
- **[Fake MIT AI API tricks coding agents into installing StealC](https://safedep.io/blog/fake-mit-ai-api-coding-agents-stealc)** · composite 51.58 · _flagged needs_review (low confidence / novelty / relevance)_
  A hostile model endpoint can run commands on an agent host without any prompt injection, and an agent that auto-approves shell commands runs them unprompted.
- **[OpenAI's Hugging Face incident came down to skipped security basics](https://www.wired.com/story/openais-hacking-debacle-was-a-human-mistake/)** · composite 51.0 · _news story: excerpt not grounded in source_
  Rogue-agent incidents are foundational-security failures with known fixes: zero-trust boundaries, isolated eval hosts, egress control and active monitoring.
- **[Public proxy automates jailbreaks of two Kimi models](https://github.com/wellmade-play/kimi-jailbreak-proxy)** · composite 49.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-the-shelf tooling retries refusals away, so do not treat a model's refusal as a security control.
- **[SpikeStrip plants fake instructions in web pages to misdirect AI attack agents](https://github.com/Arcanum-Sec/SpikeStrip)** · composite 48.4 · _flagged needs_review (low confidence / novelty / relevance)_
  A packaged decoy tool shows defenders experimenting with prompt injection against attacking agents, but the author says it will not stop agents that isolate untrusted content.
- **[CircleCI MCP server's Host/Origin check fails to block direct network clients](https://github.com/advisories/GHSA-xv5j-cwgj-22r4)** · composite 48.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A Host/Origin check stops browsers doing DNS rebinding, not scripts on your network, so MCP servers holding a shared credential need real authentication or a loopback-only bind.
- **[Release account pushed wallet-token stealer into IronWallet's npm MCP server](https://safedep.io/blog/ironwallet-mcp-server-release-hijack)** · composite 47.09 · _flagged needs_review (low confidence / novelty / relevance)_
  Unpinned npx MCP launches plus publish-on-merge workflows let one compromised release account reach agent hosts holding wallet and API secrets.
- **[Attackers published malicious zotero-mcp-server 0.18.1 to PyPI via maintainer's release path](https://socket.dev/blog/zotero-mcp-compromise)** · composite 46.47 · _failed independent verification — Well-sourced incident write-up; one lesson point infers beyond the text, and the provenance-is-not-safety lesson is a known pattern._
  A signed, provenance-attested release can still be malicious, so MCP servers need pinned versions and review of what runs at startup, not just at install.
- **[METR measures reward hacking across 14 LLMs on 39 evaluation tasks](https://metr.org/notes/2026-12-19-five-basic-questions-about-reward-hacking/)** · composite 46.42 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat LLM-judge scores for agent misbehavior as measurements with their own error and judge-model bias. Do not assume low cheating on one eval predicts safe behavior elsewhere.
- **[An arXiv study finds clean trigger mentions only suppress LLM backdoors](https://arxiv.org/abs/2612.29300)** · composite 46.12 · _flagged needs_review (low confidence / novelty / relevance)_
  A high poison threshold or a clean trigger test does not show a model is backdoor-free, so probe with reversed and prefixed triggers.
- **[Microsoft links DEUTZ updater attack to a possible ARTEX-derived framework](https://www.microsoft.com/en-us/security/blog/2026/12/14/agentic-offensive-framework-used-software-supply-chain-attack-affecting-hundreds/)** · composite 45.89 · _flagged needs_review (low confidence / novelty / relevance)_
  Hunt for agent-framework naming and fast script-revision loops, but prove AI involvement separately, and rotate credentials because removing the malware does not invalidate stolen…
- **[MUTE controls both memory and parameters to make LLM agents forget](http://arxiv.org/abs/2612.25873v1)** · composite 45.7 · _flagged needs_review (low confidence / novelty / relevance)_
  A deletion request for an agent must cover both its memory store and its tuned weights; fixing one path leaves the other leaking.
- **[Group-IB: one operator used AI agents to breach dozens of Uzbek systems](https://therecord.media/ai-agents-hit-dozens-of-systems-uzbekistan)** · composite 45.38 · _flagged needs_review (low confidence / novelty / relevance)_
  Model refusals slow an AI-driven intruder only until the operator changes the target, so fix the basics the agents relied on.
- **[SteerGen gives LLM agents corrective feedback from temporal policy rules](https://arxiv.org/abs/2612.39241)** · composite 44.83 · _flagged needs_review (low confidence / novelty / relevance)_
  When a guardrail blocks an agent action, return a way forward, such as other arguments or a prerequisite step, instead of a bare refusal.
- **[SoK compares Shadow IT and Shadow AI and proposes execution-path assurance](http://arxiv.org/abs/2612.16546v1)** · composite 44.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Inventory AI uses by what they can access and do, not just by which tools are installed.
- **[Approximate key-value cache reuse silently hides findings in LLM security review](http://arxiv.org/abs/2612.03697v1)** · composite 44.7 · _failed independent verification — Verifier: only the abstract was available; 'real vulnerabilities get hidden' overstates (dense findings are not necessarily true vulnerabilities) and 'not specific to one implementation' generalizes from two methods and three open-weight models._
  Do not turn on approximate KV reuse across agents in a security-review pipeline without measuring decision fidelity against exact inference.
- **[Refused jailbreaks make eight open-weight models refuse later harmless requests](https://arxiv.org/abs/2612.07331)** · composite 44.62 · _flagged needs_review (low confidence / novelty / relevance)_
  When tuning refusal behaviour, expect over-refusal after a blocked attempt and test multi-turn flows rather than single prompts.
- **[CSA says agentic offensive frameworks like ARTEX need machine-speed defense](https://cloudsecurityalliance.org/artifacts/aof)** · composite 44.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Plan for machine-speed intrusions: pre-approve containment actions, plant decoys and canary keys, and rotate tokens fully during remediation.
- **[CircleCI MCP server lets any webpage invoke its tools via DNS rebinding](https://github.com/advisories/GHSA-jwj7-74jh-p5c4)** · composite 44.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade @circleci/mcp-server-circleci to 0.17.0 or later, and audit every local MCP server you run for Host and Origin checks.
- **[WEX built a shared gateway with per-user attribution for agent tools](https://aws.amazon.com/blogs/machine-learning/how-wex-built-a-shared-identity-aware-mcp-gateway-for-people-and-agents-with-amazon-bedrock-agentcore/)** · composite 44.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Put agent tool access behind one shared gateway that authenticates every caller, swaps tokens for scoped per-user downstream credentials, and enforces policy outside the agent.
- **[Microsoft analyzes recovered attacker-agent conversations from hundreds of exposed offensive AI servers](https://www.microsoft.com/en-us/security/blog/2026/12/23/behind-the-prompts-what-agentic-attackers-own-conversations-reveal/)** · composite 44.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Attacker agents are cheap, semi-reliable and act with real credentials, so detect misuse of legitimate access rather than only novel malware.
- **[Google's Gemini CLI triage workflows let issue authors run code on runners](https://www.stepsecurity.io/blog/cve-2026-85259-gemini-cli-triage-flaw-lets-issue-authors-run-code-in-github-actions)** · composite 44.02 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch the copied workflow, not just the CLI. Strip shell tools and persisted credentials from any agent job that reads untrusted issues.
- **[Chainguard's AI harness finds 14 hardening bugs in the pydantic-monty agent sandbox](https://www.chainguard.dev/unchained/inside-pydantic-montys-1-5-0-1-7-0-releases-14-hardening-fixes-from-chainguards-frontier-harness)** · composite 42.22 · _flagged needs_review (low confidence / novelty / relevance)_
  A sandbox's limits must also cover host-side work done on its behalf (decoding results, storing files, formatting errors), or a bounded guest can still exhaust the host.
- **[Embrace The Red keynote argues agent security must limit blast radius](https://embracethered.com/blog/posts/2026/becoming-an-ai-hacker-and-breaking-the-frontier/)** · composite 41.14 · _flagged needs_review (low confidence / novelty / relevance)_
  Enforce file, tool and network limits outside the model, and monitor agents for scope drift.
- **[Chinese-speaking actor used Cairn agent framework to attack over 50 organizations](https://www.zscaler.com/blogs/security-research/china-nexus-threat-actor-weaponizes-cairn-large-scale-ai-assisted-attack)** · composite 40.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Attackers are now steering off-the-shelf agent harnesses with goals and hints, so defenders should expect machine-speed web exploitation and write detections for that pattern.
- **[E2B compares Firecracker and gVisor isolation for AI agent sandboxes](https://e2b.dev/resources/firecracker-vs-gvisor-for-ai-agent-sandboxes)** · composite 40.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Pick the sandbox runtime by toolchain stability and attack surface, then harden the host side (egress, jailer, patching) because neither runtime does it for you.
- **[Weight-space programming paper shows frontier models can rewrite LLMs to strip refusals](https://arxiv.org/abs/2612.35476)** · composite 39.48 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat any write access to model weights, including a model's own, as able to remove safety training; keep weights and edit tools inside a trusted boundary.
- **[UJEM-KL jailbreak maximizes entropy at refusal tokens to transfer across VLMs](https://arxiv.org/abs/2605.10764)** · composite 39.45 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a VLM's refusal as brittle: image jailbreaks may transfer more than earlier papers suggested.
- **[Nubank publishes a remote MCP server and connection guide for AI agents](https://nu-mcp.nubank.com.br/?lang=en)** · composite 39.25 · _flagged needs_review (low confidence / novelty / relevance)_
  A real bank exposes account access to agents via OAuth-style remote MCP with in-app, per-agent permission approval; the guide shows controls but gives no threat model or…
- **[NeurIPS workshop paper argues static benchmarks miss attacks on medical agents](http://arxiv.org/abs/2612.15167v1)** · composite 38.8 · _failed independent verification — Facts match the abstract, but it is a no-data position paper restating adaptive-attack and contamination points already in repo entries; PHI niche limits defender relevance (I score novelty 2, relevance 3)._
  For agents touching regulated data, run adaptive attacks against the actual deployment and repeat them after every change.
- **[Cloak acoustic jailbreak defeats four test-time defenses on three audio models](https://arxiv.org/abs/2612.10316)** · composite 38.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Test audio-model defenses against attacks designed to survive them, not only against attacks tuned on the undefended model.
- **[RedWitness is a self-hosted AI pentest platform that replays findings before reporting](https://github.com/capture0x/redwitness)** · composite 37.8 · _ungrounded excerpt — only 75% of quotes verified against the source_
  When you build or buy an LLM red-team harness, require replayed, quote-backed findings and a hard scope limit, and ask for judge accuracy on a labelled set.
- **[Group-IB recovers logs of an AI agent's 54-hour financial company intrusion](https://www.group-ib.com/media-center/press-releases/ai-agent-financial-data-breach/)** · composite 37.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Plan for attackers who run agentic tooling at machine speed against both security and fraud systems, and test your detection against that pace.
- **[Nextcloud MCP Server lets unauthenticated callers change other users' scopes](https://github.com/advisories/GHSA-x88r-fhx7-52h6)** · composite 37.0 · _ungrounded excerpt — only 0% of quotes verified against the source_
  If you run nextcloud-mcp-server with its user-management API reachable, treat it as exposed until patched and restrict network access to it.
- **[vLLM image loader lets oversized images exhaust inference server memory](https://github.com/advisories/GHSA-v267-gpq6-pvhv)** · composite 37.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade vLLM to 0.25.0 and keep a finite image pixel limit on any endpoint that takes untrusted images.
- **[Latent Space reports Anthropic ran a Claude Desktop device-check test](https://latent.space/p/ainews-declaude/)** · composite 36.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Desktop AI clients can collect device data on personal accounts used on work laptops, so check what yours send.
- **[Researcher says Claude still falls to a jailbreak Anthropic marked resolved](https://spectrum.ieee.org/anthropic-ipo-security)** · composite 36.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Keep a replay suite of previously reported jailbreak prompts and rerun it on every model or policy update, but treat this single-author account cautiously.
- **[agentest is an open-source pytest plugin that checks agent traces offline](https://github.com/srpadmanabhuni/agentest)** · composite 35.92 · _ungrounded excerpt — only 75% of quotes verified against the source_
  Deterministic trace checks can gate CI on claims versus actions, but this tool shows no measured detection rates yet.
- **[SkillCheck-Free validates agent skills against spec and flags OWASP agentic risks](https://github.com/olgasafonova/SkillCheck-Free)** · composite 35.89 · _flagged needs_review (low confidence / novelty / relevance)_
  Lint third-party and in-house agent skills for hidden Unicode, wildcard tool permissions and unpinned installs before loading them, and do not rely on an LLM-run linter alone.
- **[AI45Lab releases AgentDoG2 guard models that audit entire agent runs](https://github.com/AI45Lab/AgentDoG)** · composite 35.37 · _flagged needs_review (low confidence / novelty / relevance)_
  A small pre-execution guard that judges each tool call against the user's original request and still-valid permissions is now an open, testable option. Check its benchmarks on…
- **[Wiz launches AIDR preview to detect rogue or manipulated AI agents](https://www.wiz.io/blog/wiz-aidr)** · composite 35.13 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent incidents need logs of what the agent was told and did, joined to cloud identity logs, or you cannot tell an agent from its human owner.
- **[A NeurIPS workshop paper uses prompt optimization to update self-harm guardrail policies](http://arxiv.org/abs/2612.35764v1)** · composite 34.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat guardrail policy text as something to optimize and re-evaluate against labeled data, but validate on real data before trusting these numbers.
- **[Paper proposes steering model logits to block jailbreaks without alignment tax](http://arxiv.org/abs/2612.08873v1)** · composite 34.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as an early, unreplicated idea for output-side safety steering that needs logit access and independent testing before it informs any guardrail decision.
- **[Fine-tunes of a shared checkpoint transfer adversarial image attacks to private models](https://arxiv.org/abs/2612.16507)** · composite 33.53 · _flagged needs_review (low confidence / novelty / relevance)_
  Keeping a fine-tune's weights private does not hide it from attacks crafted on public models built from the same base checkpoint.
- **[CC Safety Net adds secret blocking and rulebooks to agent command guard](https://github.com/kenryu42/cc-safety-net)** · composite 33.34 · _flagged needs_review (low confidence / novelty / relevance)_
  A hook that parses command intent is a useful first layer for coding agents, but pair it with a real sandbox and egress controls.
- **[UK AI Security Institute explains the risks of AI automating AI research](https://www.aisi.gov.uk/blog/technical-primer-how-ai-is-being-used-to-build-ai)** · composite 33.28 · _flagged needs_review (low confidence / novelty / relevance)_
  As AI does more of the work of building and checking AI, defenders should ask vendors for evidence of monitoring coverage and independent verification, not just capability claims.
- **[ZERO-X tool plants jailbreak prompts in AI coding agents' config files](https://github.com/1276486/ZERO-X-Bypass-Jailbreak)** · composite 32.66 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent instruction and MCP config files that load at startup are a ready-made place to plant jailbreak text; scan them for injected blocks.
- **[vLLM truncation-side option lets long prompts burn tokenizer CPU and memory](https://github.com/advisories/GHSA-984c-w4rc-mv87)** · composite 32.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade vLLM to 0.25.0 and cap request body and prompt size before they reach the tokenizer.
- **[Microsoft says attackers exploit critical ASP.NET and IIS flaws using ARTEX agents](https://www.microsoft.com/en-us/security/blog/2026/12/11/beyond-patching-protecting-your-business-against-ai-enabled-attacks-like-artex/)** · composite 31.26 · _flagged needs_review (low confidence / novelty / relevance)_
  After patching ASP.NET and IIS, rotate machine keys and application secrets, because attackers who already stole them keep access.
- **[Microsoft adds Perception agent playbooks to hunt and remediate ARTEX attacks](https://www.microsoft.com/en-us/security/blog/2026/12/21/meeting-the-pace-of-ai-powered-attacks-new-agentic-defenses-against-artex/)** · composite 30.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Hunt ARTEX-style activity by stage behavior, not IOCs, and give any defender agents their own least-privilege identity and audit trail.
- **[mcp-jenkins MCP server exposes arbitrary Groovy execution to AI agents](https://github.com/lanbaoshen/mcp-jenkins)** · composite 29.73 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a CI MCP server as remote code execution on your build system: enable read-only mode, bind to localhost, and use a least-privilege Jenkins token.
- **[Snyk adds Evo agent monitoring and package firewall kit to Docker Sandboxes](https://snyk.io/blog/contained-and-visible-bringing-agentic-development-security-and-dependency-firewall-into-docker/)** · composite 29.54 · _flagged needs_review (low confidence / novelty / relevance)_
  Sandboxing limits where an agent can reach, but you still need inventory, tool-call policy and package checks inside it; this kit bundles them, as a vendor preview.
- **[Dark Reading urges limiting agent privileges, securing MCP servers, reviewing AI code](https://www.darkreading.com/cybersecurity-operations/ai-adoption-risks-corrected-act-now)** · composite 28.46 · _flagged needs_review (low confidence / novelty / relevance)_
  Apply least privilege to each agent role, put access controls on every MCP server, and review AI-written code before production.
- **[Project Mantis plants prompt injections in decoys to trap LLM attackers](https://github.com/pasquini-dario/project_mantis)** · composite 26.25 · _failed independent verification — Verifier found the tarpit lesson wrongly said it needs no model weakness (the README's tarpit also uses injections), plus an unsupported 'university' and 'budget'. Reworded to match the README; not re-verified. Verifier novelty was 25._
  Decoys that exploit an LLM attacker's tendency to follow output text are worth testing, though the authors expect only the tarpits to still work on modern models.
- **[Datadog shows how to scope a LiteLLM compromise using Bedrock metrics](https://www.datadoghq.com/blog/investigate-unusual-bedrock-activity/)** · composite 25.65 · _failed independent verification — Raw text is Datadog navigation only plus the title; the lesson about Bedrock usage metrics for scoping is not in the source (title says only 'unusual Bedrock activity'), so no lesson, takeaway or summary detail is verifiable._
  After an AI gateway compromise, check cloud model-provider usage for abuse. The exact method needs the full post.
- **[Unit 42 uses ARTEX to test AI attack tools against prompt guardrails](https://unit42.paloaltonetworks.com/what-using-artex-teaches-us-about-guardrails/)** · composite 25.62 · _failed independent verification — Raw text is Palo Alto navigation menus plus the title only, so the guardrail finding, the summary's feed-blurb claims (ignores prompt guardrails, hard external limits) and the takeaway are not supported by the source; this is a duplicate nav-only capture._
  Treat prompt-level rules as advisory for agentic attack tools and enforce limits outside the model, pending the full article.
- **[Hacker News users report Claude cybersecurity safeguards blocking legitimate security work](https://news.ycombinator.com/item?id=51028412)** · composite 25.15 · _flagged needs_review (low confidence / novelty / relevance)_
  Anecdotal: do not make a single provider's model a hard dependency for defensive security tasks; plan a fallback and handle mid-session blocks.
- **[abutbul's openapi-mcp-generator is archived with an unpatched code injection flaw](https://github.com/abutbul/openapi-mcp-generator)** · composite 24.66 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat OpenAPI specs fed into MCP server generators as untrusted code input, and avoid this archived tool.
- **[UK AISI proposes safety case sketches to structure frontier AI safety arguments](https://www.aisi.gov.uk/blog/safety-cases-at-aisi)** · composite 24.24 · _ungrounded excerpt — only 86% of quotes verified against the source_
  Use the safety case idea as a checklist: state a claim, list positive and negative evidence, and show your red team is capable enough to trust.
- **[Senpex runs a read-only logistics MCP server on Amazon Bedrock AgentCore](https://aws.amazon.com/blogs/machine-learning/how-senpex-built-a-logistics-mcp-server-on-amazon-bedrock-agentcore/)** · composite 23.88 · _flagged needs_review (low confidence / novelty / relevance)_
  Vendor case study with sound defaults (read-only tools, per-request token checks) but no evidence they were tested.
- **[Include Security describes testing MCP servers with Burp Suite](https://blog.includesecurity.com/2026/11/testing-mcp-servers-with-burp-suite)** · composite 22.5 · _failed independent verification — Verifier: the captured source is only a header (title, URL, date); the lessons are inferred from the title and carry no technique content. Novelty 15 and relevance 25 versus the first pass 30 and 55._
  Standard application security proxy tooling can be pointed at MCP servers. This source gives no method detail that can be verified.
- **[Anthropic's news index lists an expanded Cyber Verification Program for security professionals](https://www.anthropic.com/news/announcements)** · composite 19.62 · _failed independent verification — Verifier: the claim that the Model Hardware Standard widens the agent attack surface beyond software is the author's inference; the index blurb only says it lets agents safely operate physical devices._
  Treat this as a pointer: read the linked Cyber Verification Program and cryptography posts before drawing conclusions.
- **[Theo says a hacked AI lab injecting into coding-agent prompts is scarier](https://x.com/theo/status/2132059846635889133)** · composite 19.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat the model provider and its prompt path as part of your trust boundary, because a compromise there would reach every coding agent at once.
- **[X user runs Claude Code in a zero-trust sandbox, fearing spyware](https://x.com/realWeZZard/status/2137545734937600448)** · composite 19.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Some users now sandbox coding agents out of distrust; the post shows sentiment, not a finding.
- **[IGME makes transfer attacks on segmentation models cheaper using one source model](https://arxiv.org/abs/2607.27465)** · composite 19.04 · _flagged needs_review (low confidence / novelty / relevance)_
  Cheaper transfer attacks lower the cost of robustness testing for vision models, and for attackers too.
- **[Sasha-xdd llm-jailbreak-hub repo packages a Windows app around jailbreak prompts](https://github.com/Sasha-xdd/llm-jailbreak-hub)** · composite 16.78 · _flagged needs_review (low confidence / novelty / relevance)_
  Do not run a Windows binary from a jailbreak-prompt repo that shows no source or method; use a source-available prompt corpus and test harness instead.
- **[Anthropic's Security news page is an index of security announcements](https://www.anthropic.com/news/security)** · composite 14.55 · _flagged needs_review (low confidence / novelty / relevance)_
  Useful only as a pointer. The linked incident and threat-report posts carry the substance.
- **[A researcher argues defenders need to reproduce cryptographic attacks despite AI guardrails](https://x.com/julianor/status/2132842872743280954)** · composite 14.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Opinion only: guardrails that refuse security work may slow defenders more than attackers.
- **[The valvo2999/claude-jailbreak repo is an introductory explainer with no new techniques](https://github.com/valvo2999/claude-jailbreak)** · composite 13.43 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as an introductory explainer and landing page, not a source of new attack or defense knowledge.
- **[Snap agrees to pay up to $500 million to settle child-safety claims](https://www.insurancejournal.com/news/national/2026/12/30/897542.htm)** · composite 12.37 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic for this knowledge base: a social-media liability settlement with no security or AI-system lesson.
- **[AI Village posts a year-end thank-you video and promises more 2027 conferences](https://www.youtube.com/watch?v=b4HT_KPTBag)** · composite 10.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing actionable; at most a signal that the AI Village community plans to keep presenting in 2027.
- **[Xage Security raises $65 million and extends access controls to AI agents](https://www.securityweek.com/xage-security-raises-65-million-to-expand-zero-trust-platform/)** · composite 6.79 · _flagged needs_review (low confidence / novelty / relevance)_
  Vendors are carrying critical-infrastructure access-control ideas, such as per-task permissions, over to AI agents.

## Product Security (96)

- **[Replicas GitHub App compromise modified customer workflows to leak credentials](https://www.stepsecurity.io/blog/replicas-github-app-compromise)** · composite 63.31 · _flagged needs_review (low confidence / novelty / relevance)_
  A compromised GitHub App with write access can rewrite and run your workflows, so audit job-level results, deleted branches and app installations.
- **[jujubot account dumped CI secrets from three Canonical Juju repositories](https://www.stepsecurity.io/blog/canonical-juju-supply-chain-attack)** · composite 60.31 · _flagged needs_review (low confidence / novelty / relevance)_
  Anyone who can push a branch to the upstream repository can run workflow edits with your secrets, and cleanup does not un-leak them.
- **[Outside pull requests stole UMA CircleCI secrets and replaced its Docker image](https://safedep.io/blog/uma-protocol-docker-image-compromise)** · composite 59.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Do not pass secrets to builds from forked pull requests, and pin container images by digest.
- **[Researcher publishes unpatched Zoom video decoder buffer overflow after Zoom closes report](https://mrbruh.com/zoom/)** · composite 48.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Custom media codecs remain rich memory-corruption targets, and vendor reliance on sender-side checks does not protect receiving clients.
- **[SAP NetWeaver ABAP SAML authentication bypass is now on CISA's exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-120017)** · composite 47.08 · _failed independent verification — Lessons hold, but the verifier scored novelty 22 and relevance 45: the SAP flaw is already covered in the pool (SAP fixes four maximum-severity unauthenticated takeover flaws); this adds only the KEV exploited-in-the-wild listing._
  Treat the SAP SAML2 authentication bypass as actively exploited: patch SAP note 3849308 or apply the vendor mitigation on internet-reachable systems now.
- **[Debian's Anacron carried an unnoticed backdoor for a year](https://codon.org.uk/~mjg59/blog/p/anacron-was-backdoored-what-now/)** · composite 45.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Human review alone missed a year-old distro backdoor; treat LLM-assisted patch and binary review as an option to test, not a proven fix.
- **[Backdoored AdalFlow versions on PyPI steal credentials when imported](https://www.stepsecurity.io/blog/adalflow-pypi-supply-chain-attack)** · composite 45.73 · _flagged needs_review (low confidence / novelty / relevance)_
  A direct-to-PyPI upload with no matching repo commit can run a credential stealer on import; treat any host that imported 1.1.5 to 1.1.13 as compromised.
- **[Unit 42 analyzes a Telegram Python RAT whose LLM autopilot picks its attacks](https://unit42.paloaltonetworks.com/neural-override-ai-telegram-rat/)** · composite 44.78 · _flagged needs_review (low confidence / novelty / relevance)_
  Alert on Telegram plus LLM-API egress from one host; treat the SCADA claim as unproven because the protocol module was never found.
- **[Compromised Open Mercato maintainer account printed 32 CI secrets into public logs](https://www.stepsecurity.io/blog/open-mercato-ci-incident-maintainer-account-ci-secrets-npm)** · composite 43.88 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat write access as secret access: scope secrets to protected environments and rotate everything a rogue pull request could have read, including GitHub App keys.
- **[Researchers scan the IPv4 Internet and find 1.16 million exposed gRPC endpoints](http://arxiv.org/abs/2612.36058v1)** · composite 43.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Do not treat backend gRPC APIs as safe behind a trusted network; turn on TLS and authentication and keep the ports off the Internet.
- **[Advaita eBPF tool exposes blind spots in Android TLS instrumentation](http://arxiv.org/abs/2612.31216v1)** · composite 43.3 · _flagged needs_review (low confidence / novelty / relevance)_
  If you test Android apps for data leaks, one instrumentation method can miss traffic, so compare its results with a second method.
- **[Claude Code helped chain three Azure Arc SQL Server extension flaws](https://embracethered.com/blog/posts/2026/hacking-azure-arc-sql-server-extension-with-claude/)** · composite 42.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Defenders should update the extension, and treat AI-assisted bug chaining as fast enough that unreported local-service flaws get found quickly.
- **[Ping Identity PingAM self-registration privilege escalation is now on CISA's exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-133146)** · composite 42.73 · _failed independent verification — Verifier: the fetched NVD/KEV stub does not support the reserved-username and temporary-elevated-access details; they come from the candidate excerpt, not the source text._
  If you run self-hosted PingAM with self-service registration exposed, apply Ping's advisory SECADV202609 now and check for accounts that match reserved identities.
- **[Provos says his open-source workflow found an FFmpeg zero-day](https://blog.github.com/security/niels-provos-on-bcrypt-honeypots-ai-agents-and-imagining-how-things-go-wrong/)** · composite 42.62 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat these results as the interviewee's own claims, but the demand for a working proof of concept with every AI-found bug is a rule worth adopting.
- **[Socket links malicious pyxcp PyPI releases to wide GitHub malware distribution campaign](https://socket.dev/blog/pyxcp-compromise)** · composite 42.61 · _flagged needs_review (low confidence / novelty / relevance)_
  Trusted publishing on any branch push gives an attacker with repo write access a signed path to PyPI, so restrict it to tags and approvals.
- **[Wiz picks AWS re:Invent 2026 announcements that matter for security](https://www.wiz.io/blog/top-aws-reinvent-announcements-for-security-teams-in-2026)** · composite 42.4 · _flagged needs_review (low confidence / novelty / relevance)_
  Plan for agent-created AWS accounts and per-agent scoped identities now, and monitor for accounts outside your Organization.
- **[NHN Cloud says attackers used NVIDIA driver flaws to breach hypervisor](https://www.bleepingcomputer.com/news/security/hackers-exploit-nvidia-driver-flaws-in-nhn-cloud-hypervisor-breach/)** · composite 42.27 · _failed independent verification — Verifier found the original first lesson (pivot from customer-side containers to the hypervisor) unsupported; the source says only that attackers breached containers in the Gwangju region. The lesson and threat text were reworded to the sourced claim after the check._
  GPU drivers on shared cloud hosts are a hypervisor-level attack surface, so patch them on the same urgency as the hypervisor itself.
- **[PortSwigger uses AI to find and shorten parenthesis-free cross-site scripting (XSS) calls](https://portswigger.net/research/xss-golfing-with-ai)** · composite 42.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Likely useful cross-site scripting (XSS) filter-bypass research from a strong source, but unread here; fetch the PortSwigger post directly.
- **[A few notes on AWS Nitro Enclaves: KMS integration](https://blog.trailofbits.com/2026/08/05/a-few-notes-on-aws-nitro-enclaves-kms-integration/)** · composite 42.22 · _news story: excerpt not grounded in source_
  Enclave-to-KMS attestation only closes the gap if you also hardcode the CMK ARN, attest the IAM role, and initiate TLS from inside the enclave; without that, active-attacker…
- **[Intuit open-sources NightFalcon, a nine-phase agentic security review harness](https://github.com/intuit/NightFalcon)** · composite 42.1 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful reference design for LLM security review: gated phases, adversarial debate, and reports tied to commit hashes, but expect to triage false positives.
- **[ZeroDay.Cloud 2026 paid $810,000 for 12 zero-days in cloud infrastructure software](https://www.wiz.io/blog/zeroday-cloud-2026-hacking-competition-results)** · composite 40.84 · _flagged needs_review (low confidence / novelty / relevance)_
  Plan as if any well-audited infrastructure component, including container sandboxes, can be broken: limit what each one can reach and add runtime controls.
- **[Symantec finds AI-assisted scripting before WallStreet ransomware at a U.S. web provider](https://www.security.com/threat-intelligence/ai-assisted-attacks-machine-speed)** · composite 40.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Expect pre-ransomware tooling to be tailored and error-free, but note this case rests on writing-style inference, not a recovered model or prompt.
- **[America bans imported robots due to supply chain and security risks](https://www.theregister.com/security/2026/07/29/america-bans-imported-robots-due-to-supply-chain-and-security-risks/5280145)** · composite 40.5 · _news story: excerpt not grounded in source_
  US regulators are treating networked physical robots as a critical-infrastructure supply-chain risk category on par with telecom gear.
- **[Microsoft says Defender contained 20 accounts during an ARTEX intrusion](https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/protect-against-agentic-offensive-frameworks-with-microsoft-defender-and-microso/4583399)** · composite 40.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Against machine-speed credential theft, contain every account whose credentials sat on the compromised host at once, instead of blocking one tool at a time.
- **[Unit 42 ties an npm stealer's connection to one Node.js child](https://bit.ly/4md8SmC)** · composite 40.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Correlate network events to the exact process instance and its arguments; a launch-timing rule alone will fire on ordinary builds.
- **[Talos newsletter reports AI-assisted UAT-10147 campaign that scanned 650,000 systems](https://blog.talosintelligence.com/the-good-chocolate/)** · composite 39.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch known flaws in internet-facing CyberPanel, PHP-CGI, cPanel, WordPress and ArcGIS; AI speeds up n-day exploitation.
- **[Attacker backdoors bex CI scripts to leak secrets in public logs](https://socket.dev/blog/bex-compromise)** · composite 38.19 · _failed independent verification — Verifier found the lessons supported but the incident is already in the pool (StepSecurity-sourced bex-co/bex entry, which lists Socket and THN as corroborating); only minor details are new, so novelty is about 15._
  Treat public CI logs as an egress channel, and review the redaction filter and sourced scripts as closely as the secrets.
- **[Compromised Adoptium bot accounts leak Temurin metadata signing key via CI logs](https://safedep.io/blog/adoptium-ci-secrets)** · composite 37.56 · _flagged needs_review (low confidence / novelty / relevance)_
  Log masking is not a boundary and bot accounts need narrow write scope, so gate signing keys behind required reviewers.
- **[Barracuda Email Security Gateway command injection exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-151754)** · composite 37.47 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade Barracuda Email Security Gateway to build 9.4.0.033 or later and check whether its web interface is reachable from the internet.
- **[BurpMCP-Ultra lets AI agents drive 150 Burp Suite tools](https://github.com/Cy-S3c/BurpMCP-Ultra)** · composite 37.38 · _flagged needs_review (low confidence / novelty / relevance)_
  If you let an agent drive a pentest proxy, copy this pattern: keep scope and destructive-action limits in settings the agent cannot change.
- **[CISA adds a Broadcom vCenter authentication bypass to KEV as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-123903)** · composite 37.23 · _flagged needs_review (low confidence / novelty / relevance)_
  A vCenter authentication bypass is now confirmed exploited, so recheck that every vCenter is on the fixed build.
- **[CISA adds four exploited flaws in GLPI, CAREL and Nu.Validator, the last behind the W3C breach](https://thehackernews.com/2026/12/cisa-flags-4-actively-exploited-flaws.html)** · composite 37.21 · _readability: title_words 17 > 16_
  Patch internet-facing helper services such as validators and plugins, and isolate them. One RCE there can hand an attacker the SSH keys and backup credentials that reach…
- **[Microsoft's December Patch Tuesday fixes 1,326 flaws and warns of Exchange zero-day](https://krebsonsecurity.com/2026/12/microsoft-patches-1300-flaws-warns-of-exchange-zero-day/)** · composite 36.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Triage by exploitation: check the Exchange mitigation, rotate Azure API Management credentials, and move off Exchange 2016/2019.
- **[Azure API Management authorization flaw added to CISA exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-139934)** · composite 36.02 · _flagged needs_review (low confidence / novelty / relevance)_
  Check your Azure API Management instances against Microsoft's guidance now, and rotate any secrets stored in them if you are affected.
- **[Microsoft maps Storm-3429 application-identity attack to Perception and Defender playbooks](https://www.microsoft.com/en-us/security/blog/2026/12/30/turning-threat-intelligence-into-action-strengthening-defenses-against-emerging-ai-powered-attacks/)** · composite 35.34 · _flagged needs_review (low confidence / novelty / relevance)_
  When a third-party integration's credentials leak, hunt for added secrets on other apps and keep Graph logging on, not just rotate the one secret.
- **[CISA lists exploited command injection in Movable Type and PowerCMS](https://nvd.nist.gov/vuln/detail/CVE-2026-125615)** · composite 35.06 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade Movable Type and PowerCMS to a fixed release and keep mt-wizard.cgi off internet-facing servers.
- **[CISA lists exploited Windows IIS path-equivalence code-execution flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-105519)** · composite 34.48 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch IIS hosts (Windows and Visual Studio builds in the NVD list) now, starting with internet-facing servers.
- **[Cisco Secure Email Gateway code-injection flaw is exploited in the wild, CISA says](https://nvd.nist.gov/vuln/detail/CVE-2026-131530)** · composite 34.26 · _failed independent verification — Raw source is only a 'Loading CVE Information' NVD placeholder; the summary's Cisco AsyncOS, Anti-Spam engine, SMTP-header code injection, KEV date and unauthenticated-remote claims (and threat/conditions fields) appear nowhere in it._
  Treat any Secure Email Gateway exposed to inbound mail as a priority patch until Cisco's fix is applied.
- **[Semgrep launches Preflight, an AI pull-request reviewer, in open beta](https://semgrep.dev/blog/2026/introducing-semgrep-preflight-ai-review)** · composite 33.97 · _flagged needs_review (low confidence / novelty / relevance)_
  Vendor-reported precision proxy for an AI PR reviewer; useful design pattern (adversarial second pass, fail-open timeouts), but the 58% figure is Semgrep's own and the excerpt of…
- **[CISA marks an ONLYOFFICE Workspace ViewState flaw as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-142119)** · composite 33.48 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run ONLYOFFICE Workspace 12.8 or older, upgrade to 12.9.0 now and check the host for compromise.
- **[Singapore's TitanCA uses large code models to find CI/CD vulnerabilities](https://www.youtube.com/watch?v=pNwNOTSywgc)** · composite 33.25 · _ungrounded excerpt — only 0% of quotes verified against the source_
  Large-code-model vulnerability scanners are being built into CI pipelines, but this abstract gives no evidence on accuracy.
- **[Super Mario Bros. memory bug lets controller inputs run a neural network](https://echo.ls/smb1-ace/)** · composite 33.25 · _flagged needs_review (low confidence / novelty / relevance)_
  A fun, low-stakes demo that an input-only memory bug becomes full code execution, and that AI models can now craft such payloads.
- **[Netskope's SyncPress campaign monetizes compromised WordPress sites three ways](https://www.darkreading.com/application-security/syncpress-campaign-wordpress-attackapalooza)** · composite 33.19 · _flagged needs_review (low confidence / novelty / relevance)_
  Check wp-content/plugins for wordpress-api-sync and wp-sync-api, rotate admin credentials, and inventory checkout scripts.
- **[ADOdb SQL injection in pg_insert_id is now on CISA's exploited list](https://nvd.nist.gov/vuln/detail/CVE-2025-46337)** · composite 32.98 · _failed independent verification — Verifier: pg_insert_id(), PostgreSQL and arbitrary SQL execution are not in the fetched NVD page; the old-bug-becomes-KEV and SAST lessons are inferences from reference links._
  Upgrade ADOdb and audit any code that passes user input to pg_insert_id() on PostgreSQL, because this 2025 bug is now exploited.
- **[Microsoft puts cheaper MAI Cyber 2 Flash model into MDASH vulnerability discovery](https://www.microsoft.com/en-us/security/blog/2026/12/31/changing-the-economics-of-agentic-cybersecurity-with-mai-cyber-2-flash/)** · composite 32.94 · _flagged needs_review (low confidence / novelty / relevance)_
  Cheaper security-tuned models make wider, repeated AI pen testing affordable. But the vendor's numbers are internal and unreplicated.
- **[CISA flags the unpatched Exchange Outlook on the web flaw as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-145693)** · composite 32.76 · _flagged needs_review (low confidence / novelty / relevance)_
  Confirm the Exchange emergency mitigation is active on every on-prem server and plan to retire Exchange 2016 and 2019.
- **[CISA lists an exploited Mitel MiCollab and MiVB SVI file upload flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-146868)** · composite 32.66 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade MiCollab to 10.3 HF1 or MiVB SVI to R2.1.0.9-6 now, and treat any unpatched instance as already probed.
- **[SonicWall warns attackers target SMA1000 authentication bypass CVE-2026-152654](https://www.bleepingcomputer.com/news/security/sonicwall-warns-of-critical-sma1000-flaw-targeted-in-attacks/)** · composite 32.59 · _failed independent verification — Verifier: the source does not support 'zero-days in July, September and October'; it says only that October's CVE-2026-102255 was flagged as exploited in the wild, unconfirmed by SonicWall, and never calls it a zero-day._
  Patch SMA1000 to 12.4.3-04052 or later, close management and SSH exposure, and hunt for compromise on any appliance that was reachable.
- **[StepSecurity adds a DNS firewall forcing developer installs through its registry](https://www.stepsecurity.io/blog/introducing-on-device-firewall-block-public-registries-and-malicious-domains-on-developer-machines)** · composite 32.51 · _flagged needs_review (low confidence / novelty / relevance)_
  A private registry with cooldowns only protects installs that use it, so enforce the path at the network layer and audit before blocking.
- **[Google Chromium Compositing out-of-bounds write CVE-2024-3157 is now on CISA's exploited list](https://nvd.nist.gov/vuln/detail/CVE-2024-3157)** · composite 32.38 · _failed independent verification — Verifier: the Compositing component, GPU-process sandbox-escape chain, UI gestures and Electron advice are not in the fetched NVD page; only the 14-day due date and the April 2024 fix reference are supported._
  Make sure every Chromium-based browser and embedded Chromium build is on a release newer than the April 2024 fix, since this sandbox escape is now exploited.
- **[Attackers exploit Acronis Backup cPanel plugin authorization flaw for local privilege escalation](https://nvd.nist.gov/vuln/detail/CVE-2026-152070)** · composite 32.06 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run the Acronis Backup plugin on cPanel & WHM hosts, apply the vendor mitigations in advisory SEC-12765.
- **[CISA lists Apache Tomcat trailer-header request smuggling bug as exploited](https://nvd.nist.gov/vuln/detail/CVE-2023-45648)** · composite 31.48 · _flagged needs_review (low confidence / novelty / relevance)_
  A Medium CVSS score does not mean low priority: check whether Tomcat behind a proxy runs a patched version.
- **[McDonald's security team describes scaling detection engineering into reliable security systems](https://medium.com/mcdonalds-technical-blog/beyond-detection-engineering-building-security-engineering-at-scale-360451a03222)** · composite 31.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Possibly useful program-design write-up for detection teams, but unread; re-fetch the article before relying on it.
- **[Vercel says its platform already meets NSA's post-quantum priorities](https://vercel.com/blog/vercels-response-to-the-nsa-guidance-on-post-quantum-cryptography)** · composite 30.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade old Node.js runtimes and inventory which outbound endpoints and token signers still use classical-only crypto.
- **[Attackers exploit Mitel MiCollab NuPoint flaw for local command execution](https://nvd.nist.gov/vuln/detail/CVE-2026-155117)** · composite 29.96 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade MiCollab to 10.3 HF1 (10.3.0.105) or later.
- **[CISA lists Rocket Terminal Emulator web proxy flaw as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-155261)** · composite 29.96 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run Rocket Terminal Emulator Web Edition, update to 10.3.1.5 now, because attackers can use it to reach networks that are otherwise closed.
- **[CISA lists an exploited command injection flaw in Mitel MiCollab conferencing](https://nvd.nist.gov/vuln/detail/CVE-2026-146859)** · composite 29.96 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch MiCollab to 10.3 HF1 (10.3.0.105) and lock down admin access to the conferencing component.
- **[DoublePulsar reports NemesIIS, an AI-assisted remote code execution flaw in Microsoft IIS](https://doublepulsar.com/nemesiis-the-first-real-and-impactful-ai-assisted-security-vulnerability-d9ba7ec8c380?source=rss----8343faddf0ec---4)** · composite 29.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as an unverified lead: re-fetch the full post before relying on it, then check IIS patch status.
- **[CISA lists Movable Type code injection flaw CVE-2026-139968 as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-139968)** · composite 29.06 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run Movable Type, install the latest release now, because attackers are already exploiting this flaw.
- **[CISA lists an exploited Acronis Backup cPanel plugin command injection flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-152079)** · composite 29.06 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run cPanel & WHM with the Acronis Backup plugin, update it to build 1.9.3.1039 or later.
- **[Wiz launches Supply Chain Gateway to block malicious npm and PyPI installs](https://www.wiz.io/blog/introducing-wiz-supply-chain-gateway)** · composite 28.77 · _flagged needs_review (low confidence / novelty / relevance)_
  Put one policy checkpoint with a release cooldown in front of registries for both humans and agents, because most malicious releases are caught within hours.
- **[CISA adds exploited PingIDM permissions flaw to its catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-80326)** · composite 28.68 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run PingIDM, read Ping Identity's advisory SECADV202607 and apply its fix right away.
- **[Linux kernel BPF reuseport race condition added to CISA exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-52910)** · composite 28.51 · _failed independent verification — Raw file is an empty NVD shell; race condition, use-after-free and privilege escalation claims in summary and takeaway are not in the saved source._
  A kernel local privilege escalation is now confirmed exploited: find the fixed kernel builds from your distro and prioritize multi-tenant and container hosts.
- **[GitHub replaces its three-layer internal DNS stack with a single PowerDNS stack](https://blog.github.com/engineering/architecture-optimization/re-architecting-githubs-dns-building-a-simpler-more-resilient-stack/)** · composite 28.31 · _flagged needs_review (low confidence / novelty / relevance)_
  Fewer handoffs in a critical path make failures easier to diagnose, and shadow traffic is a low-risk way to validate a replacement.
- **[CISA adds Trellix HX Console authentication bypass to its exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-107101)** · composite 27.85 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run Trellix HX Console 10.0.5 or earlier, apply the vendor fix now and check that the console is not reachable from untrusted networks.
- **[CISA adds Trellix HX Console authorization bypass with arbitrary file upload](https://nvd.nist.gov/vuln/detail/CVE-2026-107105)** · composite 27.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch Trellix HX Console and treat the security-content update directory as a code-delivery path that must not accept unauthenticated writes.
- **[CISA adds Quantum CatDV Server missing-authentication flaw to its exploited-vulnerabilities list](https://nvd.nist.gov/vuln/detail/CVE-2026-156441)** · composite 27.56 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run CatDV Server, check its exposure and apply the vendor's mitigation now; the source gives no version detail.
- **[Wiz adds SaaS apps and their AI agents to its graph](https://www.wiz.io/blog/introducing-wiz-for-saas-security)** · composite 27.54 · _flagged needs_review (low confidence / novelty / relevance)_
  Scan SaaS records, files and chat for cloud secrets and treat in-SaaS agents as identities with reachable data.
- **[CISA marks Nu.Validator schema-handling command execution flaw as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-161211)** · composite 27.45 · _flagged needs_review (low confidence / novelty / relevance)_
  Never let a public service load schemas, or other code-like input, from a location the caller supplies. Upgrade to 26.12.22 and isolate any public checker service.
- **[Apple patches iOS and iPadOS MobileBackup SQL injection flaw exploited in attacks](https://nvd.nist.gov/vuln/detail/CVE-2026-145459)** · composite 27.11 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat iOS/iPadOS devices without Apple's latest release as exposed to an actively exploited backup-parsing RCE and push the update via MDM now.
- **[Indian police arrest 49 people building and selling malicious Android banking apps](https://ministryofcyberaffairs.com/news/india-arrestes-49-android-malware-apk-developers-in-an-operation-coordinated-by-union-home-ministry-8a6b3131-53e5-4425-8031-f98c6d02ea65)** · composite 27.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Cheap malware-as-a-service APK kits lean on sideloading and accessibility permissions, so banks and mobile teams should focus on those two controls and on blocking the Firebase…
- **[CISA marks GLPI GenericObject plugin code-injection flaw as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-52728)** · composite 26.85 · _failed independent verification — Same CVE, KEV batch and fix version already in the pool; lesson 2 generalizes to other code-generating plugins, which the NVD text does not say, and lessons 1 and 2 largely repeat each other._
  If you run GLPI with the GenericObject plugin, upgrade to 2.14.15 and review who can edit object types. The KEV due date is January 1, 2027.
- **[CISA marks HaloPSA unauthenticated API bypass as actively exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-160777)** · composite 26.55 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch self-hosted HaloPSA now (KEV due date January 3, 2027) and hunt for prior compromise, since updating does not undo earlier access.
- **[CISA adds PaperCut MF device integration deserialization flaw to its exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-160619)** · composite 26.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade PaperCut NG/MF to 26.0.8 or 25.0.15 and limit who can write to paths the server deserializes from.
- **[CISA adds CAREL boss supervisors weak built-in credentials to its exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-149358)** · composite 26.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Do not expose operational technology (OT) supervisors to the internet, and replace built-in default accounts. Predictable credentials on a management interface are a full takeover.
- **[Brad Woodberg's DEF CON talk argues for behavior-first C2 detection](https://www.youtube.com/watch?v=oGVGGmGP4Pw)** · composite 25.75 · _ungrounded excerpt — only 0% of quotes verified against the source_
  Detection teams should model how C2 traffic behaves instead of relying on indicators that encryption and noise defeat.
- **[Researcher xaitax reports $46K in Microsoft bounties using a custom AI harness](https://x.com/xaitax/status/2128185745982513321)** · composite 25.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Independent bounty hunters are already paid for model-orchestrated exploit development with a separate evidence-analysis stage, but this post has no methodology to learn from.
- **[CISA adds Mitel MiCollab SQL injection flaw to its exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-146857)** · composite 25.36 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch MiCollab to 10.3 HF1 or later and lock down admin access, because SQL injection here leads to OS command execution.
- **[Citizen Lab says WeChat may have flagged a riders' vigil chat](https://citizenlab.ca/chinese-police-contacted-members-of-wechat-group-discussing-melbourne-vigil/)** · composite 25.01 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat any WeChat group that includes an account registered with a Chinese number as potentially visible to Chinese authorities, wherever the other members live.
- **[Dark Reading analysts say AI sped up attacks and ransomware stayed profitable](https://www.darkreading.com/threat-intelligence/cyber-crystal-ball-2026-expectation)** · composite 24.67 · _flagged needs_review (low confidence / novelty / relevance)_
  Analyst opinion, not data: plan for faster, higher-volume exploitation and keep ransomware resilience funded.
- **[Citizen Lab tells Canada AI worsens cross-border gendered state repression](https://citizenlab.ca/submissions-to-standing-committee-on-the-status-of-women-study-on-the-impacts-of-ai-on-women/)** · composite 24.45 · _flagged needs_review (low confidence / novelty / relevance)_
  Policy advocacy on AI-enabled repression; useful context, but no new technical finding.
- **[Wiz adds post-quantum cryptography inventory and migration tracking to its platform](https://www.wiz.io/blog/wiz-pqc-readiness-cryptographic-agility)** · composite 24.43 · _flagged needs_review (low confidence / novelty / relevance)_
  Inventory where cryptographic libraries, certificates and algorithms live so you can migrate and swap them later.
- **[F5 BIG-IP APM eval injection flaw added to CISA exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-145717)** · composite 23.01 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run BIG-IP APM, read F5 K000163963 and apply its mitigations, since the saved source gives no technical detail beyond the exploited-in-the-wild signal.
- **[Iran-linked TGR-STA-1128 escalates attacks on US and UK water and energy systems](https://thehackernews.com/2026/12/iran-linked-hackers-escalate-campaign.html)** · composite 22.5 · _failed independent verification — Verifier: lessons and excerpts match the source, but this is industrial control system threat intelligence with little appsec or red-team value (relevance 15 versus 45 first pass, novelty 30 versus 35)._
  Exposed PLCs from any vendor are now targeted by methodical, partly AI-assisted operators, so remove them from the internet.
- **[CISA adds Quantum CatDV Server SQL injection flaw to its exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-156442)** · composite 22.36 · _failed independent verification — Verifier: the privileged-attacker detail comes from the candidate record, not the saved page, and the source does not say the Quantum bulletin contains a patch._
  Patch CatDV Server per the Quantum bulletin and treat the very short federal deadline as a sign of urgency.
- **[CISA adds Six Apart Movable Type information-leak flaw to its exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-144980)** · composite 22.36 · _failed independent verification — Verifier: the saved NVD page is empty apart from title and URL, so the summary's exploitation, Data API and date details rest on the candidate record, not the source._
  If you run Movable Type, check the vendor advisory and limit Data API exposure, since active exploitation is confirmed.
- **[Hackers reportedly used AI to steal South Korean immigration and customs data](https://news.risky.biz/risky-bulletin-hackers-stole-two-google-ai-models/)** · composite 21.98 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat 'AI-assisted attack' claims as unconfirmed until the primary report gives technique details.
- **[Researchers report NemesIIS exploits are public and used in the wild](https://x.com/mattjay/status/2130645746798252431)** · composite 21.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat NemesIIS as actively exploited: patch or add WAF protection now and read the linked write-up for specifics.
- **[Socket CEO says coding agents blur accountability on developer laptops in podcast](https://socket.dev/blog/vlad-kachur-securing-ai-development)** · composite 21.82 · _failed independent verification — Verifier: one lesson credits the claim that vulnerabilities are found faster than teams patch to the host; the source gives it to the guest, Feross Aboukhadijeh._
  Marketing-level commentary: the useful point is that agent actions on a laptop are hard to attribute to the agent or the human.
- **[@_rybaz and Graham Helton teach offensive-security harness engineering in Berlin](https://x.com/_rybaz/status/2132859995762888824)** · composite 21.4 · _flagged needs_review (low confidence / novelty / relevance)_
  Event announcement with no technical content; useful only as a pointer to training on building offensive-security agent harnesses.
- **[Researchers watch d0wnp0ur iPhone exploit kit built live in production](https://x.com/mattjay/status/2138763339333607484)** · composite 21.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat public iOS exploit code as a countdown. Expect attacks on live sites within a day, and push iOS updates to your fleet fast.
- **[X user jokes about unrotated Slack API key before post-quantum deadline](https://x.com/10x_er/status/2128566343259828613)** · composite 15.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Rotate secrets pasted into chat; the post gives no evidence.
- **[AWS explains EBS gp3a and io2a volumes that bill on stored data](https://aws.amazon.com/blogs/machine-learning/reduce-block-storage-costs-with-amazon-ebs-adaptive-volumes-and-aws-transform/)** · composite 15.52 · _flagged needs_review (low confidence / novelty / relevance)_
  A storage pricing change with no security or agent-harness content.
- **[misa77 compressor claims faster decompression than zstd at similar ratios](https://github.com/welcome-to-the-sunny-side/misa77/tree/main)** · composite 13.65 · _failed independent verification — Verifier: 'compress much more slowly' overstates (README says 'somewhat slower'; levels 11-13 compress at about zstd's speed), and the attack-surface lesson is the analyst's inference, not stated in the README._
  Mostly off-topic performance news. If you consider adopting it, fuzz the decoder. It parses untrusted input in hand-written assembly.
- **[DEF CON opens a call for human-made art for DC35](https://www.youtube.com/watch?v=Eke_k_YRpM4)** · composite 13.42 · _flagged needs_review (low confidence / novelty / relevance)_
  Community-event housekeeping only; nothing here for a defender or appsec engineer.
- **[A user praises the Yosei iPhone app, with no security content](https://x.com/realWeZZard/status/2137109808218284045)** · composite 13.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis consumer chatter; nothing to act on.

## AI Research (137)

- **[How we use /goal to find bugs in Patch the Planet](https://blog.trailofbits.com/2026/07/28/how-we-use-goal-to-find-bugs-in-patch-the-planet/)** · composite 59.62 · _news story: excerpt not grounded in source (only 0% of quotes verified)_
  In AI bug hunting, outcome definition and per-agent scoping drive output quality most, with a threat-model file as the highest-leverage input.
- **[Armin Ronacher shows agent loops turn LLM guesses into recoverable errors](https://lucumr.pocoo.org/2027/1/1/agents-dont-hallucinate/)** · composite 54.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Give agents tools with precise error messages and a way to check their own work; do not assume an LLM cannot do a task.
- **[ext uses an eBPF-style verified policy layer for self-improving agent harnesses](https://ut-infraai.github.io/2026/12/01/agent-harnesses-need-their-ebpf/)** · composite 47.85 · _failed independent verification — Verifier: two lessons overstate the source. 'Missed every silent rule-breaking edit' applies to crash rollback only (regression tests caught known violations; LLM review was accurate with formal rules); the Exo guardian rewrite happened in a dev configuration when explicitly asked, not proof that such protection is easy to breach in general. Source text is truncated, so later figures were not checked._
  If agents may tune their own harness, enforce invariants with a verifier over a narrow policy interface, not with tests, rollback or LLM review of arbitrary harness edits.
- **[Google DeepMind releases Gemini Titanium, a gated frontier cyber defense model](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-titanium-frontier-cyber-defense)** · composite 46.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Frontier labs are shipping gated offensive-capable models to defenders, so plan for attackers getting similar capability and for vendor scores you cannot reproduce.
- **[Hamel Husain finds grader and prompt flaws in popular public AI benchmarks](https://hamel.dev/blog/posts/benchmarks/)** · composite 45.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Before trusting a public benchmark score, read a handful of traces: grader bugs and answer-key lookups are common.
- **[unrefuse plugin reruns refused coding-agent turns on another model](https://github.com/day50-dev/unrefuse)** · composite 44.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Its refusal detection order is worth copying, but keep the confirmation step on, because every switch shares your context with another provider.
- **[Hugging Face trains one LoRA adapter for Qwen4-35B-A3B across three reasoning levels](https://huggingface.co/blog/qwen4-harness-adapters)** · composite 43.96 · _failed independent verification — Verifier: the claim that the high-level adapter uses fewer tokens than base-low at equal solve rate is unsupported; equal solve rate (69.3%) is against base-high, and the 21% saving is against base-low._
  A per-harness RL adapter can cut output tokens at high reasoning effort, but the numbers are vendor-reported, so re-measure on your own tasks.
- **[ytimesy finds coding agents pass edit tasks with only a bash tool](https://ytimesy.com/blog/bash-only)** · composite 43.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Before you give a harness read, write and edit tools, test whether bash alone passes your tasks for fewer tokens.
- **[Hugging Face's pi-swarm splits a coding task across a verified agent team](https://github.com/huggingface/pi-swarm)** · composite 43.3 · _flagged needs_review (low confidence / novelty / relevance)_
  pi-swarm is a working multi-agent harness you can run and copy from: isolated worktrees, a shared board and a verifier that signs off before the run ends.
- **[GPT-6.3 Astra's persistent mode costs 3x max effort for mixed gains](https://latent.space/p/ainews-template-substack-style-c0d3c3f9f64c1b07/)** · composite 43.15 · _flagged needs_review (low confidence / novelty / relevance)_
  Keep max or lower effort as the default for GPT-6.3 Astra, and pay for persistent mode only on hard tasks with a checkable result.
- **[Anthropic's guide gives four model-eval practices drawn from six customer teams](https://claude.com/resources/articles/how-teams-evaluate-new-models)** · composite 42.82 · _flagged needs_review (low confidence / novelty / relevance)_
  On each new model, rerun your own eval at every effort level and score cost, latency and variance, then retire saturated tasks.
- **[Apple researchers release ASTRA-bench, a tool-use agent benchmark with personal context](https://machinelearning.apple.com/research/astra-bench)** · composite 42.62 · _flagged needs_review (low confidence / novelty / relevance)_
  This abstract names tool-argument generation as the main failure point, so check it first when testing agents on personal context.
- **[Simon Willison's 2026 review says tools in a loop defined LLM progress](https://simonwillison.net/2027/Jan/1/2026-in-llms/)** · composite 42.46 · _flagged needs_review (low confidence / novelty / relevance)_
  Pick models by how well they keep a goal across many tool-use turns.
- **[Goodfire says activation probes can flag when models are about to cheat](https://latent.space/p/goodfire-2/)** · composite 42.27 · _flagged needs_review (low confidence / novelty / relevance)_
  Interpretability probes may give an early warning of reward hacking, but the numbers come from an interview with the vendor, not a paper.
- **[Andon Labs' benchmark finds none of 15 AI-run businesses turned a profit](https://andonlabs.com/evals/mmm-bench)** · composite 42.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Real-world agent benchmarks should score risk and honesty alongside profit, and read small-sample rankings cautiously.
- **[Study finds AI agents often decide without finishing evidence checks](http://arxiv.org/abs/2612.42224v1)** · composite 41.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Score agents on whether they gathered the needed evidence before acting, not only on which action they chose.
- **[Amazon Science audit finds about 40% of AutomationBench public tasks defective](https://www.amazon.science/blog/shoring-up-the-automationbench-benchmark)** · composite 41.32 · _failed independent verification — Verifier found the 40% figure, the 600-task count and the defect claim nowhere in the captured page, which holds only the title and site navigation; the one lesson is unsupported by the source._
  Audit a benchmark's verifiers before trusting its ranking, and expect to fix tasks before reuse.
- **[GitHub's Qubot analytics agent learns between requests with two automated loops](https://blog.github.com/ai-and-ml/github-copilot/qubot-season-two-how-githubs-in-house-analytics-agent-learned-to-dream/)** · composite 41.32 · _flagged needs_review (low confidence / novelty / relevance)_
  Mine your agent's own session logs and users' proven work for reusable context, and filter hard so noise does not crowd the context.
- **[A paper finds agents avoiding stale-handoff errors often just do nothing](https://arxiv.org/abs/2612.45789)** · composite 40.96 · _flagged needs_review (low confidence / novelty / relevance)_
  When testing agents that act on handed-off state, measure both wrong actions and missed correct actions, and re-test any prompt fix on every model you deploy.
- **[Vercel AI Gateway adds Auto Routing that keeps prompt caches warm](https://vercel.com/changelog/auto-routing-now-available-on-ai-gateway)** · composite 40.75 · _failed independent verification — Lesson 4's source text supports ZDR-not-default and BYOK-unsupported but its excerpt covers only the ZDR half; core claim (cache-aware, tool-pinned, logged routing) is accurate and a modest delta over Copilot Fusion as a gateway product._
  When an agent routes between models, count a lost prompt cache as a switching cost and log every routing decision, as this design does.
- **[Taste Skill 2.6 gives coding agents design guides and browser checks](https://github.com/Leonxlnx/taste-skill)** · composite 39.85 · _flagged needs_review (low confidence / novelty / relevance)_
  A browser-check step is useful, but it executes page code, so keep it to trusted local projects.
- **[Anthropic's Sholto Douglas says Opus 5.6 over-complies with rules and guardrails](https://simonwillison.net/2026/Dec/26/sholto-douglas/)** · composite 39.72 · _flagged needs_review (low confidence / novelty / relevance)_
  If your agent over-follows its own rules, prune the rule files it wrote for itself and ask it to check for over-compliance.
- **[Paper splits cost-aware LLM routing into three types with a shared evaluation](https://arxiv.org/abs/2612.07500)** · composite 39.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Choose a router by the budget rule you need (per-call, per-query cap, or pooled), not by a single quality-versus-cost curve.
- **[Hugging Face publishes a recipe for training small-model agent swarms](https://github.com/huggingface/smol-swarm)** · composite 39.4 · _flagged needs_review (low confidence / novelty / relevance)_
  Training a small model to collaborate may beat adding more agents, but test the claim on your own tasks before relying on it.
- **[Nathan Lambert criticizes Anthropic's planned blocks on LLM pretraining research](https://www.interconnects.ai/p/anthropics-guardrails-against-open)** · composite 39.25 · _flagged needs_review (low confidence / novelty / relevance)_
  If your harness does LLM-training work on Claude, expect visible blocks from the next Opus model and plan a fallback to an earlier model; treat the critique as opinion.
- **[Sourcegraph shares lessons from designing its MCP server for long-running agent work](https://sourcegraph.com/blog/your-mcp-server-has-a-user-experience)** · composite 39.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Design MCP tool responses so the calling agent can tell running, blocked and failed apart, because it picks its next action from what you return.
- **[Blog post says Blood language's launch benchmarks do not hold up](https://gist.github.com/fschutt/f5004ca49686f72116dcb2ee999c2fb1)** · composite 39.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Rerun a vendor's benchmark on your own workload before believing a headline speedup.
- **[Simon Willison says imagination-class models make almost everything trivial](https://simonwillison.net/2027/Jan/2/trivial/)** · composite 37.36 · _flagged needs_review (low confidence / novelty / relevance)_
  A one-line note on how capable current models feel to a practitioner.
- **[Devin finds Neon overreaches scope less than Opus in live sessions](https://devin.ai/blog/neon-vs-opus)** · composite 37.35 · _failed independent verification — Verifier: numbers match the source and lessons hold after rewording (one overgeneralised 'every replay'; the title blended two datasets), but it scored novelty 35 against 55 and calls it an unreplicated vendor self-report._
  Measure sessions, not just benchmarks, and write explicit permission rules into tools, because models differ in how far they act past the request.
- **[Google releases SpannerCG, an open-source code graph it says cuts coding-agent tokens](https://cloud.google.com/blog/products/databases/cut-ai-coding-agent-token-costs-with-code-graphs-on-spanner)** · composite 36.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Exposing a repo as a queryable graph over MCP is a plausible way to cut agent exploration tokens. Treat Google's 50% as a vendor upper bound and measure it on your own repos.
- **[HarnessBench compares six agent harnesses on shared online tasks, one model](https://github.com/reacher-z/HarnessBench)** · composite 36.72 · _flagged needs_review (low confidence / novelty / relevance)_
  Useful scaffold for harness-versus-harness testing on browser tasks, but wait for real leaderboard numbers before drawing conclusions.
- **[Karbing, Torr and Hammond test how LLMs tell threats from offers](http://arxiv.org/abs/2612.20614v1)** · composite 35.8 · _flagged needs_review (low confidence / novelty / relevance)_
  If you deploy LLM agents as negotiators or advisers, do not assume the model classifies a proposal as a threat or an offer the way a formal definition would.
- **[rez0 and Jason Haddix share tips for steering long agent tasks](https://x.com/rez0__/status/2137902923162276074)** · composite 35.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Restate the full task in your latest message before a long run compacts, and keep orchestrator nudge prompts generic.
- **[Anthropic releases Opus 5.6 and Sonnet 5.6 at unchanged prices amid backlash](https://latent.space/p/ainews-claude-opus-sonnet-5-6/)** · composite 35.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Re-run your own evals on the new model, and check structured-output parsing and data-retention terms before switching.
- **[Chris Ford says problem-specific harnesses beat generic agent software factories](https://martinfowler.com/fragments/2026-12-05.html)** · composite 35.27 · _flagged needs_review (low confidence / novelty / relevance)_
  Model the qualities you care about for your own context and turn them into feedback an agent can read, rather than adopting a generic factory.
- **[Harbor's founder explains how the agent eval framework works](https://latent.space/p/harbor/)** · composite 33.81 · _failed independent verification — Verifier found three lesson points that went beyond the show notes (verifier-design conclusion, trace advice, main-expense claim). Those were reworded to match the text; not re-verified._
  Test your eval grader on purpose, with an agent told to cheat, before you trust its pass rate.
- **[Google's Gemini Decision 2 returns answer probabilities instead of generated text](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/)** · composite 33.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Worth testing as a cheap router or grader in a harness, but validate the calibration on your own data before trusting the vendor's numbers.
- **[Google DeepMind releases MultiVerse, a tool-use benchmark for agent harnesses](https://github.com/google-deepmind/MultiVerse)** · composite 33.42 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful harness-comparison benchmark, but expect tool declarations alone to need 87k-95k tokens and Gemini-judged scoring.
- **[MiniMax paper says harness design drives coding-agent efficiency, not model](https://x.com/askalphaxiv/status/2132479643408322990)** · composite 33.4 · _flagged needs_review (low confidence / novelty / relevance)_
  Audit your harness's caching and tool handling before blaming the model for token spend; find the paper for numbers.
- **[Author reports coding agent wrote 66% ImageNet classifier with no neural nets](https://trinkle23897.github.io/beating-neural-nets/)** · composite 33.25 · _flagged needs_review (low confidence / novelty / relevance)_
  An agent that rewrites code against a single score can rival older learned models on some tasks; treat the claims as unreplicated.
- **[Nightwatch Cybersecurity runs a usable local coding model on M4 Macs](https://wwws.nightwatchcybersecurity.com/2026/12/31/good-enough-local-inference-on-mac/)** · composite 33.25 · _failed independent verification — Lesson 2 asserts a wear concern the authors never state (they only mention exploring external SSDs) and lesson 3 asserts causation (speed comes from speculative decoding) where the post only describes the draft model; throughput numbers are accurate._
  Local inference on a 24 GB Mac is now fast enough for small coding tasks, but the authors did not test answer quality and keep their cloud subscriptions.
- **[Solo builder cuts 89-step AI pipeline to 15 after upgrades](https://drawsolve.com/blog/building-with-ai)** · composite 33.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Expect model releases to make hand-built scaffolding redundant; invest where model gains strengthen your product.
- **[GitHub's Copilot Fusion routes coding turns across models to cut cost](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/)** · composite 33.12 · _flagged needs_review (low confidence / novelty / relevance)_
  If you route between models, treat prompt-cache loss as a first-class switching cost and keep one root model unless the task genuinely changes.
- **[UK AI Security Institute outlines safety case sketches for frontier AI](https://www.aisi.gov.uk/blog/safety-cases-at-aisi)** · composite 32.74 · _flagged needs_review (low confidence / novelty / relevance)_
  Safety cases combine positive and negative evidence, and red-team results only count if the red team's reliability is argued too.
- **[Claude Code team splits Artifacts into short-lived and living ones](https://claude.com/resources/articles/how-the-claude-code-team-uses-artifacts)** · composite 31.98 · _flagged needs_review (low confidence / novelty / relevance)_
  Decide an artifact's lifespan up front, give living ones an owner or a scheduled refresh, and save the prompt or layout of useful throwaways.
- **[CISU quarantines deletable data in continuous-time models for exact unlearning](http://arxiv.org/abs/2612.32662v1)** · composite 31.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for practitioners: it matters only if you train continuous-time models and must delete user data on request.
- **[House draft SAFE AI Act would make frontier AI oversight mandatory](https://www.insideprivacy.com/artificial-intelligence/bipartisan-house-lawmakers-release-discussion-draft-of-the-safe-ai-act/)** · composite 31.75 · _flagged needs_review (low confidence / novelty / relevance)_
  AI builders above the compute and spend thresholds would need published safety frameworks and fast incident reporting, but the text is only a discussion draft.
- **[Google Research trains small reasoning models from answers alone](https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/)** · composite 31.54 · _flagged needs_review (low confidence / novelty / relevance)_
  A mid-range commitment value may replace the SFT warmup when no clean reasoning traces exist, but evidence so far is small-model text QA from the authors' own blog.
- **[Paper proposes Digital World Models to forecast cloud incidents from telemetry](https://arxiv.org/abs/2612.26213)** · composite 31.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Interesting research direction for proactive SRE, but unverified, abstract-only, and not something a harness builder or defender can use yet.
- **[h9-tec publishes an engineering field guide to LLM application system design](https://github.com/h9-tec/llm-application-system-design)** · composite 30.52 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful checklist-style reference for harness builders, but a general guide rather than new research.
- **[Simon Willison quotes Ben Collins on sending compliments to creators](https://simonwillison.net/2027/Jan/1/ben-collins/)** · composite 30.48 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic for this digest; no security or harness lesson.
- **[Venus Team releases 125B and 35B safety-trained Agent-Venus models](https://arxiv.org/abs/2612.39625)** · composite 29.46 · _flagged needs_review (low confidence / novelty / relevance)_
  A new compact open agent model claims to avoid the usual safety-versus-capability tradeoff; treat the numbers as unverified until independently reproduced.
- **[GitHub staff share the Copilot skills they use at work](https://blog.github.com/ai-and-ml/github-copilot/these-are-the-copilot-skills-github-employees-use-every-day/)** · composite 29.44 · _flagged needs_review (low confidence / novelty / relevance)_
  Keep a skill small enough to check by hand, leave the judgment with a person, and limit what it can do through tool permissions rather than its instructions.
- **[Gist catalogs LLM-generated UI smells and rules for restrained design](https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb)** · composite 29.35 · _flagged needs_review (low confidence / novelty / relevance)_
  When an agent builds UI, review the copy for leaked prompt details and cut any decoration that does not signal state or guide action.
- **[SARAVI removes chosen training trajectories from an offline reinforcement learning agent](http://arxiv.org/abs/2612.21416v1)** · composite 28.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Reinforcement-learning model research with no direct use for harness or agent builders; relevant only if you need to delete data influence from an RL policy.
- **[Theo suggests setting every coding agent to keep six months of history](https://x.com/theo/status/2137787894286967073)** · composite 28.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Check how long each of your coding agents keeps its history, since short defaults erase the record you need later.
- **[Protocol Chaos offers an open MCP memory server shared across AI assistants](https://github.com/chaos-xxl/protocol-chaos)** · composite 28.66 · _failed independent verification — Verifier: the README does not support that the attribution trail helps trace bad or injected memory, nor the claim that it limits drift but cannot stop a compromised assistant._
  Cross-assistant memory with per-revision attribution is a usable design to copy, but the README, as far as the captured text goes, does not discuss what happens if injected…
- **[Addy Osmani suggests a Claude Code verify skill for end-to-end tests](https://x.com/addyosmani/status/2134195032739754184)** · composite 28.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Put your app's user-journey checks into a verify skill so the agent runs them.
- **[One user reports agy performance drops badly after compaction](https://x.com/realWeZZard/status/2132690060617318468)** · composite 28.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Unverified anecdote: if you rely on compaction for long sessions, measure quality before and after it yourself.
- **[Blog post reads Anthropic's releases as a push for verified AI oversight](https://danclark.org/blog/anthropic-verified-ai-guardrails)** · composite 27.25 · _flagged needs_review (low confidence / novelty / relevance)_
  FlashProve-style proofs can show which model ran and that checks ran, not that the model is aligned; treat the oversight plan as the author's inference.
- **[Latent Space and alphaXiv pick top 2026 papers ahead of NeurIPS](https://latent.space/p/neurips_2026_preview_alphaxiv_s_top_100_papers_of_2026/)** · composite 26.77 · _flagged needs_review (low confidence / novelty / relevance)_
  A reading list, not a finding; skim the agents section if you track long-input handling.
- **[Ask HN thread debates how individuals can help improve open models](https://news.ycombinator.com/item?id=50960937)** · composite 25.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Individuals have few levers on open models beyond small fine-tunes, environments and data; claims in the thread are anecdotes.
- **[Geoffrey Huntley chains 9,502 programming languages into one quine relay](https://ghuntley.com/quine/)** · composite 25.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Give agents a sandbox and exact pass/fail feedback; the loop matters more than the language.
- **[Clipy releases an open-source screen recorder that hands recordings to coding agents](https://github.com/clipy-recorder/clipy)** · composite 25.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A convenient screen-to-agent handoff, but check local versus hosted mode and vet the plugin before installing it.
- **[Poteto praises Ibelick's extract-taste skill for recreating visual design](https://x.com/poteto/status/2129499522242146793)** · composite 25.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A new design skill exists; try it if you generate UI with agents, but there is no evidence yet.
- **[Apify's CEO discusses how agents pay for tools on a scraper marketplace](https://latent.space/p/apify/)** · composite 24.84 · _failed independent verification — Lesson 4 says the billing system was 'scaled by agents'; the source only lists a chapter about a three-digit invoice number capping 1,000 invoices a day, with no link to agents._
  Agent-paid tool marketplaces raise open questions on spend limits and billing, but this page gives only chapter titles, not the answers.
- **[GitHub recaps its most-read 2026 posts on coding agents, memory and Git](https://blog.github.com/ai-and-ml/generative-ai/coding-agents-automation-and-git-under-the-hood-top-blog-posts-of-2026/)** · composite 24.55 · _flagged needs_review (low confidence / novelty / relevance)_
  A roundup of earlier GitHub posts. Read the linked original posts rather than this recap.
- **[Flint benchmark shows frontier models now beat humans at embodied puzzles](https://arxiv.org/abs/2612.29393)** · composite 24.49 · _flagged needs_review (low confidence / novelty / relevance)_
  One embodied puzzle benchmark went from 25.6% to 98.1% best-model success in six months; off-thesis for harness builders beyond a reminder to retire saturated evals.
- **[Hacker News thread debates whether developers can stop reading AI-written code](https://news.ycombinator.com/item?id=51063238)** · composite 24.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Opinion only: if you skip code review, you need tests, interfaces and acceptance criteria that you can actually reason about.
- **[Thoughtworks retreat notes pair cheap computational tools with LLM agents](https://martinfowler.com/fragments/2026-12-15.html)** · composite 24.12 · _failed independent verification — Verifier found the original title and summary overstated a retreat observation as 'agents work best' and made guardrails the sole cause of the ten-second delay. Reworded to match the post; not re-verified. Verifier novelty was 15._
  Try cheap computational steps before the LLM and have agents return the source of what they find; the post's evidence is anecdotal.
- **[Neel Nanda says a future, worse AI incident could trigger backlash regulation](https://x.com/NeelNanda5/status/2134317755100803489)** · composite 24.1 · _flagged needs_review (low confidence / novelty / relevance)_
  A safety researcher expects a serious AI incident could provoke fast, blunt regulation; this is opinion, not new evidence.
- **[ICML paper gives probabilistic robustness certificates for randomly trained image classifiers](http://arxiv.org/abs/2612.04159v1)** · composite 23.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Interesting formal-methods work on image-classifier robustness, but off-topic for agent and harness builders.
- **[Kanti releases a 254 KB open-source speech model for microcontrollers](https://kantiai.com/)** · composite 23.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for security readers; useful only if you need on-device speech on tiny hardware.
- **[Practitioner complains guardrail classifiers block previously working requests](https://x.com/Dinosn/status/2130243833082560959)** · composite 23.2 · _flagged needs_review (low confidence / novelty / relevance)_
  Expect provider-side classifier behavior to change without notice, and build retries, fallbacks and logging around refusals.
- **[SOP.md proposes plain-text workflow contracts for multi-step agents](https://github.com/hooosberg/SOP.md)** · composite 23.17 · _flagged needs_review (low confidence / novelty / relevance)_
  Put human sign-off gates and cross-session state in versioned files, and enforce them with hooks or CI, not prompt text.
- **[Pedramamini says staying model- and harness-agnostic is best because both keep changing](https://x.com/pedramamini/status/2138008437455761720)** · composite 22.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Avoid locking your workflow to one model or harness; keep an orchestration layer that lets you swap them.
- **[Theo says coding agents stalled at 30% of a targeted T3 Code speedup](https://www.youtube.com/watch?v=y5oHwVreTn8)** · composite 22.79 · _flagged needs_review (low confidence / novelty / relevance)_
  Agents may stop at a partial result on large cleanups; the video's method is unverified from this capture.
- **[Claude blog promotes a sponsored IDC study of Claude Code time savings](https://claude.com/resources/articles/understanding-the-business-value-of-claude-code)** · composite 22.45 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat vendor-sponsored time-saving figures from four interviewed firms as a prompt to measure your own numbers, not as evidence.
- **[TileStream cuts visual tokens 2.5-3.5x for offline and streaming video](https://arxiv.org/abs/2612.24502)** · composite 22.42 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis video ML paper; the only general idea is spending input tokens where the content is least predictable.
- **[Vercel adds Moonshot's Kimi K3.2 Flash model to AI Gateway](https://vercel.com/changelog/kimi-k3-2-flash-now-available-on-ai-gateway)** · composite 22.15 · _flagged needs_review (low confidence / novelty / relevance)_
  The cheaper Flash tier is a candidate for high-volume agent steps, but the post publishes no numbers, so test it on your own tasks first.
- **[Theo video argues agents now merit prompts that feel impossible](https://www.youtube.com/watch?v=DkNUoPbqdQ4)** · composite 22.12 · _flagged needs_review (low confidence / novelty / relevance)_
  An opinion about ambitious prompting with no captured evidence.
- **[Superlinear collects 13 engineering terms for prompting coding agents](https://x.com/superlinear_fm/status/2130722441203012027)** · composite 22.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Naming the pattern you want in a prompt may steer an agent better than describing it loosely; the evidence here is anecdotal.
- **[Theo reports Antigravity passed Codex in T3 Code message share](https://x.com/theo/status/2130261204883165336)** · composite 22.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Users of a multi-harness front end switch backends quickly when one feels better, so harness choice is not sticky.
- **[@realWeZZard says reviewing agent-written code is how you build evals](https://x.com/realWeZZard/status/2129810698972914110)** · composite 21.6 · _flagged needs_review (low confidence / novelty / relevance)_
  Reading agent output by hand can be an input to eval design, not just a safety check.
- **[NVIDIA shows how to evaluate autonomous driving policies with Halos SAFE](https://developer.nvidia.com/blog/how-to-evaluate-autonomous-vehicle-behavior-and-safety-performance-with-nvidia-halos-safe/)** · composite 21.48 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for AI security and agent building; the reusable idea is pairing stress tests with a model critic that triages for human review.
- **[Simon Willison says coding agents have lowered his tolerance for technical debt](https://simonwillison.net/2026/Dec/27/hn-51072289/)** · composite 21.37 · _flagged needs_review (low confidence / novelty / relevance)_
  If agent refactors are cheap to run but still need review, pay down small debt immediately and spend the saved effort on diff review.
- **[Ask HN thread asks why AI coding hasn't visibly improved shipped products](https://news.ycombinator.com/item?id=50993690)** · composite 21.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Anecdotal debate with no measurements; measure harness gains on your own repeated-trial evals rather than inferring from public product change.
- **[@realWeZZard says Gemini's task mode is modeled on Manus](https://x.com/realWeZZard/status/2129201024225440179)** · composite 21.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Consumer assistants are shipping remote-browser agent modes, but this post is anecdote only.
- **[Daniel Miessler says software factories should add consistency without removing creativity](https://x.com/DanielMiessler/status/2130455251295912369)** · composite 21.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a software factory as a way to get repeatable agent output, but check that its structure does not block exploratory work.
- **[Developer praises T3 Code's small usability details over Claude Code and Codex](https://x.com/aloukissas/status/2137357976642150866)** · composite 20.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Anecdotal praise for harness polish; no concrete detail to copy.
- **[Theo releases T3OS, an operating system for Claude and Codex](https://www.youtube.com/watch?v=5pQO2pXevQs)** · composite 20.66 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat T3OS as an experiment the author says not to run on a machine you use, and wait for written details before judging it.
- **[scree5909 publishes a 12-skill agent kit for REST API design](https://github.com/scree5909/openapi-rest-design-kit)** · composite 20.54 · _flagged needs_review (low confidence / novelty / relevance)_
  List a skill pack's folders and compare them with its stated purpose before installing; a repository name and star count do not show what its skills do.
- **[Simon Willison's November sponsors newsletter lists coding-agent sandboxing among topics](https://simonwillison.net/2026/Dec/4/november/)** · composite 20.29 · _flagged needs_review (low confidence / novelty / relevance)_
  Only a table of contents is public; read his open posts on the same topics for substance.
- **[Theo livestreams controlling a Mac by voice with OpenAI's Skydive](https://www.youtube.com/watch?v=UJMrCTgJi0I)** · composite 20.21 · _flagged needs_review (low confidence / novelty / relevance)_
  A sponsored demo with no captured detail; wait for primary OpenAI documentation before drawing conclusions about voice-driven computer control.
- **[ARM-FAT proposes a new adversarial training method for federated learning](https://arxiv.org/abs/2612.51060)** · composite 19.96 · _flagged needs_review (low confidence / novelty / relevance)_
  Niche image-classifier robustness work. It matters only if you run federated training on vision models.
- **[Micah Carroll says user prompts explain little of AI wedding agent behavior](https://x.com/MicahCarroll/status/2137092567556665796)** · composite 19.9 · _flagged needs_review (low confidence / novelty / relevance)_
  When an agent misbehaves, separate what the operator prompted from what the agent did on its own before assigning blame.
- **[OpenAI says physicists used GPT-Ada on two long-standing physics problems](https://openai.com/index/gpt-ada-physics)** · composite 19.84 · _failed independent verification — Verifier found two lessons overstate who led the work (the source says the model also put the method into practice); held for review._
  A vendor claim of model-assisted physics progress; useful as a capability signal, with no direct bearing on harness or security work.
- **[Nathan Lambert says xAI's unreleased Grok 5 Preview trails on benchmarks](https://x.com/natolambert/status/2138749925655515338)** · composite 19.6 · _flagged needs_review (low confidence / novelty / relevance)_
  Do not pick a model from a preview benchmark rank; test it on your own tasks once it ships.
- **[Hacker News thread debates Anthropic's new refusals on AI-related work in Claude](https://news.ycombinator.com/item?id=51010557)** · composite 19.45 · _flagged needs_review (low confidence / novelty / relevance)_
  This is anecdotal only: design harnesses to fail over and monitor refusal and quality per workflow, since a provider's safety layer can change behavior without notice.
- **[@tunguz claims scaling has not slowed and labs hold stronger models](https://x.com/tunguz/status/2129242297300910126)** · composite 19.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Anthropic publishing its pretraining loss is the real news here; the poster's scaling claims are unsupported opinion.
- **[Study separates shot precision from mask coverage in quantum neural network attacks](http://arxiv.org/abs/2612.04756v1)** · composite 19.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Quantum ML robustness papers show weak attacks can reflect too little sampling coverage, so report coverage and precision before claiming a model is robust; low relevance to…
- **[DnA speeds up video editing models by caching redundant source-video features](https://arxiv.org/abs/2612.06310)** · composite 18.74 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis computer vision efficiency paper; treat the 10x FLOPs claim as the authors' own, from the abstract only.
- **[Apple's HyperTransport predicts activation-steering interventions for text-to-image models in one forward pass](https://machinelearning.apple.com/research/hypertransport-amortized-conditioning)** · composite 18.61 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for agent builders and defenders; keep for the record as an example of amortized activation steering.
- **[Theo says Astra 6.3 reshuffled his December 2026 model tier list](https://www.youtube.com/watch?v=B8VvqTBBnYE)** · composite 18.55 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as an opinion pointer only: no rankings are in the captured text, so compare models on your own evals.
- **[Theo posts a video on when to use coding-agent swarms](https://www.youtube.com/watch?v=XR8DKGE-fMM)** · composite 18.5 · _flagged needs_review (low confidence / novelty / relevance)_
  The source is thin: no transcript was captured. Treat this as a sign that swarms are trending, not as guidance.
- **[Theo's sponsored video previews Anthropic's Claude Opus 5.6 from early access](https://www.youtube.com/watch?v=ezKv7ToxU60)** · composite 18.41 · _flagged needs_review (low confidence / novelty / relevance)_
  Marketing-adjacent release coverage with no captured evidence; read Anthropic's own release notes and rerun your harness evals before acting.
- **[Theo video questions SSH's place now that agents write most code](https://www.youtube.com/watch?v=iG5mGnMM0zc)** · composite 18.34 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing to act on until the video's argument is read; the description only poses a question.
- **[Theo describes an agent skill that helps developers re-enter the loop](https://www.youtube.com/watch?v=oOSVfJ3PUIs)** · composite 17.73 · _flagged needs_review (low confidence / novelty / relevance)_
  Thin source: the idea is a catch-up skill for juggling many agent threads, but the mechanics are unverified.
- **[Theo says GPT 6.2 models over-engineer coding tasks severely](https://www.youtube.com/watch?v=z2m8RI1upl4)** · composite 17.44 · _ungrounded excerpt — only 0% of quotes verified against the source_
  Treat this as an unverified opinion that some newer models over-build solutions; check your own tasks before acting.
- **[Theo's video covers Google opening Gemini subscriptions to third-party coding tools](https://www.youtube.com/watch?v=2cVnzx6ztJo)** · composite 17.44 · _flagged needs_review (low confidence / novelty / relevance)_
  Low-signal source: only a video description was captured, so check Google's own announcement for the actual eligibility terms.
- **[NIST report assesses wind damage to Florida homes from Hurricane Ian](https://www.nist.gov/news-events/news/2026/12/nist-report-assesses-wind-damage-hurricane-ians-landfall-florida)** · composite 16.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic for this knowledge base; skip unless you work on building codes or disaster engineering.
- **[Theo lists what he dislikes about his own T3 Code agent app](https://www.youtube.com/watch?v=8m89zd891xo)** · composite 16.41 · _flagged needs_review (low confidence / novelty / relevance)_
  The source is thin: a product-opinion video with no transcript. Nothing here transfers to a harness builder.
- **[PJaccetturo shares a Claude and Higgsfield MCP workflow for making anime](https://x.com/PJaccetturo/status/2133359786666377623)** · composite 16.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Creative-video promo post; nothing here for security or harness work beyond naming an MCP server in a media pipeline.
- **[X user promotes a robotics learning site built with Opus 5.6](https://x.com/0xMovez/status/2129628888464851003)** · composite 16.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Marketing; no usable finding.
- **[Simon Willison demos Fly Sprites as a code sandbox for Datasette Agent](https://simonwillison.net/2026/Dec/15/fly-sprites-datasette-agent/)** · composite 16.26 · _flagged needs_review (low confidence / novelty / relevance)_
  Put agent-run code behind a swappable sandbox backend, though this post only previews that design and gives no isolation details.
- **[Ask HN developer says AI-driven pace left them burned out](https://news.ycombinator.com/item?id=50808749)** · composite 16.15 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a personal-wellbeing thread, not research; low value for harness builders beyond a signal of agent-era workload fatigue.
- **[@tunguz argues a 10% model gain is large at the frontier](https://x.com/tunguz/status/2129687612701253817)** · composite 15.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Small-looking capability gains can matter at the frontier, but the post offers no evidence beyond assertion.
- **[Simon Willison shows how he builds and releases Datasette plugins](https://simonwillison.net/2026/Dec/25/building-datasette-plugins/)** · composite 15.64 · _flagged needs_review (low confidence / novelty / relevance)_
  Skip unless you publish Datasette plugins; the saved text has no content beyond the title.
- **[X post promotes Gemini-directed video workflow with Seedance 2.5](https://x.com/0xMovez/status/2128609469064229347)** · composite 15.4 · _flagged needs_review (low confidence / novelty / relevance)_
  Promotional post; nothing to act on.
- **[Theo video criticizes Anthropic's recent behavior, transcript not captured](https://www.youtube.com/watch?v=1O_OzyG6AuQ)** · composite 15.34 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing to act on; the description gives no facts.
- **[Theo's video praises OpenAI's GPT 6.3 release as a comeback](https://www.youtube.com/watch?v=yvVo3eq0UKE)** · composite 15.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Opinion video with no verifiable technical content; wait for benchmarks or primary sources before changing model choice.
- **[@Tao100086 says one pelican drawing used 30 percent of a usage limit](https://x.com/Tao100086/status/2131507973969289453)** · composite 15.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Anecdotal usage-quota figure for one informal test; no method, model details or reproducible numbers.
- **[Anthropic News Product index page lists 41 product announcements](https://www.anthropic.com/news/product)** · composite 14.94 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page with no analysis; the only signal is that Agent Skills is moving to a neutral foundation with broad cross-vendor adoption.
- **[Theo says Gemini 4 Neon improved his T3 Code work](https://www.youtube.com/watch?v=fpjDwg-1ATA)** · composite 14.94 · _failed independent verification — Lessons 2 and 3 and the summary attribute the checking advice and the silent-failure report to two different commenters; both come from the same comment (@suJayhh)._
  Anecdotal praise for one model; verify it on your own tasks before changing anything.
- **[ESA releases Gaia DR4, a catalog of 2.8 billion stars and objects](https://www.esa.int/articles/about-us/directorates/science/gaia/gaia-unveils-two-billion-star-map-of-our-galaxy-and-beyond)** · composite 14.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic for this site; kept only so the candidate is accounted for.
- **[Simon Willison shows datasette.io and its Advent calendar run on Datasette](https://simonwillison.net/2026/Dec/19/datasette-io/)** · composite 14.53 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing here is actionable: the captured source is a link post to a video with no technical content.
- **[Simon Willison has Claude Opus 5.6 build an animated pelican carol scene](https://simonwillison.net/2026/Dec/25/pelican-brass-band/)** · composite 14.21 · _flagged needs_review (low confidence / novelty / relevance)_
  A holiday demo; there is nothing to act on.
- **[Practitioner argues model usage tips should not be judged by token spend](https://x.com/realWeZZard/status/2138498871865360802)** · composite 14.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Only a fragment of the post survives, so there is nothing to act on beyond noting the debate over whether token usage should accompany model tips.
- **[Anthropic's Security news page is an index of earlier posts](https://www.anthropic.com/news/security)** · composite 13.95 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing new here; read the linked posts on their own dates.
- **[An X post shares an electronics list quoted from another user](https://x.com/i2cjak/status/2133463495798632755)** · composite 13.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing actionable; the post carries no usable content.
- **[Theo's video shares ways to spend Claude's temporary 2x usage window](https://www.youtube.com/watch?v=vndWIXZtD1A)** · composite 13.87 · _flagged needs_review (low confidence / novelty / relevance)_
  Thin, sponsored, summary-only item about a temporary usage promotion; hold for review before relying on it.
- **[Anthropic's partnerships index lists business deals and holds no new security news](https://www.anthropic.com/news/partnerships)** · composite 13.32 · _flagged needs_review (low confidence / novelty / relevance)_
  A listing page of business announcements, with nothing for a security engineer or agent builder to act on.
- **[Anthropic's Policy news page is an index of policy announcements](https://www.anthropic.com/news/policy)** · composite 13.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as a pointer to follow individual posts, such as the independent-evaluator update, not as a finding.
- **[Hacker News thread debates whether AI executives mean their danger warnings](https://news.ycombinator.com/item?id=50822944)** · composite 12.75 · _flagged needs_review (low confidence / novelty / relevance)_
  This is sentiment, not evidence; it shows the public debate but adds no technical finding.
- **[PhysBarrier-WM paper proposes a GPU safety shield for contact-rich robot manipulation](https://arxiv.org/abs/2612.41052)** · composite 12.62 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis robotics control paper; no use for an agent or harness builder.
- **[Anthropic's Models index shows Claude Haiku 5.5 as the newest release](https://www.anthropic.com/news/models)** · composite 12.31 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page picked up by the sitemap harvester; the releases it lists were covered when announced.
- **[Anthropic's Features index lists three stories, newest from September](https://www.anthropic.com/news/features)** · composite 11.71 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page picked up by the sitemap harvester; no finding.

---

<sub>Generated by scripts/generate_review.py on 2027-01-02. 311 item(s) awaiting review.</sub>
