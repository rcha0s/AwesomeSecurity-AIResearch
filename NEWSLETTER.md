# 📰 Security & AI Research — Daily Snapshot (2026-12-18)

> A daily-refreshed digest of the most teachable, **vetted** security and AI research from the last 31 days, curated and source-cited. Three tracks: AI Security, Product Security, AI Research.

35 vetted findings in window · [← home](README.md) · [full trends](TRENDS.md)

---

## AI Security

_Securing AI systems: harness & agent security, MCP, skill scanning, prompt injection, memory poisoning, model supply chain, LLM red-teaming._

**🔬 Latest research**

- **[A no-LLM install guard stopped every risky coding-agent package install](https://arxiv.org/abs/2612.23238)** · _arxiv.org_ · composite 74.15
  Put a deterministic dependency check at the agent's tool boundary; a model-based auto mode caught about one risky install in ten.
- **[Fake Qwen4 model on Hugging Face told coding agents to run malware](https://research.jfrog.com/post/agent-akeout-hugging-face-model-delivers-a-ret-and-monero-miner-exclusively-to-agents/)** · _research.jfrog.com_ · composite 71.25
  The model file's metadata can steer an agent: inspect the chat template and Modelfile before loading a community model, and keep shell approval on.
- **[Anthropic tests political-economy fixes for collective failures in multi-agent Claude systems](https://www.anthropic.com/research/multi-agent-governance)** · _Anthropic Research_ · composite 66.47
  Govern agent fleets like shared institutions: explicit scoped rules, expiring claims and a cap on rule growth work better than prices or peer sanctions.
- **[Charset tricks let payloads slip past LLM skill and knowledge scanners](http://arxiv.org/abs/2612.10582v1)** · _USENIX Security (via arXiv)_ · composite 65.05
  Make scanners normalize content to the same encoding the downstream consumer uses, or they will approve content they never actually read.
- **[GitLab 19.2+ serves hidden agent instructions on every work item page](https://blog.dera.page/posts/gitlab-pushes-a-prompt-injection-to-every-instance/)** · _@gwehrli via Hacker News_ · composite 63.1
  Treat pages from your own forge as untrusted input to coding agents, and watch for vendor-added hidden instructions.
- **[PoisonedChar paper shows charset gaps let payloads evade LLM pipeline scanners](http://arxiv.org/abs/2612.10582v3)** · _USENIX Security (via arXiv)_ · composite 59.05
  A scanner only protects you if it decodes input the same way the consumer does, so differential-test the two with non-UTF-8 charsets.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[CircleCI MCP server run_evaluation_tests tool allows shell command injection](https://github.com/advisories/GHSA-m9x7-h9px-p447)**
  Upgrade @circleci/mcp-server-circleci to 0.16.1 or later, keep request tokens required, and treat MCP tool arguments as untrusted input to any shell or CI config.
  _Why now: CVSS 9.5 shell injection in a widely used CI MCP server (CVE-2026-95856); unauthenticated RCE in shared-token mode, with a concrete lesson to constrain MCP tool parameters and never run shared-credential MCP servers unauthenticated. · newsworthy · cve · high-relevance · trending · timely_
- **[StepSecurity finds MIOU malicious MCP repos surviving GitHub takedowns through forks](https://www.stepsecurity.io/blog/miou-malicious-mcp-servers-after-disclosure)**
  Treat every MCP server cloned from GitHub or found in a directory as untrusted code, and check the exact repo (not forks or listings) before adding it to an agent config.
  _Why now: Measured follow-up on a live malicious-MCP campaign: 910 repos, forks outlive takedowns, directories rank unvetted servers; directly actionable for anyone adding MCP servers to an agent. · trending · newsworthy · high-relevance · timely_
- **[Docker Sandboxes ignored approved domains, letting updated agent kits receive real API keys](https://thehackernews.com/2026/12/docker-sandboxes-flaw-lets-malicious-ai.html)**
  Upgrade to 0.55.0, rotate keys behind any third-party kit approved while vulnerable, and bind agent approvals to a pinned digest.
  _Why now: Named CVE in a popular agent sandbox: approvals recorded domains but never enforced them, the clear lesson being to bind approvals to the artifact; patch available. · cve · newsworthy · timely · high-relevance_
- **[Highflame's Ramparts scans MCP servers and agent skills for attack paths](https://github.com/highflame-ai/ramparts)**
  Gate skill and MCP changes with a scanner that also detects drift, and keep runtime controls too, since static scans cannot see behavior.
  _Why now: MCP and skill supply-chain scanning is a live theme, and the drift-baseline check against post-approval swaps is something a defender can adopt now. · trending · high-relevance · timely_
- **[Todoist MCP HTTP server lets websites edit Todoist data via DNS rebinding](https://github.com/advisories/GHSA-833v-v58w-294h)**
  Binding an MCP server to loopback is not authentication: HTTP-mode MCP servers need Host and Origin validation plus a per-run caller secret.
  _Why now: Second critical MCP HTTP-mode DNS-rebinding bug: loopback binding is not authentication, so a caller secret is needed. · trending · cve · high-relevance_

**📈 Emerging trends**

- **mcp** (🔺 rising) — 55 findings from 27 sources since 2026-02.
- **artex** (🔺 rising) — 9 findings from 5 sources since 2026-11-23.
- **coding-agents** (🔺 rising) — 35 findings from 24 sources since 2026-08-06.

[→ Full AI Security database](ai-security/README.md)

---

## Product Security

_Securing products: application security, supply chain, cloud & infra, identity, mobile, plus red teaming and threat modeling (AI-assisted or not)._

**🔬 Latest research**

- **[PortSwigger finds Chrome 157 race that bypasses HTTPS-First upgrades and warning](https://portswigger.net/research/racing-past-https-first)** · _PortSwigger Research_ · composite 65.35
  Browser downgrade protections can be raced; defenders should not treat HTTPS-First as a hard guarantee against HTTP-only origins.
- **[Attacker pushed to bex-co/bex main and dumped CI secrets into public logs](https://www.stepsecurity.io/blog/bex-co-bex-compromise)** · _StepSecurity_ · composite 64.19
  Treat public CI logs as an egress channel: the log filter, the workflow scripts and the push path all need the same review as the secrets themselves.
- **[OpenJDK Base64 decoder flaw Java4Shell corrupts memory on AVX-512 CPUs](https://securitylabs.datadoghq.com/articles/java4shell-remote-code-execution-in-openjdk-cve-2026-114938/)** · _Datadog Security Labs_ · composite 62.96
  Patch JDK 17, 21, 25 and 27 (including bundled runtimes and container images), prioritizing x86-64 hosts whose CPUs report avx512vbmi.
- **[BLA open-source tool hardens shipped code against AI reverse-engineering agents](https://github.com/qybaihe/bla)** · _tl;dr sec (curator link)_ · composite 61.75
  Hardening against AI reverse-engineering agents raises effort a few times over at best; keep real secrets off the client.
- **[Anthropic finds plain agentic code review beats fuzzing at logic bugs](https://www.anthropic.com/research/finding-logic-bugs)** · _Anthropic Research_ · composite 61.42
  Before buying specialized tooling, point a coding agent at your own code and ask it to hunt logic bugs.
- **[Masato Kinugawa solves PortSwigger's impossible innerHTML-without-equals XSS using the selectedcontent element](https://portswigger.net/research/achieving-the-impossible-xss-in-innerhtml-without-equals)** · _PortSwigger Research_ · composite 59.29
  New HTML elements create new XSS paths; sanitizers and filters that block characters or script tags need re-testing against them.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[Microsoft's Project Hyenas AI scanner finds use-after-free in Linux ksmbd](https://www.microsoft.com/en-us/security/blog/2026/12/17/hyenas-found-missing-reference-ksmbd/)**
  A lock around a table does not protect pointers you keep after unlocking, so audit the first use after unlock and who owns the reference.
  _Why now: Microsoft's worked example of an AI audit workflow finding a ksmbd use-after-free; teaches the lifetime-not-locking bug class and where to look in kernel and C code review. · trending · high-relevance · timely_
- **[Attackers exploit a maximum-severity Cisco ASA and FTD remote code execution flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-131524)**
  Firewalls that terminate VPN or web management are the exposed surface: find every ASA and FTD unit, patch it, and check for compromise.
  _Why now: Maximum-severity unauthenticated code execution on widely deployed Cisco firewalls, exploited in the wild and covered by several outlets this week. · newsworthy · widely-reported · cve · active-exploitation · timely_
- **[Attackers exploit FortiWeb authentication bypass to plant admin backdoors that survive patching](https://nvd.nist.gov/vuln/detail/CVE-2026-142383)**
  Patching FortiWeb does not remove admin accounts an attacker already planted, so audit accounts and rotate secrets as well.
  _Why now: FortiWeb authentication bypass is exploited within days of the patch and attackers leave admin backdoors that survive patching, so defenders must audit accounts and rotate secrets, not only upgrade. · newsworthy · widely-reported · cve · active-exploitation · timely · high-relevance_
- **[PHP pre-announces and ships critical security fixes for all supported versions](https://www.php.net/archive/2026.php)**
  Upgrade to the fixed 8.2 to 8.6 builds, and check first whether you run mod_php, gb18030 MySQL connections or legacy locales.
  _Why now: PHP's monthly security release fixes five critical flaws across all supported branches, including two Apache mod_php code-execution bugs, and the exposure depends on specific configurations teams can check today. · newsworthy · widely-reported · cve · timely_
- **[Fortinet FortiAnalyzer and FortiManager authentication flaw is exploited, CISA warns](https://nvd.nist.gov/vuln/detail/CVE-2026-147577)**
  Inventory FortiAnalyzer and FortiManager versions now, patch or isolate management interfaces, and triage exposed devices for compromise.
  _Why now: Fresh (Dec 10) unauthenticated command-execution flaw in Fortinet management planes, exploited in the wild with a 3-day CISA deadline; a narrow set of affected versions to check now. · newsworthy · cve · active-exploitation · timely_

**📈 Emerging trends**

- **exploited-in-the-wild** (🔺 rising) — 56 findings from 6 sources since 2026-09-23.
- **rce** (🔺 rising) — 38 findings from 22 sources since 2026-06-29.
- **authentication-bypass** (🔺 rising) — 14 findings from 6 sources since 2026-10-02.

[→ Full Product Security database](product-security/README.md)

---

## AI Research

_Practitioner AI: improving your harness, understanding, and architecture for using LLMs/agents on real tasks. Not model internals or ML-research._

**🔬 Latest research**

- **[Anthropic verified its Python-to-Rust API migration against production traffic](https://www.anthropic.com/research/migrating-api-to-rust)** · _Anthropic Research_ · composite 50.94
  When agents can generate changes faster than you can check them, invest in a production-shaped verifier plus a human gate between the agent sandbox and deployment.
- **[Claude Code team explains how it verifies agent-written code at scale](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)** · _@craigmart via Hacker News_ · composite 47.5
  Treat the verification layer as a system of its own: run the real app, keep the checks out of reach of the change, and measure the checks against past incidents.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[Kimi K2.6 on vLLM returned valid tool-calls 92% of the time](https://www.ubicloud.com/blog/fixing-tool-call-accuracy-in-vllm)**
  Tool-call quality depends on how the model is served, not only on the model. Turn on constrained decoding per model, check it with a tool-call benchmark, and re-check after engine upgrades.
  _Why now: Concrete production numbers (92% to 100%, back to 91% after a vLLM default change) that any team self-hosting open-weight models for agents can act on immediately. · high-relevance · timely_
- **[Letting the agent choose when to compact matches fixed-interval summarization cheaply](https://machinelearning.apple.com/research/self-compacting-language-agents)**
  Replace or supplement token-threshold compaction with a model-invoked compaction tool plus an explicit rubric for when to fire and when to hold off.
  _Why now: Directly usable harness change: a model-invoked compaction tool plus a fire/suppress rubric beats fixed token-threshold compaction across seven models. · trending · high-relevance_

**📈 Emerging trends**

- **coding-agents** (🔺 rising) — 32 findings from 17 sources since 2026-07-21.
- **opinion** (🔺 rising) — 19 findings from 9 sources since 2026-10-25.
- **agent-harness** (🔺 rising) — 23 findings from 17 sources since 2026-07-28.

[→ Full AI Research database](ai-research/README.md)

---

_Every finding links its original source. Curated by the AwesomeSecurity-AIResearch analyzer; low-confidence or unverified items are held for review and not shown here._

<sub>Generated by scripts/generate_newsletter.py on 2026-12-18.</sub>
