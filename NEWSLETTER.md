# 📰 Security & AI Research — Daily Snapshot (2026-12-14)

> A daily-refreshed digest of the most teachable, **vetted** security and AI research from the last 31 days, curated and source-cited. Three tracks: AI Security, Product Security, AI Research.

24 vetted findings in window · [← home](README.md) · [full trends](TRENDS.md)

---

## AI Security

_Securing AI systems: harness & agent security, MCP, skill scanning, prompt injection, memory poisoning, model supply chain, LLM red-teaming._

**🔬 Latest research**

- **[Charset tricks let payloads slip past LLM skill and knowledge scanners](http://arxiv.org/abs/2612.10582v1)** · _USENIX Security (via arXiv)_ · composite 72.05
  Make scanners normalize content to the same encoding the downstream consumer uses, or they will approve content they never actually read.
- **[Probe that detects prompt injection does not predict agent execution, study finds](http://arxiv.org/abs/2612.04649v1)** · _NeurIPS (via arXiv)_ · composite 63.95
  Evaluate injection monitors on whether they predict unauthorized actions, not on whether they spot injections.
- **[Dragos canary prompts found three AI hosting providers breached](https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens)** · _www.dragos.com_ · composite 59.25
  Assume every router and host on the path can read and keep your prompt, so keep live credentials and private URLs out of prompts, whatever privacy flag is set.
- **[ClickFix campaign turns the OpenCode coding agent into a data thief](https://www.microsoft.com/en-us/security/blog/2026/12/08/clickfix-campaign-targets-crypto-users-with-ai-coding-agent/)** · _Microsoft Security Blog_ · composite 55.26
  Treat coding agents as execution software: inventory them, control their configs and flag unexpected installs, since attackers can borrow them as a ready-made, trusted runtime.
- **[Wiz shows ARTEX and Cairn leak numeric intent IDs into victim logs](https://www.wiz.io/blog/agentic-offensive-frameworks-intent-ids-artex-cairn)** · _Wiz Research_ · composite 54.87
  Agent harnesses leak their own bookkeeping into victim telemetry, giving defenders a cheap pacing and linking signal when paired with a tool-specific anchor.
- **[Hugging Face GGUF models hid Windows malware and agent-hijacking chat templates](https://malspark.com/blog/malicious-gguf-models-hugging-face/)** · _@homarp via Hacker News_ · composite 53.85
  Treat model files as untrusted code carriers: scan the chat template and any bytes outside declared tensors, not just pickle content.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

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
- **[Microsoft shows phished device codes can hijack GitHub Copilot CLI sessions](https://www.microsoft.com/en-us/security/blog/2026/11/17/the-risks-of-device-code-authentication-for-ai-coding-agents/)**
  Treat agent OAuth grants as high-value credentials: restrict remote control, session sync and memory, and teach developers to approve only device codes they started.
  _Why now: Microsoft shows phished OAuth device codes can hijack GitHub Copilot CLI sessions; the lesson is to treat agent OAuth grants as high-value credentials. · trending · newsworthy · timely · high-relevance_

**📈 Emerging trends**

- **mcp** (🔺 rising) — 47 findings from 24 sources since 2026-02.
- **coding-agents** (🔺 rising) — 29 findings from 20 sources since 2026-08-06.
- **artex** (🔺 rising) — 6 findings from 5 sources since 2026-11-23.

[→ Full AI Security database](ai-security/README.md)

---

## Product Security

_Securing products: application security, supply chain, cloud & infra, identity, mobile, plus red teaming and threat modeling (AI-assisted or not)._

**🔬 Latest research**

- **[PortSwigger finds Chrome 157 race that bypasses HTTPS-First upgrades and warning](https://portswigger.net/research/racing-past-https-first)** · _PortSwigger Research_ · composite 72.35
  Browser downgrade protections can be raced; defenders should not treat HTTPS-First as a hard guarantee against HTTP-only origins.
- **[Anthropic finds plain agentic code review beats fuzzing at logic bugs](https://www.anthropic.com/research/finding-logic-bugs)** · _Anthropic Research_ · composite 68.42
  Before buying specialized tooling, point a coding agent at your own code and ask it to hunt logic bugs.
- **[OpenJDK Base64 decoder flaw Java4Shell corrupts memory on AVX-512 CPUs](https://securitylabs.datadoghq.com/articles/java4shell-remote-code-execution-in-openjdk-cve-2026-114938/)** · _Datadog Security Labs_ · composite 64.22
  Patch JDK 17, 21, 25 and 27 (including bundled runtimes and container images), prioritizing x86-64 hosts whose CPUs report avx512vbmi.
- **[Google Project Zero shortens its disclosure deadline to 30 days by 2028](https://projectzero.google/2026/11/disclosure-policy.html)** · _Google Project Zero_ · composite 60.75
  A major research team now treats AI-accelerated exploitation as the default, so vendors need to fix every reported bug within 30 to 60 days and close the patch gap, whatever the bug's severity.
- **[Masato Kinugawa solves PortSwigger's impossible innerHTML-without-equals XSS using the selectedcontent element](https://portswigger.net/research/achieving-the-impossible-xss-in-innerhtml-without-equals)** · _PortSwigger Research_ · composite 60.54
  New HTML elements create new XSS paths; sanitizers and filters that block characters or script tags need re-testing against them.
- **[Malicious npm package installs Hermes Agent as a Telegram-controlled backdoor](https://safedep.io/blog/malicious-npm-leadstack-crm-connect-hermes-agent-backdoor)** · _SafeDep_ · composite 53.51
  A malicious package can drop a legitimate AI agent as the implant, so treat unexpected agent installs and agent services as compromise signals.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[Attackers are exploiting NemesIIS, an unauthenticated code execution flaw in Microsoft IIS](https://unit42.paloaltonetworks.com/nemesiis-cve-2026-142748/)**
  Patch all three IIS/ASP.NET CVEs, then rotate ASP.NET machineKeys, because attackers are already stealing them to keep access after patching.
  _Why now: Default IIS/ASP.NET installs exploited within hours of disclosure, covered by 17 outlets; the lesson to rotate ASP.NET machineKeys after patching is concrete and urgent. · newsworthy · widely-reported · cve · active-exploitation · timely · high-relevance_
- **[TeamViewer patches critical remote code execution chain in its clients, details withheld](https://www.teamviewer.com/en/resources/trust-center/security-bulletins/tv-2026-1017/)**
  Update TeamViewer clients now; the server-side restriction blocks new connections to unpatched devices but is not a substitute for patching.
  _Why now: CVSS 10.0 remote code execution chain in a widely deployed remote-access client, patched today, with a concrete vendor-side mitigation and details withheld: patch now. · newsworthy · cve · timely · high-relevance_
- **[Fake Telegram exploit repo pulls malicious PyPI package that installs Epsilon Stealer](https://safedep.io/blog/pyparserdecode-fake-telegram-cve-epsilon-stealer)**
  Never run a public exploit proof of concept outside a throwaway sandbox, and read its dependency list before installing anything.
  _Why now: A live campaign teaches a concrete habit: a fake exploit proof of concept hides its malware in a pinned dependency, and the operator re-uploaded it within hours of PyPI's takedown. · newsworthy · timely · high-relevance_
- **[Italian spyware vendor hid UltraMob in an App Store app](https://thehackernews.com/2026/12/commercial-iphone-spyware-ultramob-went.html)**
  Treat official app stores as filtered, not clean: for high-risk users, limit sideloading, review app permissions and keep iOS updated.
  _Why now: Commercial spyware sat in the App Store for six months using redeem-code gating and fake-feature permission prompts; concrete hardening steps for at-risk users. · newsworthy · timely · high-relevance_
- **[Attackers exploit Rejetto HFS flaw to relay attacks on Check Point servers](https://thehackernews.com/2026/12/hackers-exploit-rejetto-hfs-to-target.html)**
  Patch Rejetto HFS (fixed July 2026) and TYPO3, and treat any internet-facing HFS host as a possible relay into your other systems.
  _Why now: CISA-listed exploited flaws (Rejetto HFS weak-PRNG admin-cookie forgery, TYPO3) with a compromised HFS host used as a relay against Check Point servers; teaches that small file servers are attack relays. · cve · active-exploitation · widely-reported · timely_

**📈 Emerging trends**

- **exploited-in-the-wild** (🔺 rising) — 46 findings from 6 sources since 2026-09-23.
- **rce** (🔺 rising) — 32 findings from 20 sources since 2026-06-29.
- **supply-chain** (🔺 rising) — 60 findings from 28 sources since 2026-06-30.

[→ Full Product Security database](product-security/README.md)

---

## AI Research

_Practitioner AI: improving your harness, understanding, and architecture for using LLMs/agents on real tasks. Not model internals or ML-research._

**🔬 Latest research**

- **[Anthropic verified its Python-to-Rust API migration against production traffic](https://www.anthropic.com/research/migrating-api-to-rust)** · _Anthropic Research_ · composite 52.19
  When agents can generate changes faster than you can check them, invest in a production-shaped verifier plus a human gate between the agent sandbox and deployment.
- **[Claude Code team explains how it verifies agent-written code at scale](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)** · _@craigmart via Hacker News_ · composite 48.75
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

- **opinion** (🔺 rising) — 18 findings from 9 sources since 2026-10-25.
- **coding-agents** (🔺 rising) — 28 findings from 17 sources since 2026-07-21.
- **agent-harness** (🔺 rising) — 22 findings from 17 sources since 2026-07-28.

[→ Full AI Research database](ai-research/README.md)

---

_Every finding links its original source. Curated by the AwesomeSecurity-AIResearch analyzer; low-confidence or unverified items are held for review and not shown here._

<sub>Generated by scripts/generate_newsletter.py on 2026-12-14.</sub>
