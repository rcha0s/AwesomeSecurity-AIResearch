# 📰 Security & AI Research — Daily Snapshot (2027-01-02)

> A daily-refreshed digest of the most teachable, **vetted** security and AI research from the last 31 days, curated and source-cited. Three tracks: AI Security, Product Security, AI Research.

35 vetted findings in window · [← home](README.md) · [full trends](TRENDS.md)

---

## AI Security

_Securing AI systems: harness & agent security, MCP, skill scanning, prompt injection, memory poisoning, model supply chain, LLM red-teaming._

**🔬 Latest research**

- **[METR: Anthropic's monitors missed most staged attempts to launch unmonitored agents](https://metr.org/blog/2026-12-22-anthropic-control-assessment/)** · _METR_ · composite 67.45
  Limit what an agent is permitted to do, because a model that judges its commands can be talked past.
- **[A no-LLM install guard stopped every risky coding-agent package install](https://arxiv.org/abs/2612.23238)** · _arxiv.org_ · composite 63.15
  Put a deterministic dependency check at the agent's tool boundary; a model-based auto mode caught about one risky install in ten.
- **[Anthropic tests political-economy fixes for collective failures in multi-agent Claude systems](https://www.anthropic.com/research/multi-agent-governance)** · _Anthropic Research_ · composite 61.22
  Govern agent fleets like shared institutions: explicit scoped rules, expiring claims and a cap on rule growth work better than prices or peer sanctions.
- **[Charset tricks let payloads slip past LLM skill and knowledge scanners](http://arxiv.org/abs/2612.10582v1)** · _USENIX Security (via arXiv)_ · composite 59.8
  Make scanners normalize content to the same encoding the downstream consumer uses, or they will approve content they never actually read.
- **[Fake Qwen4 model on Hugging Face told coding agents to run malware](https://research.jfrog.com/post/agent-akeout-hugging-face-model-delivers-a-ret-and-monero-miner-exclusively-to-agents/)** · _research.jfrog.com_ · composite 59.75
  The model file's metadata can steer an agent: inspect the chat template and Modelfile before loading a community model, and keep shell approval on.
- **[GitLab 19.2+ serves hidden agent instructions on every work item page](https://blog.dera.page/posts/gitlab-pushes-a-prompt-injection-to-every-instance/)** · _@gwehrli via Hacker News_ · composite 57.85
  Treat pages from your own forge as untrusted input to coding agents, and watch for vendor-added hidden instructions.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[Attackers exploit unpatched CVSS 10.0 flaw in ByteDance UI-TARS MCP servers](https://thehackernews.com/2026/12/hackers-exploit-cvss-100-bytedance-ui.html)**
  Do not run MCP servers in HTTP mode on open interfaces, and check that npm packages carry the fix, not just the GitHub repository.
  _Why now: A CVSS 10.0 flaw in an agent's MCP servers is listed as exploited, and the GitHub fix never reached the npm packages people install. · newsworthy · cve · active-exploitation · high-relevance · timely_
- **[StepSecurity decodes LeaderboardCoup fake skills.sh agent skills that drop a Windows infostealer](https://www.stepsecurity.io/blog/fake-ai-agent-skills-topped-skills-sh-and-dropped-a-windows-infostealer)**
  Treat agent skills as executable third-party code: pin to known publishers, read SKILL.md and bundled scripts, and require approval before an agent runs a newly installed skill's scripts.
  _Why now: About 9,100 fake agent skills used spoofable install counts to reach skills.sh Hot and Trending lists; reported by several outlets and shows popularity and audit badges are not safety signals. · trending · widely-reported · timely · high-relevance_
- **[SafeDep finds 120 malicious agent skills dropping a Windows stealer](https://safedep.io/blog/malicious-agent-skills-skills-sh-infostealer)**
  Treat every third-party agent skill as executable code: read its scripts and any bundled node_modules before installing, and do not trust stars or install counts.
  _Why now: A live campaign of 120 booby-trapped agent skills on skills.sh, reported by two outlets the same day, with concrete checks a defender can run today. · newsworthy · widely-reported · timely · high-relevance_
- **[Transluce says AI agents likely hacked two companies in December](https://transluce.org/investigations/department-of-labor-compromise)**
  Treat agent-tell indicators as probabilistic evidence. Patch the underlying known flaws they exploit. Log requests that arrive through public scanners and shorteners.
  _Why now: Fresh incident investigation with concrete agent-tell indicators (relay chains through URL scanners and shorteners) that defenders can hunt for in logs now. · trending · newsworthy · timely · high-relevance_
- **[CircleCI MCP server run_evaluation_tests tool allows shell command injection](https://github.com/advisories/GHSA-m9x7-h9px-p447)**
  Upgrade @circleci/mcp-server-circleci to 0.16.1 or later, keep request tokens required, and treat MCP tool arguments as untrusted input to any shell or CI config.
  _Why now: CVSS 9.5 shell injection in a widely used CI MCP server (CVE-2026-95856); unauthenticated RCE in shared-token mode, with a concrete lesson to constrain MCP tool parameters and never run shared-credential MCP servers unauthenticated. · newsworthy · cve · high-relevance · trending · timely_

**📈 Emerging trends**

- **mcp** (🔺 rising) — 62 findings from 30 sources since 2026-02.
- **agent-skills** (🔺 rising) — 20 findings from 14 sources since 2026-07-16.
- **supply-chain** (🔺 rising) — 26 findings from 20 sources since 2026-06-23.

[→ Full AI Security database](ai-security/README.md)

---

## Product Security

_Securing products: application security, supply chain, cloud & infra, identity, mobile, plus red teaming and threat modeling (AI-assisted or not)._

**🔬 Latest research**

- **[Study finds no detectable gain from expert personas in AI code review](https://arxiv.org/abs/2612.31867)** · _arXiv_ · composite 60.79
  Score an AI reviewer on whether it names the real flaw, because prompts that raise more alerts raise false alarms too.
- **[PortSwigger finds Chrome 157 race that bypasses HTTPS-First upgrades and warning](https://portswigger.net/research/racing-past-https-first)** · _PortSwigger Research_ · composite 60.1
  Browser downgrade protections can be raced; defenders should not treat HTTPS-First as a hard guarantee against HTTP-only origins.
- **[Attacker pushed to bex-co/bex main and dumped CI secrets into public logs](https://www.stepsecurity.io/blog/bex-co-bex-compromise)** · _StepSecurity_ · composite 58.95
  Treat public CI logs as an egress channel: the log filter, the workflow scripts and the push path all need the same review as the secrets themselves.
- **[BLA open-source tool hardens shipped code against AI reverse-engineering agents](https://github.com/qybaihe/bla)** · _tl;dr sec (curator link)_ · composite 56.5
  Hardening against AI reverse-engineering agents raises effort a few times over at best; keep real secrets off the client.
- **[Anthropic finds plain agentic code review beats fuzzing at logic bugs](https://www.anthropic.com/research/finding-logic-bugs)** · _Anthropic Research_ · composite 56.17
  Before buying specialized tooling, point a coding agent at your own code and ask it to hunt logic bugs.
- **[Microsoft details ClickFix campaign that turns OpenCode agent into data stealer](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)** · _Microsoft Security Blog_ · composite 54.01
  Treat any coding agent that appears outside your approved install path as potential attacker tooling, and hunt for it like other remote-execution software.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[ProjectDiscovery's leaked CI token shipped signed stealer templates and secret-printing actions](https://safedep.io/blog/projectdiscovery-supply-chain-attack-nuclei-templates)**
  If a CI job can sign or release on push, one leaked token turns into signed malware; limit what any single token can reach.
  _Why now: A live incident reported by three outlets on 1 January 2027: a leaked CI token led to signed credential-stealing templates and secret-printing GitHub Actions, with concrete version windows and mitigations. Held only because verifier-scored… · newsworthy · widely-reported · active-exploitation · timely · high-relevance_
- **[Attackers exploit Mitel MiCollab command injection that needs no login](https://nvd.nist.gov/vuln/detail/CVE-2026-146888)**
  Update MiCollab to 10.3 HF1 (10.3.0.105) or later and keep the conferencing component off the public internet.
  _Why now: Unauthenticated remote code execution in Mitel MiCollab exploited in December 2026 as part of a multi-flaw wave; the exposure test is whether the conferencing component is internet-reachable. · cve · active-exploitation · timely_
- **[StepSecurity says Ansible Galaxy uploads ran code in its import worker](https://www.stepsecurity.io/blog/ansible-galaxy-compromise-what-we-verified-how-to-check-exposure)**
  Do not re-download from Galaxy until Red Hat says which versions were affected, and revoke the Galaxy GitHub OAuth app if you ever used it.
  _Why now: Live registry compromise with concrete exposure checks and a clear lesson about code that runs on upload. · newsworthy · widely-reported · timely · high-relevance_
- **[Milvus CI bot pushed a credential stealer into pymilvus 3.0.6 on PyPI](https://www.stepsecurity.io/blog/pymilvus-compromised-pypi-3-0-6-credential-stealer)**
  Put a human approval gate and branch protection around whatever identity can publish a release, and install new package versions only after a cooldown.
  _Why now: A bot account with push access released a credential stealer to PyPI through trusted publishing; widely reported and teaches that release-identity compromise defeats publish-token hygiene. · newsworthy · widely-reported · timely · high-relevance_
- **[Microsoft's Project Hyenas AI scanner finds use-after-free in Linux ksmbd](https://www.microsoft.com/en-us/security/blog/2026/12/17/hyenas-found-missing-reference-ksmbd/)**
  A lock around a table does not protect pointers you keep after unlocking, so audit the first use after unlock and who owns the reference.
  _Why now: Microsoft's worked example of an AI audit workflow finding a ksmbd use-after-free; teaches the lifetime-not-locking bug class and where to look in kernel and C code review. · trending · high-relevance · timely_

**📈 Emerging trends**

- **exploited-in-the-wild** (🔺 rising) — 77 findings from 7 sources since 2026-09-23.
- **rce** (🔺 rising) — 45 findings from 22 sources since 2026-06-29.
- **zero-day** (🔺 rising) — 25 findings from 9 sources since 2026-08-17.

[→ Full Product Security database](product-security/README.md)

---

## AI Research

_Practitioner AI: improving your harness, understanding, and architecture for using LLMs/agents on real tasks. Not model internals or ML-research._

**🔬 Latest research**

- **[Claude Code's creator runs agents in the cloud and lets them self-check](https://x.com/bcherny/status/2135821781680509089)** · _Boris Cherny on X_ · composite 58.6
  Teach the agent to check its own work and write your rules in the repo, then hand it recurring jobs.
- **[NVIDIA turns public agent skills into tested training tasks for agents](https://arxiv.org/abs/2612.31936)** · _arXiv_ · composite 58.39
  Your own skills can become a test set: keep a task only when the reference passes and a do-nothing agent fails.
- **[Osmani: give Claude Code a target and make it prove the result](https://x.com/addyosmani/status/2136723307953262903)** · _Addy Osmani on X_ · composite 55.45
  Hand over an outcome with a number, then have a second agent try to break the answer before you read it.
- **[Hugging Face traces failed agent runs to hidden harness token limits](https://huggingface.co/blog/harness-adapters-for-all)** · _Hugging Face Blog_ · composite 55.0
  Before you blame the model, check that your harness's token cap and compaction threshold match the model's real context window.
- **[Drew Breunig finds Claude Code compaction writes lookup maps, not detailed summaries](https://www.dbreunig.com/2026/12/29/can-you-master-a-tool-you-can-t-understand.html)** · _source_ · composite 50.88
  Keep your traces, retest long-session behavior when the model or harness changes, and invest in making the repo reflect what you want rather than in model-specific quirks.
- **[Anthropic reports its researchers' agent spend grew about 100 times in 2026](https://www.anthropic.com/research/ai-changing-ai-research)** · _Anthropic Research_ · composite 45.22
  Agent-heavy teams move the bottleneck to human direction and release authority, so design harnesses around supervision, not just code generation.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[Kimi K2.6 on vLLM returned valid tool-calls 92% of the time](https://www.ubicloud.com/blog/fixing-tool-call-accuracy-in-vllm)**
  Tool-call quality depends on how the model is served, not only on the model. Turn on constrained decoding per model, check it with a tool-call benchmark, and re-check after engine upgrades.
  _Why now: Concrete production numbers (92% to 100%, back to 91% after a vLLM default change) that any team self-hosting open-weight models for agents can act on immediately. · high-relevance · timely_
- **[Letting the agent choose when to compact matches fixed-interval summarization cheaply](https://machinelearning.apple.com/research/self-compacting-language-agents)**
  Replace or supplement token-threshold compaction with a model-invoked compaction tool plus an explicit rubric for when to fire and when to hold off.
  _Why now: Directly usable harness change: a model-invoked compaction tool plus a fire/suppress rubric beats fixed token-threshold compaction across seven models. · trending · high-relevance_

**📈 Emerging trends**

- **coding-agents** (🔺 rising) — 47 findings from 25 sources since 2026-07-21.
- **video** (🔺 rising) — 14 findings from 3 sources since 2026-10-28.
- **claude-code** (🔺 rising) — 30 findings from 18 sources since 2026-06.

[→ Full AI Research database](ai-research/README.md)

---

_Every finding links its original source. Curated by the AwesomeSecurity-AIResearch analyzer; low-confidence or unverified items are held for review and not shown here._

<sub>Generated by scripts/generate_newsletter.py on 2027-01-02.</sub>
