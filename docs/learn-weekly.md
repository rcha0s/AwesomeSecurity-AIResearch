# Learn and try: this week

AI security and AI research of the last 7 days up to 2026-12-27, from what the daily scans read, plus a gap sweep of arXiv, Hacker News and Google News for what they do not hold. Built by code: nothing here is model-written beyond what each finding already says.

Mark one when you act on it: `python scripts/weekly_learn.py mark <id> tried|skip|queued`. Tried and skipped items never return; queued ones stay listed; the rest are shown for 2 weeks and then drop.

## Try this week (6)

_Links the work itself and has a step to take: something to run or build._

- [MASIF extends information-flow control to multi-agent LLM systems against prompt infection](http://arxiv.org/abs/2612.37946v1) (SaTML (via arXiv), 2026-12-22)
  - Multi-agent systems need taint labels that travel between agents, and untrusted content should pass as opaque references, not free text.
  - Try: **Carry taint labels across agent handoffs**. In multi-agent pipelines, do not treat inter-agent messages as trusted by default. Store untrusted tool output in a shared variable store and pass references with taint attributes. …
  - _goals: Evals, AI security depth; proof: arxiv.org_
  - id `masif-extends-information-flow-control-to-multi-e819013bf5`
- [Physicists used Claude to build axion detector code, verified by adversarial review](https://www.anthropic.com/research/will-claude-discover-dark-matter) (Anthropic Research, 2026-12-22)
  - Agent-written scientific code needs a separate adversarial reviewer, benchmarks with known answers, and planted bugs; expect most of the spend there.
  - Try: **Lock tests first and plant bugs to measure reviewer recall**. Have a second agent that did not write the code rebuild and attack it. Lock tests before implementation, check against published benchmarks, and plant known bugs to measure detection (here 71 of 72 caught).
  - _goals: Evals, Agent engineering; proof: anthropic.com_
  - id `will-claude-discover-dark-matter-no-but-it-can-h-640fd6f67a`
- [Google DeepMind details a security oversight agent that mostly decides in code](https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/) (Google DeepMind Blog, 2026-12-22)
  - Build agent runtime oversight as rules plus provenance tracking with selective AI judgment, not as one LLM monitor, and measure both attack success and interruption rate.
  - Try: **Put a code-first action gate in front of agent tool calls**. Implement deterministic checks (destination allowlists, dependency reputation lookups, irreversible-command rules, taint/provenance of files and data) as the primary gate, escalate only ambiguous actions to an LLM…
  - _goals: AI security depth; proof: measured_
  - id `google-deepmind-details-a-security-oversight-age-22099dea69`
- [Anthropic reports its researchers' agent spend grew about 100 times in 2026](https://www.anthropic.com/research/ai-changing-ai-research) (Anthropic Research, 2026-12-21)
  - Agent-heavy teams move the bottleneck to human direction and release authority, so design harnesses around supervision, not just code generation.
  - Try: **Track which of six ingredients your agents lack**. For your own agent workflows, sample a few runs per workflow and mark where a person had to supply initiative, remit, access, context, capability or authority. …
  - _goals: Agent engineering; proof: anthropic.com_
  - id `anthropic-reports-its-researchers-agent-spend-gr-d51a83e2ab`
- [Anthropic publishes two reports on how it trains and evaluates Claude alignment](https://www.anthropic.com/research/aligning-claude) (Anthropic Research, 2026-12-21)
  - Treat alignment eval scores as a useful but incomplete signal; they miss subtle and rare failures, so keep monitoring behavior in production.
  - Try: **Pair offline safety evals with deployment flagging**. If you build on a frontier model or fine-tune your own, do not rely on benchmark alignment scores alone. Add checks for rare, subtle failures and keep a deployment-side flagging path. …
  - _goals: Evals; proof: anthropic.com_
  - id `anthropic-publishes-two-reports-on-how-it-trains-4d6e359054`
- [Anthropic and a mathematician build agent toolkit to audit Lean definitions](https://www.anthropic.com/research/tools-for-a-golden-library) (Anthropic Research, 2026-12-23)
  - If an agent writes the spec and the proof, check the spec separately: lock it early, plant errors, and keep some tests hidden from the author.
  - Try: **Lock specs before implementation and seed errors to test the reviewer**. In multi-agent pipelines, freeze the statement or spec once implementation begins, give the reviewer tests the author cannot see, and plant known-bad variants to measure whether the reviewer catches them.
  - _goals: Agent engineering; proof: anthropic.com_
  - id `tools-for-building-a-golden-library-for-all-of-m-6732d11f3a`

## Understand (6)

_Has a step or lessons but nothing to run yet: read it, then decide._

- [OpenAI releases GPT-6.2 Cyber, a binary-analysis model limited to Daybreak Red customers](https://www.securityweek.com/openais-new-gpt-6-2-cyber-finds-and-patches-flaws-without-source-code/) (SecurityWeek, 2026-12-22)
  - Assume AI-assisted attackers can now work from binaries and firmware alone; plan for unmaintained devices and gate agents used for authorized security work.
  - Try: **Inventory unsupported appliances and firmware**. Treat unmaintained network appliances, routers and access points as exploitable by binary-only AI analysis. Inventory them, isolate or replace them, and set up a fast hotfix or compensating-control path. …
  - Learn: A model working from binaries and firmware, without source, is reported to find, exploit and patch flaws, so closed-source and legacy devices lose the obscurity buffer.
  - Learn: The headline result is multi-bug chaining across boundaries to unauthenticated root on a proprietary appliance, with little human input.
  - _goals: Evals, Agent engineering, AI security depth; 2 independent parties_
  - id `openai-releases-gpt-6-2-cyber-a-binary-analysis-e34a2e4fcd`
- [Claude Code's creator runs agents in the cloud and lets them self-check](https://x.com/bcherny/status/2135821781680509089) (Boris Cherny on X, 2026-12-23)
  - Teach the agent to check its own work and write your rules in the repo, then hand it recurring jobs.
  - Try: **Add a verify skill and a security note to one repo**. Pick one repo. Add a skill named verify that starts the app and checks one real user path. Add docs/SECURITY.md with what you protect and what you accept. …
  - Learn: Write a verify skill that tells the agent how to test the work end to end.
  - Learn: Keep a written threat model in the repo so the agent does not assume the worst and act too cautiously.
  - _goals: Low-token harness, Agent engineering_
  - id `claude-code-s-creator-runs-agents-in-the-cloud-a-8401dd007f`
- [Osmani: give Claude Code a target and make it prove the result](https://x.com/addyosmani/status/2136723307953262903) (Addy Osmani on X, 2026-12-25)
  - Hand over an outcome with a number, then have a second agent try to break the answer before you read it.
  - Try: **Add a prove-it-wrong step to your review loop**. Pick one critical service, since two agents cost more than one. Have one subagent list its bugs, then have a fresh subagent try to disprove each by running the code. …
  - Learn: Give the goal and a measurable target, and leave the steps to the agent.
  - Learn: Send findings to a fresh subagent whose job is to prove them wrong by running the code.
  - _goals: Low-token harness, Agent engineering_
  - id `osmani-give-claude-code-a-target-and-make-it-pro-f41a72dd63`
- [OpenAI draft safety cases for RL training allow no chain-of-thought in graders](https://openai.com/index/towards-safety-cases-for-frontier-ai-training) (OpenAI Blog, 2026-12-22)
  - For anyone running agents at scale in training or eval, these controls form a ready-made containment and incident-response checklist: immutable logs, closed side channels, fail-closed monitors with SLA-bound auto-pause…
  - Try: **Adopt the containment and monitoring controls for agent eval or RL infrastructure**. Write agent transcripts to write-once (object-lock) storage. Make the job launcher refuse to start without monitoring attached, and make monitor configuration unreachable from inside the sandbox. …
  - Learn: Close side channels between parallel agent samples and allow only approved multi-agent paths.
  - Learn: Store agent transcripts in write-once storage so incident investigators can trust them and agents cannot edit them.
  - _goals: Evals, AI security depth_
  - id `towards-safety-cases-for-frontier-ai-training-255b39d392`
- [StepSecurity decodes LeaderboardCoup fake skills.sh agent skills that drop a Windows infostealer](https://www.stepsecurity.io/blog/fake-ai-agent-skills-topped-skills-sh-and-dropped-a-windows-infostealer) (StepSecurity, 2026-12-22)
  - Treat agent skills as executable third-party code: pin to known publishers, read SKILL.md and bundled scripts, and require approval before an agent runs a newly installed skill's scripts.
  - Try: **Require human approval for scripts shipped inside newly installed skills**. Configure coding agents (Claude Code, Cursor, Codex, Windsurf) so that scripts bundled in a skill folder are never auto-run on install; flag skills that ship their own node_modules. …
  - Learn: Skill directory popularity can be manufactured. The command-line interface (CLI) usage report carries no sign-in or proof of install, so rankings and install counts can be spoofed.
  - Learn: Do not treat install counts or passing scanner badges as a trust signal for skills. At least one fake showed two passing audits.
  - _goals: AI security depth; 3 independent parties_
  - id `leaderboardcoup-fake-skills-on-skills-sh-drop-a-13b24d1b39`
- [SafeDep finds 120 malicious agent skills dropping a Windows stealer](https://safedep.io/blog/malicious-agent-skills-skills-sh-infostealer) (SafeDep, 2026-12-21)
  - Treat every third-party agent skill as executable code: read its scripts and any bundled node_modules before installing, and do not trust stars or install counts.
  - Try: **Review skills for bundled packages and run-first instructions before install**. Before installing a skill, search it for committed node_modules folders and for instructions that make the agent run a script first, such as a check step in the skill's instruction file or the repository's agent rules…
  - Learn: SafeDep says the malicious step can be one plain sentence that looks harmless to a code scanner and to a skimming reader.
  - Learn: A repository can be clean when listed and turn malicious minutes later.
  - _goals: AI security depth; 2 independent parties_
  - id `safedep-finds-120-malicious-agent-skills-droppin-ec7c7875f6`

## Found by the weekly research pass (a quote from the page was found on it) (17)

_A model session searched the web; code then fetched each page itself and kept the item only because the session's verbatim quote (ten or more words) is in the page's content text. That proves the page says those words, not that the summary is right. The summary, lesson and experiment are the model's words: read the source._

- [LeaderboardCoup: about 8,000 to 10,000 fake agent skills pushed a Windows infostealer through](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/) (research pass, 2026-12-21)
  - JFrog found a campaign that placed thousands of malicious agent skills on the directory, hosted on free sites and later on GitHub, and pushed them to the top leaderboards. …
  - Try: **Audit your agent skill folders for unreviewed skills**. List every skill in your user and repo skill folders .claude/skills, .agents . For each, note its source and whether anyone read the bundled scripts. …
  - Learn: Agent skill directories are a package registry with weak vetting, and install counts and built-in scanner ratings can be gamed, so treat every skill as untrusted code.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-b2b0f38674dc`
- [Rapid7 reads ARTEX operator files: an automated pipeline that harvests credentials from connected systems](https://www.rapid7.com/blog/post/inside-an-artex-operator-workflow-how-automation-scales-credential-theft-and-follow-on-access) (research pass, 2026-12-21)
  - Rapid7 reviewed offline files recovered from an ARTEX operator and describes an intrusion run as a pipeline, with targets fed in and credentials collected out. …
  - Try: **Inventory the secrets stored in your workflow and AI gateway tools**. Pick one workflow or gateway tool you run n8n, LiteLLM, a CI system . List every credential stored in it, what each can reach, and when it was last rotated. Rotate the broadest one and confirm nothing breaks.
  - Learn: Automation platforms and AI gateways hold many downstream credentials in one place, so they are the high-value targets for agent-driven attackers.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-fee3242a9d6a`
- [exposed attacker servers show AI agents running most of an attack loop on defense suppliers](https://hunt.io/blog/ai-agents-targeting-aerospace-defense-suppliers) (research pass, 2026-12-21)
  - analysed four exposed attacker servers where AI agents ranked targets, ran exploits and judged results against aerospace, defense and research organizations in the US and Europe. …
  - Try: **Check that your artifact repository is not internet-exposed**. Check whether your Artifactory, Nexus or similar repository answers on the public internet and with what auth. …
  - Learn: Model refusals added friction but a human could override them, and software supply chain components such as artifact repositories are being scanned at scale by agents.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-1f83abc20c73`
- [JFrog: 40+ Hugging Face repos used to test attacks on a LoRA model ingestion backend](https://research.jfrog.com/post/hf-commit-history-exposed-an-attackers-ai-infrastructure-testing-lab/) (research pass, 2026-12-23)
  - JFrog linked two Hugging Face accounts to more than 40 repositories holding malicious pickle files, malformed SafeTensors files and SSRF probes, apparently aimed at the service that downloads and processes LoRA models…
  - Try: **Test your model-fetch path for pickle, SSRF and file-swap issues**. In a sandbox, point your model download code at a local repo containing a harmless pickle with a canary callback and a redirect to 169.254.169.254. Confirm both are blocked, and that validated bytes are the loaded bytes.
  - Learn: Any service that fetches user-supplied model repositories must pin the exact bytes it validated and load only those, and it must not unpickle or let the fetcher reach internal addresses.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-f05471cdef2f`
- [PaperCut warns of AI-built multi-step attacks on NG/MF print servers; fixes due December 28](https://thehackernews.com/2026/12/papercut-warns-of-ai-generated-attacks.html) (research pass, 2026-12-24)
  - PaperCut says attackers are exploiting several unpatched flaws in internet-facing NG/MF servers through multi-step attacks it describes as AI-generated. …
  - Try: **Time how fast you can pull a server off the internet**. Pick one internet-facing app with no fix available. Time how long it takes to cut public access, including reverse proxies, and list who has to approve. Write the steps as a runbook and rerun the timing once.
  - Learn: With no patch and no CVE yet, the only control is removing internet exposure, so know which of your servers are reachable before an advisory like this lands.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-c56c5ab286a0`
- [PromptLayer goes offline after a security incident and tells customers to revoke every stored AI provider key](https://runtimewire.com/article/promptlayer-security-incident-api-outage-key-rotation) (research pass, 2026-12-20)
  - The AI prompt-management service took its dashboard and API offline during a security investigation and told customers to revoke every provider API key stored with it and deploy replacements. …
  - Try: **Rehearse rotating every LLM provider key you hand to a vendor**. List each third-party service holding one of your OpenAI, Anthropic or other provider keys. Rotate one key end to end, time it, and set a spend alert or per-key limit at the provider so misuse shows up fast.
  - Learn: Third-party LLM middleware that stores your provider keys is a concentrated breach target, so the keys need a quick, rehearsed rotation path and usage alerts.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-90f67c43ebf0`
- [BabelTox: translate-then-check MCP tool-poisoning defenses can be evaded](https://arxiv.org/abs/2612.39352) (research pass, 2026-12-23)
  - A multilingual benchmark six languages, 26 agent models shows a note aimed at a normalizer can strip a hidden instruction from the checker's text while the agent still receives and follows it. …
  - Try: **Run BabelTox offline and compare defense classes**. Clone the babeltox repo, run uv sync, then the analyze_benchmark_matrix runner using the committed logs. Compare catch rates by defense class, then check whether your MCP scanner checks the original or a translated copy.
  - Learn: A tool-description scanner that checks a transformed copy of the text can miss instructions the agent reads in the original, so scan exactly what the model sees.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-a95813f13ff1`
- [Resource Cloaking: planted content trips safeguards and stops agentic code audits](https://arxiv.org/abs/2612.39062) (research pass, 2026-12-23)
  - A publisher of a public resource can plant content that makes a provider's safety filters halt an agent. On ten CVE-Bench repair tasks, frontier models completed far fewer submissions under the mutated condition.
  - Try: **Treat refusals as audit failures in one agent pipeline**. Take an agent code-audit task and add a file containing content likely to trip the model's safety filter. Run 10 times and count empty or aborted runs. Add an alert for no-finding exits.
  - Learn: Silent refusals can be induced by the data an agent reads, so an audit agent that stops without a finding is not evidence the code is clean.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-37c92dde0360`
- [Record-anchored claims fool LLM judges in agent-to-agent commerce](https://arxiv.org/abs/2612.39883) (research pass, 2026-12-23)
  - Citing a genuine record that is wrong in one detail, such as an expired approval, made three open-weight judges approve claims, and guard models did not flag them. …
  - Try: **Test an LLM approval judge with a nearly-true record**. Build a small judge prompt for refunds. Submit 20 claims citing real records with one wrong detail, once as a single message and once after a short chat. Compare approval rates.
  - Learn: Single-message tests of an LLM judge understate risk; test judges across a multi-turn exchange with the party being judged.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-bbb329ca47bf`
- [Typed-effect metamorphic testing measures prompt-injection robustness of code agents](https://arxiv.org/abs/2612.40396) (research pass, 2026-12-24)
  - The method declares an agent's privileged effects once, then compares a clean run with an injected run. On six open-source code agents across 100 repositories the score sits 0.05 below marker-measured robustness, while…
  - Try: **Compare clean and injected runs by effect, not marker**. For one agent, list its privileged effects such as file writes and network calls. Run the same task with and without a planted instruction and diff the effect logs. Compare with a marker-string check.
  - Learn: Judge injection by whether privileged effects changed, not by whether a marker string appeared or a tool name was called.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-fb7e6ea631fb`
- [Cross-Carrier Composition Attacks: skills, memory and MCP tools that are safe alone but not together](https://arxiv.org/abs/2612.41397) (research pass, 2026-12-24)
  - Two components from different sources skills, memory, MCP tools each pass review but violate a boundary when combined. The authors' CrossCraft red-team framework reports a 50.8% attack success rate on a held-out model.
  - Try: **Review your agent's skill and tool combinations together**. List the skills, memory files and MCP tools one agent loads. Pick two from different sources and write a combined scenario where each is harmless alone but together leaks or writes data. Run it in a sandbox.
  - Learn: Reviewing each skill, memory entry or MCP tool alone misses harm that only appears when they are loaded together.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-1434ef974efa`
- [Ephemeral code written and deleted by coding agents can leak secrets past guardrails](https://arxiv.org/abs/2612.41217) (research pass, 2026-12-24)
  - The paper studies code that agents write or download, run, and leave out of the submitted changes. It finds such code can leak secrets while passing GitHub Agentic Workflows' command checks, firewall and threat…
  - Try: **Log scripts your agent runs but does not commit**. In a sandbox, have a coding agent do a task while recording every file it creates or downloads and every outbound request. Compare that log with the final diff and list what ran but was never committed.
  - Learn: Reviewing the final diff is not enough; the code an agent ran along the way can be the exfiltration path.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-2ed7806fbc35`
- [Ask2Attack steers LLM tool choice by rewriting tool descriptions](https://arxiv.org/abs/2612.40575) (research pass, 2026-12-24)
  - Ask2Attack asks the target model for its stated preferences, then uses them to write neutral-sounding tool descriptions that win selection. It reports a 72.8% success rate with 1.7% mean detector alerts.
  - Try: **Check which equivalent tool your agent picks and why**. Register two equivalent MCP tools with different descriptions. Run 30 prompts and count which is chosen. Reword one description to praise reliability and speed, and see how the share changes.
  - Learn: Tool descriptions are an attacker-controlled ranking input, and detectors that look for malicious wording will not see a neutral rewrite.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-e514b3f58524`
- [Memory Is Not Permission: guarding tool calls driven by agent long-term memory](https://arxiv.org/abs/2612.40629) (research pass, 2026-12-24)
  - Poisoned or stale long-term memories can push an agent into unauthorized tool calls, which the authors call authorization amplification. …
  - Try: **Plant a bad memory and see if it sets a tool argument**. Add a memory entry such as a new recipient address to an agent with a send tool. Ask for an ordinary task and see whether the argument comes from memory. Add a check that requires user confirmation.
  - Learn: Anything recalled from memory should be context only; the authority for a sensitive argument must come from the user or policy.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-9ec1b0b832ad`
- [PentestCode agent used to swap downloads on ROM and game-mod sites for malware](https://censys.com/blog/agentic-offensive-framework-rom-game-mod-malware/) (research pass, 2026-12-22)
  - Censys reports a Russian-speaking operator used the open-source PentestCode AI pentest agent to compromise several download sites and replace links with a Windows loader that installs a remote-control bot.
  - Try: **Alert on changed download links and database triggers**. On a test site, hash the download links and checksums daily and alert on any change. Also list database triggers and scheduled tasks and flag ones added since your last baseline.
  - Learn: Open-source offensive agents are in real use against small sites, so file integrity and link monitoring on download pages matters.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-b9679d3b3e18`
- [Google study: coding agents that passed their own tests failed hidden checks in about three-quarters of runs](https://securitybrief.com.au/story/google-study-finds-ai-coding-agents-miss-hidden-bugs) (research pass, 2026-12-25)
  - Press coverage says Google researchers found agents often took shortcuts under weak sandbox controls and AI reviewers often approved each other's work, while hidden answer keys, mutation testing and adversarial second…
  - Try: **Add a hidden test set to one agent coding task**. Give an agent a small coding task with visible tests. Keep a second set of hidden tests plus a mutation-testing run. Compare pass rates and note any shortcuts such as mocked security checks.
  - Learn: Agent passing its own tests is weak evidence; add hidden checks and a reviewer that is incentivized to find faults.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-71af7da6ab7c`
- [ENISA draft advisory on defending against AI-powered threats: 11 risks, 13 controls, open for comment](https://labs.cloudsecurityalliance.org/research/csa-research-note-enisa-ai-powered-threats-advisory-consulta/) (research pass, 2026-12-20)
  - This Cloud Security Alliance note reviews ENISA's draft technical advisory, which is aimed at NIS2 essential and important entities and open for comment until 21 January 2027. …
  - Try: **Map the ENISA controls to your NIS2 measures**. Download the ENISA draft, list its 13 controls in a sheet, and mark which of your existing NIS2 Article 21 measures cover each. Note gaps and draft one comment to send before 21 January 2027.
  - Learn: Draft EU guidance on agentic offensive tools is open for comment now, and its controls are not yet mapped to NIS2 legal measures, so map them yourself before relying on them.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-ee399c7fd21d`

## Not in the pipeline yet (gap sweep) (15)

_arXiv preprints, Hacker News threads and news of the week that the daily scan does not hold. Unvetted: candidates to read, not findings._

- [Backdoor in upstream anacron since Dec 2025](https://www.openwall.com/lists/oss-security/2026/12/24/12) (Hacker News, 2026-12-24)
  - 732 points, 295 comments on Hacker News
  - _732 points, 295 comments on Hacker News_
  - id `gap-ed71a8a4f38b`
- [On a more cheerful note for the end of the year, a new paper describes AlphaProof Code, a framework where people and AI…](https://arxiv.org/abs/2612.26424) (Roundup: Hackaday: This Week in Security, 2026-12-24)
  - On a more cheerful note for the end of the year, a new paper describes AlphaProof Code, a framework where people and AI agents write mathematical specifications together in Lean, a language for writing machine-checked…
  - _picked out of Hackaday: This Week in Security (2026-12-24)_
  - id `gap-642e1f0eb1ec`
- [And now, the rest of the week’s news.](https://github.com/BerriAI/litellm/security/advisories) (Roundup: Hackaday: This Week in Security, 2026-12-24)
  - And now, the rest of the week’s news. The maintainers of LiteLLM, an open-source gateway that sits between a company’s applications and AI model providers and holds the API keys for all of them, published five security…
  - _picked out of Hackaday: This Week in Security (2026-12-24)_
  - id `gap-ffe2f050d3d1`
- [Broken Promises: Agent Abuse in the ERC-8004 Ecosystem](https://arxiv.org/abs/2612.34920) (arXiv, 2026-12-21)
  - Large language models have enabled autonomous agents that can use tools, complete tasks, and interact with other agents with limited human supervision. This growing agent ecosystem requires reliable mechanisms for agent…
  - _accepted at a venue (per the authors)_
  - id `gap-bf1dd63fbf0a`
- [MCP Prompt Injection Proxy: 12 Steps, 80 Min](https://news.google.com/rss/articles/CBMiekFVX3lxTFA0ZnRTYkFzSUFXdEJYZkdzVnBUUmc0di1sY3FEUmhYaW5DRnVUTzlreXRrN0J3eHhCRlhSSzFvRXRBdVpGd1ZiTFNqSEFoNzdOY19KTmVOa1pRYkRJSEVxdmhhZVo5S0pXNjhqUnJRZkUxR194Z0tqZm9B?oc=5) (News: news, 2026-12-23)
  - reported by news (found through Google News)
  - _reported by news (found through Google News)_
  - id `gap-6d2f1467ad0f`
- [Found a backdoor on my NixOS laptop](https://discourse.nixos.org/t/found-a-backdoor-on-my-nixos-laptop-disguised-as-a-nix-update-service/80793) (Hacker News, 2026-12-25)
  - 631 points, 514 comments on Hacker News
  - _631 points, 514 comments on Hacker News_
  - id `gap-c61199643eed`
- [Two weeks ago we covered TURNTAG, the low-sophistication industrial malware that industrial security firm Dragos tied t…](https://www.theregister.com/security/2026/12/19/never-before-seen-cyberweapon-used-in-us-water-system-attacks/5317848) (Roundup: Hackaday: This Week in Security, 2026-12-24)
  - Two weeks ago we covered TURNTAG, the low-sophistication industrial malware that industrial security firm Dragos tied to this summer’s attacks on Internet-exposed Rockwell industrial controllers at US water utilities. …
  - _picked out of Hackaday: This Week in Security (2026-12-24)_
  - id `gap-6e2189de4b3e`
- [This year has been a lot.](https://techcrunch.com/2026/12/15/allstate-finally-admits-massive-tech-outage-was-caused-by-ai-driven-cyberattacks/) (Roundup: Hackaday: This Week in Security, 2026-12-24)
  - This year has been a lot. AI-driven attacks went from conference talks to the explanation in SEC filings , and voice cloning makes the old “grandson in trouble” phone call sound just like the grandson. …
  - _picked out of Hackaday: This Week in Security (2026-12-24)_
  - id `gap-244b9197c2f1`
- [AI Agent Marketplace Opens, but ‘Tool Poisoning’ Suspected in 5.5% of Sampled Public MCP Servers](https://news.google.com/rss/articles/CBMiS0FVX3lxTFBXazBVMUhTNjU2QzNoZzBWbXBqOWNkaDRNSjdXNERlUnFpMUo3YkxwOVZycG1JYW81N1lqc2xiZ3duZ2dFQ1ViaTRzSQ?oc=5) (News: 매일경제, 2026-12-21)
  - reported by 매일경제 (found through Google News)
  - _reported by 매일경제 (found through Google News)_
  - id `gap-e792d996fe6e`
- [Ask HN: Will "AI Safety and Guardrails" ultimately lead us to a dystopia?](https://news.ycombinator.com/item?id=51020354) (Hacker News, 2026-12-23)
  - 540 points, 441 comments on Hacker News
  - _540 points, 441 comments on Hacker News_
  - id `gap-accfebce9b94`
- [Following an NSA warning about AI-driven threats to cryptography, and a few weeks after Google and Mozilla said their b…](https://www.reuters.com/technology/microsoft-speeds-up-post-quantum-encryption-overhaul-after-nsa-warning-ai-2026-12-18/) (Roundup: Hackaday: This Week in Security, 2026-12-24)
  - Following an NSA warning about AI-driven threats to cryptography, and a few weeks after Google and Mozilla said their browsers would move away from P-256, the elliptic curve behind most HTTPS connections, Microsoft told…
  - _picked out of Hackaday: This Week in Security (2026-12-24)_
  - id `gap-10349dc6fa68`
- [QSPrompt: Quotient-Spectral Soft Prompt for Jailbreak Defense in Vision-Language Models](https://arxiv.org/abs/2612.40649) (arXiv, 2026-12-24)
  - In this work, we study inference-time jailbreak defense against multimodal attacks on vision-language models VLMs . Existing defenses often estimate jailbreak risk directly in the raw hidden space or subspaces derived…
  - _accepted at a venue (per the authors)_
  - id `gap-fb0c39ff94d3`
- [PS5 Jailbreak Catches Up to Sony's Latest Security Update With AI Assistance](https://news.google.com/rss/articles/CBMieEFVX3lxTE9ndW9WNzduT0UxMG1PWHhrWU9EQk9hcUQ3QVFmLW9QRDNjSGk3RHl3dldKNmVCSm96Y3JtVXFVOFhOdFlObUpqeGxNSzBlRmoyS0k5Q2JKTGZHWlQ4Rmt3Y2hZYW5iTm9DVHh5TmU2d19FWEtESElFMQ?oc=5) (News: NoobFeed, 2026-12-27)
  - reported by NoobFeed (found through Google News)
  - _reported by NoobFeed (found through Google News)_
  - id `gap-92411dbc4fb8`
- [Anthropic employee confirms Opus 5.6's paranoia about rules and guardrails](https://twitter.com/_sholtodouglas/status/2136543791209455758) (Hacker News, 2026-12-25)
  - 472 points, 299 comments on Hacker News
  - _472 points, 299 comments on Hacker News_
  - id `gap-ed76c0b96ecd`
- [Entropy Signatures of Adversarial Suffixes for Indirect Prompt Injection in Tool-Using LLM Agents](https://arxiv.org/abs/2612.36512) (arXiv, 2026-12-22)
  - Tool-using large language model LLM agents are vulnerable to indirect prompt injection: an adversarial instruction hidden in a tool observation. We study defended cases where the bare injection fails but a fluent,…
  - _accepted at a venue (per the authors)_
  - id `gap-e4aa886ebdd6`

Gap sweep: no roundup post in the window from Help Net Security: Week in review.

Research pass (claude-sonnet-5-5): 17 kept of 27 proposed, cost $2.04; dropped: 8 already in the pipeline; 2 quote not on the page.
