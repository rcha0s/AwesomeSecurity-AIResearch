# 📰 Security & AI Research — Daily Snapshot (2026-12-05)

> A daily-refreshed digest of the most teachable, **vetted** security and AI research from the last 31 days, curated and source-cited. Three tracks: AI Security, Product Security, AI Research.

23 vetted findings in window · [← home](README.md) · [full trends](TRENDS.md)

---

## AI Security

_Securing AI systems: harness & agent security, MCP, skill scanning, prompt injection, memory poisoning, model supply chain, LLM red-teaming._

**🔬 Latest research**

- **[Probe that detects prompt injection does not predict agent execution, study finds](http://arxiv.org/abs/2612.04649v1)** · _NeurIPS (via arXiv)_ · composite 66.95
  Evaluate injection monitors on whether they predict unauthorized actions, not on whether they spot injections.
- **[Dragos canary prompts found three AI hosting providers breached](https://www.dragos.com/blog/ai-supply-chain-security-canary-tokens)** · _www.dragos.com_ · composite 60.75
  Assume every router and host on the path can read and keep your prompt, so keep live credentials and private URLs out of prompts, whatever privacy flag is set.
- **[Wiz shows ARTEX and Cairn leak numeric intent IDs into victim logs](https://www.wiz.io/blog/agentic-offensive-frameworks-intent-ids-artex-cairn)** · _Wiz Research_ · composite 55.62
  Agent harnesses leak their own bookkeeping into victim telemetry, giving defenders a cheap pacing and linking signal when paired with a tool-specific anchor.
- **[Hugging Face GGUF models hid Windows malware and agent-hijacking chat templates](https://malspark.com/blog/malicious-gguf-models-hugging-face/)** · _@homarp via Hacker News_ · composite 54.6
  Treat model files as untrusted code carriers: scan the chat template and any bytes outside declared tensors, not just pickle content.
- **[Apiiro finds Claude Code permission allowlists leak secrets into public GitHub repos](https://apiiro.com/blog/coding-agents-leaking-secrets-github-dont-ask-again)** · _@shmulc via Hacker News_ · composite 54.0
  Treat agent permission files, transcripts and memory files as secret-bearing like .env, and approve command patterns that reference $VARS rather than literal commands with secrets in them.
- **[MobileProbe red-teams mobile GUI agents by placing injections along their actual route](http://arxiv.org/abs/2611.16693v1)** · _NDSS (via arXiv)_ · composite 53.55
  If your mobile or GUI agent security eval injects payloads at fixed steps, it probably undercounts risk, because injections must follow each agent's actual route to test it.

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

- **mcp** (🔺 rising) — 46 findings from 24 sources since 2026-02.
- **prompt-injection** (🔺 rising) — 55 findings from 28 sources since 2026-02.
- **coding-agents** (🔺 rising) — 26 findings from 17 sources since 2026-08-06.

[→ Full AI Security database](ai-security/README.md)

---

## Product Security

_Securing products: application security, supply chain, cloud & infra, identity, mobile, plus red teaming and threat modeling (AI-assisted or not)._

**🔬 Latest research**

- **[OpenJDK Base64 decoder flaw Java4Shell corrupts memory on AVX-512 CPUs](https://securitylabs.datadoghq.com/articles/java4shell-remote-code-execution-in-openjdk-cve-2026-114938/)** · _Datadog Security Labs_ · composite 64.97
  Patch JDK 17, 21, 25 and 27 (including bundled runtimes and container images), prioritizing x86-64 hosts whose CPUs report avx512vbmi.
- **[OpenAI pipeline finds, exploits and patches hundreds of Linux kernel root bugs](https://openai.com/index/a-thousand-fewer-paths-to-root/)** · _tl;dr sec (curator link)_ · composite 63.6
  Kernel LPE discovery and exploitation is now cheap and fast, so local-user access on an unpatched Linux host should be treated as close to root, and AI vulnerability pipelines need independent checks on how each result…
- **[Google Project Zero shortens its disclosure deadline to 30 days by 2028](https://projectzero.google/2026/11/disclosure-policy.html)** · _Google Project Zero_ · composite 61.5
  A major research team now treats AI-accelerated exploitation as the default, so vendors need to fix every reported bug within 30 to 60 days and close the patch gap, whatever the bug's severity.
- **[Masato Kinugawa solves PortSwigger's impossible innerHTML-without-equals XSS using the selectedcontent element](https://portswigger.net/research/achieving-the-impossible-xss-in-innerhtml-without-equals)** · _PortSwigger Research_ · composite 61.29
  New HTML elements create new XSS paths; sanitizers and filters that block characters or script tags need re-testing against them.
- **[Malicious npm package installs Hermes Agent as a Telegram-controlled backdoor](https://safedep.io/blog/malicious-npm-leadstack-crm-connect-hermes-agent-backdoor)** · _SafeDep_ · composite 54.26
  A malicious package can drop a legitimate AI agent as the implant, so treat unexpected agent installs and agent services as compromise signals.
- **[OpenSec reports 12-year-old pre-auth remote root bug in Linux NFS server](https://opensec.in/blog/nfs2root-cve-2026-99362)** · _@dm via Hacker News_ · composite 52.35
  Patch and reboot every Linux NFS server on the fixed kernel branches (or confirm your distribution backport), and until then limit tcp/2049 to the storage network or turn off NFSv4.1 and 4.2.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[Italian spyware vendor hid UltraMob in an App Store app](https://thehackernews.com/2026/12/commercial-iphone-spyware-ultramob-went.html)**
  Treat official app stores as filtered, not clean: for high-risk users, limit sideloading, review app permissions and keep iOS updated.
  _Why now: Commercial spyware sat in the App Store for six months using redeem-code gating and fake-feature permission prompts; concrete hardening steps for at-risk users. · newsworthy · timely · high-relevance_
- **[Attackers exploit Rejetto HFS flaw to relay attacks on Check Point servers](https://thehackernews.com/2026/12/hackers-exploit-rejetto-hfs-to-target.html)**
  Patch Rejetto HFS (fixed July 2026) and TYPO3, and treat any internet-facing HFS host as a possible relay into your other systems.
  _Why now: CISA-listed exploited flaws (Rejetto HFS weak-PRNG admin-cookie forgery, TYPO3) with a compromised HFS host used as a relay against Check Point servers; teaches that small file servers are attack relays. · cve · active-exploitation · widely-reported · timely_
- **[Anthropic model finds pre-boot code execution flaw in EDK II firmware](https://www.anthropic.com/research/server-firmware-vulnerability)**
  AI-speed bug discovery outruns firmware patch pipelines, so shrink pre-boot network exposure now instead of waiting for vendor updates.
  _Why now: AI-found 2008-era firmware flaw (CVE-2026-97631) reported by multiple outlets this week; teaches that fuzzed legacy code is no longer presumed safe and that firmware patch lag means operators must cut exposure. · trending · widely-reported · cve · high-relevance_
- **[Malicious npm packages stay installable for days, so install-time layers must hold](https://safedep.io/blog/npm-malware-window-databricks-5400-packages)**
  Do not rely on advisories, takedowns or provenance: add a version cooldown, sandbox install scripts, and strip credentials from the install environment.
  _Why now: Measured takedown latency across about 5,400 malicious npm packages supports cooldown and sandbox defenses (vendor post, data from Databricks). · trending · timely · high-relevance_
- **[CISA adds an exploited Drupal core flaw to its known-exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-136716)**
  Treat Drupal installer exposure as an exploited issue: apply the vendor fix and make sure the installer is not reachable.
  _Why now: Drupal core flaw now confirmed exploited (CISA KEV, covered by 5+ outlets); the concrete action is to patch and keep the installer unreachable, especially on never-finished installs. · newsworthy · widely-reported · cve · active-exploitation · timely_

**📈 Emerging trends**

- **exploited-in-the-wild** (🔺 rising) — 39 findings from 4 sources since 2026-09-23.
- **supply-chain** (🔺 rising) — 56 findings from 28 sources since 2026-06-30.
- **artex** (🔺 rising) — 9 findings from 8 sources since 2026-10-21.

[→ Full Product Security database](product-security/README.md)

---

## AI Research

_Practitioner AI: improving your harness, understanding, and architecture for using LLMs/agents on real tasks. Not model internals or ML-research._

**🔬 Latest research**

- **[Anthropic verified its Python-to-Rust API migration against production traffic](https://www.anthropic.com/research/migrating-api-to-rust)** · _Anthropic Research_ · composite 52.94
  When agents can generate changes faster than you can check them, invest in a production-shaped verifier plus a human gate between the agent sandbox and deployment.
- **[Microsoft finds 8% of coding sessions account for 44% of costs](https://www.microsoft.com/en-us/research/podcast/microsoft-research-focus-edition-98/)** · _Microsoft Research Blog_ · composite 50.73
  If you run long coding agent sessions, measure what compaction costs you and consider building summaries ahead of time in the background.
- **[Claude Code team explains how it verifies agent-written code at scale](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)** · _@craigmart via Hacker News_ · composite 49.5
  Treat the verification layer as a system of its own: run the real app, keep the checks out of reach of the change, and measure the checks against past incidents.
- **[UC Berkeley finds harness overhead can double agent cost at similar accuracy](https://arxiv.org/abs/2611.12122)** · _UC Berkeley Sky Lab (Park et al.)_ · composite 48.75
  Measure how much of your agent spend is context rereads and harness overhead before tuning anything else.
- **[York University's FlowPlan cuts Claude Code tokens by planning edits first](https://arxiv.org/abs/2611.13241)** · _York University (Sepidband et al.)_ · composite 48.75
  Replacing post-edit re-reading and re-testing with a stated plan cut coding agent tokens with no significant loss in fix rate.

**📈 Trending & In the News**

_Not new ideas, but what the field is watching right now — held back by the novelty gate, surfaced by the editorial pass for being timely and teachable._

- **[Kimi K2.6 on vLLM returned valid tool-calls 92% of the time](https://www.ubicloud.com/blog/fixing-tool-call-accuracy-in-vllm)**
  Tool-call quality depends on how the model is served, not only on the model. Turn on constrained decoding per model, check it with a tool-call benchmark, and re-check after engine upgrades.
  _Why now: Concrete production numbers (92% to 100%, back to 91% after a vLLM default change) that any team self-hosting open-weight models for agents can act on immediately. · high-relevance · timely_
- **[Letting the agent choose when to compact matches fixed-interval summarization cheaply](https://machinelearning.apple.com/research/self-compacting-language-agents)**
  Replace or supplement token-threshold compaction with a model-invoked compaction tool plus an explicit rubric for when to fire and when to hold off.
  _Why now: Directly usable harness change: a model-invoked compaction tool plus a fire/suppress rubric beats fixed token-threshold compaction across seven models. · trending · high-relevance_

**📈 Emerging trends**

- **coding-agents** (🔺 rising) — 22 findings from 15 sources since 2026-07-21.
- **agent-harness** (🔺 rising) — 22 findings from 17 sources since 2026-07-28.
- **opinion** (🔺 rising) — 13 findings from 7 sources since 2026-10-25.

[→ Full AI Research database](ai-research/README.md)

---

_Every finding links its original source. Curated by the AwesomeSecurity-AIResearch analyzer; low-confidence or unverified items are held for review and not shown here._

<sub>Generated by scripts/generate_newsletter.py on 2026-12-05.</sub>
