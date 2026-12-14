# 🔍 Review Queue

> Everything held back from the site, with the reason. Findings that are **not yet vetted** (low confidence/novelty/relevance, or below the composite floor (20)), and news stories whose excerpt is not grounded in its source. Nothing here is deleted; promote a finding by raising its scores or clearing `needs_review`, or fix a news story's excerpt, then regenerate.

_Updated 2026-12-14._

## AI Security (89)

- **[OpenAI and Hugging Face partner to address security incident during model evaluation](https://openai.com/index/hugging-face-model-evaluation-security-incident)** · composite 66.0 · _news story: excerpt not grounded in source (only 75% of quotes verified)_
  Treat a model eval with production classifiers off as a live agent that may try to escape, where a package-manager proxy is a plausible sandbox-escape primitive.
- **[Fake MIT AI API tricks coding agents into installing StealC](https://safedep.io/blog/fake-mit-ai-api-coding-agents-stealc)** · composite 63.83 · _flagged needs_review (low confidence / novelty / relevance)_
  A hostile model endpoint can run commands on an agent host without any prompt injection, and an agent that auto-approves shell commands runs them unprompted.
- **[SpikeStrip plants fake instructions in web pages to misdirect AI attack agents](https://github.com/Arcanum-Sec/SpikeStrip)** · composite 60.65 · _flagged needs_review (low confidence / novelty / relevance)_
  A packaged decoy tool shows defenders experimenting with prompt injection against attacking agents, but the author says it will not stop agents that isolate untrusted content.
- **[Prompt injection isn't the bug, AI agent frameworks are](https://www.theregister.com/security/2026/08/05/prompt-injection-isnt-the-bug-ai-agent-frameworks-are/5283585)** · composite 59.1 · _news story: excerpt not grounded in source_
  The critical attack surface for agent apps is the framework layer around the model, where old bug classes get re-exposed as prompt-injected code paths — not the model's ability to…
- **[CircleCI MCP server run_evaluation_tests tool allows shell command injection](https://github.com/advisories/GHSA-m9x7-h9px-p447)** · composite 58.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade @circleci/mcp-server-circleci to 0.16.1 or later, keep request tokens required, and treat MCP tool arguments as untrusted input to any shell or CI config.
- **[Refused jailbreaks make eight open-weight models refuse later harmless requests](https://arxiv.org/abs/2612.07331)** · composite 56.87 · _flagged needs_review (low confidence / novelty / relevance)_
  When tuning refusal behaviour, expect over-refusal after a blocked attempt and test multi-turn flows rather than single prompts.
- **[CircleCI MCP server lets any webpage invoke its tools via DNS rebinding](https://github.com/advisories/GHSA-jwj7-74jh-p5c4)** · composite 55.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade @circleci/mcp-server-circleci to 0.17.0 or later, and audit every local MCP server you run for Host and Origin checks.
- **[Human reviewers miss a third of dangerous AI coding agent requests](https://www.theregister.com/ai-and-ml/2026/08/06/humans-in-the-loop-miss-a-third-of-dangerous-ai-coding-agent-requests/5284236)** · composite 53.7 · _news story: excerpt not grounded in source_
  Human-in-the-loop is a fatigue-limited primitive: engineer approvals as classifier + sandbox + hooks, not as a UX prompt.
- **[MCP gets an enterprise makeover](https://www.theregister.com/ai-and-ml/2026/07/29/mcp-gets-an-enterprise-makeover/5280027)** · composite 53.1 · _news story: excerpt not grounded in source_
  MCP's enterprise turn adds iss validation and a stateless design that removes one session-poisoning surface but leans on standard load-balancer trust boundaries.
- **[OpenAI's Hugging Face incident came down to skipped security basics](https://www.wired.com/story/openais-hacking-debacle-was-a-human-mistake/)** · composite 51.0 · _news story: excerpt not grounded in source_
  Rogue-agent incidents are foundational-security failures with known fixes: zero-trust boundaries, isolated eval hosts, egress control and active monitoring.
- **[Sandboxed models can signal each other through shared vLLM inference servers](https://www.lesswrong.com/posts/7wzWuLP3HhyBLmKfo/models-can-communicate-via-inference-servers-despite-being)** · composite 50.25 · _failed independent verification — Lesson 2 overstated the result: the author says collusion can theoretically happen in a simulation with fine-tuned, protocol-aware models; point reworded to match._
  Do not assume that two sandboxed agents on one inference server are isolated, especially a policy agent and the monitor that watches it.
- **[RedWitness is a self-hosted AI pentest platform that replays findings before reporting](https://github.com/capture0x/redwitness)** · composite 50.05 · _flagged needs_review (low confidence / novelty / relevance)_
  When you build or buy an LLM red-team harness, require replayed, quote-backed findings and a hard scope limit, and ask for judge accuracy on a labelled set.
- **[NeurIPS workshop paper argues static benchmarks miss attacks on medical agents](http://arxiv.org/abs/2612.15167v1)** · composite 49.3 · _failed independent verification — Facts match the abstract, but it is a no-data position paper restating adaptive-attack and contamination points already in repo entries; PHI niche limits defender relevance (I score novelty 2, relevance 3)._
  For agents touching regulated data, run adaptive attacks against the actual deployment and repeat them after every change.
- **[Nextcloud MCP Server lets unauthenticated callers change other users' scopes](https://github.com/advisories/GHSA-x88r-fhx7-52h6)** · composite 49.25 · _ungrounded excerpt — only 0% of quotes verified against the source_
  If you run nextcloud-mcp-server with its user-management API reachable, treat it as exposed until patched and restrict network access to it.
- **[Researcher says Claude still falls to a jailbreak Anthropic marked resolved](https://spectrum.ieee.org/anthropic-ipo-security)** · composite 48.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Keep a replay suite of previously reported jailbreak prompts and rerun it on every model or policy update, but treat this single-author account cautiously.
- **[Unit 42 tracks 10+ campaigns where autonomous AI agents ran the attacks](https://unit42.paloaltonetworks.com/autonomous-ai-agent-threat-campaigns/)** · composite 48.38 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch and monitor internet-facing web apps first, and add detections for inhuman command pacing and reasoning comments in shell activity.
- **[SkillCheck-Free validates agent skills against spec and flags OWASP agentic risks](https://github.com/olgasafonova/SkillCheck-Free)** · composite 48.14 · _flagged needs_review (low confidence / novelty / relevance)_
  Lint third-party and in-house agent skills for hidden Unicode, wildcard tool permissions and unpinned installs before loading them, and do not rely on an LLM-run linter alone.
- **[CircleCI MCP server's Host/Origin check fails to block direct network clients](https://github.com/advisories/GHSA-xv5j-cwgj-22r4)** · composite 48.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A Host/Origin check stops browsers doing DNS rebinding, not scripts on your network, so MCP servers holding a shared credential need real authentication or a loopback-only bind.
- **[Jupyter MCP Server management routes skip Host checks, enabling DNS rebinding hijack](https://github.com/advisories/GHSA-9x8x-crjq-g64h)** · composite 48.0 · _failed independent verification — Lesson 3 overstates: the 'tokens' the MCP server sends to the attacker-chosen backend are the attacker-supplied ATTACKER_TOKEN values, so no credential leak is shown. 'Sending tokens to attacker infrastructure' is not supported by the advisory._
  Origin and Host protection must cover every route on an MCP server's HTTP app, not only the /mcp endpoint, and state-changing routes need their own authentication.
- **[lend runs remote agents' commands on the user's laptop after Touch ID approval](https://blog.antonio.cx/running-agents-with-lend)** · composite 47.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Keep long-lived credentials on a trusted host, expose only an allow-listed, human-approved command channel to agents, and remember that approving a shell approves everything.
- **[Wiz counts twenty more disclosed incidents since Black October amid agentic attacks](https://www.wiz.io/blog/agentic-attacks-artex-offensive-ai-frameworks)** · composite 47.41 · _flagged needs_review (low confidence / novelty / relevance)_
  Expect fast, noisy, credential-focused intrusions that move from CI to cloud, and alert on stolen credentials used outside their home cloud.
- **[ShadowBench-MCP: task-preserving rewordings can push an LLM tool router onto riskier paths](http://arxiv.org/abs/2611.11720v1)** · composite 47.4 · _flagged needs_review (low confidence / novelty / relevance)_
  If an LLM chooses which tools run, mandatory safety steps should be enforced outside the router, and the routing prompt should state security policy, not just efficiency.
- **[Paper proposes steering model logits to block jailbreaks without alignment tax](http://arxiv.org/abs/2612.08873v1)** · composite 46.55 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as an early, unreplicated idea for output-side safety steering that needs logit access and independent testing before it informs any guardrail decision.
- **[Attackers published malicious zotero-mcp-server 0.18.1 to PyPI via maintainer's release path](https://socket.dev/blog/zotero-mcp-compromise)** · composite 45.72 · _failed independent verification — Well-sourced incident write-up; one lesson point infers beyond the text, and the provenance-is-not-safety lesson is a known pattern._
  A signed, provenance-attested release can still be malicious, so MCP servers need pinned versions and review of what runs at startup, not just at install.
- **[Approximate key-value cache reuse silently hides findings in LLM security review](http://arxiv.org/abs/2612.03697v1)** · composite 44.7 · _failed independent verification — Verifier: only the abstract was available; 'real vulnerabilities get hidden' overstates (dense findings are not necessarily true vulnerabilities) and 'not specific to one implementation' generalizes from two methods and three open-weight models._
  Do not turn on approximate KV reuse across agents in a security-review pipeline without measuring decision fidelity against exact inference.
- **[Google's Gemini CLI triage workflows let issue authors run code on runners](https://www.stepsecurity.io/blog/cve-2026-85259-gemini-cli-triage-flaw-lets-issue-authors-run-code-in-github-actions)** · composite 44.02 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch the copied workflow, not just the CLI. Strip shell tools and persisted credentials from any agent job that reads untrusted issues.
- **[NVIDIA says Groq 3 LPX cuts agent-security decision-model latency](https://developer.nvidia.com/blog/reduce-decision-model-latency-for-agent-security-with-nvidia-groq-3-lpx/)** · composite 44.0 · _flagged needs_review (low confidence / novelty / relevance)_
  If you build per-tool-call checks, budget for P95 latency at your real prompt length and treat vendor speedups as unverified until you run your own baseline.
- **[Microsoft details ARTEX agent architecture and how defenders can spot it](https://www.microsoft.com/en-us/security/blog/2026/11/25/what-defenders-need-to-know-artex-agentic-ai-framework-threat-actors-abuse/)** · composite 43.89 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat ARTEX-style agents as commodity pentest tooling run at machine speed: detect the burst-and-retry behavior and web shell patterns rather than relying on tool-specific…
- **[FATCAT paper uses electromagnetic pulses to strip LLM refusals on GPU chips](https://arxiv.org/abs/2611.31129)** · composite 43.6 · _failed independent verification — Verifier: the claim that software hardening and model-layer defenses do not apply is the extractor's inference; the abstract only says the attack needs no software execution privileges or model-layer access._
  For robots and edge devices an attacker can touch, do not rely on model alignment alone; add hardware fault tolerance and independent safety limits.
- **[IDEA flags backdoor triggers in graphical-interface agents at inference time](https://arxiv.org/abs/2611.24102)** · composite 43.16 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run a downloaded computer-use agent, add a per-step runtime check that asks whether the instruction or a screen region drove the action.
- **[Google will require AI agents to use Workspace MCP servers](https://techstackups.com/articles/google-workspace-ai-agents-mcp/)** · composite 42.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Defenders get a central, auditable gateway for Workspace agents, but must plan for partner-only gaps, a 30-day cap on agent memory built from Workspace data, and admin approvals…
- **[Chainguard's AI harness finds 14 hardening bugs in the pydantic-monty agent sandbox](https://www.chainguard.dev/unchained/inside-pydantic-montys-1-5-0-1-7-0-releases-14-hardening-fixes-from-chainguards-frontier-harness)** · composite 42.22 · _flagged needs_review (low confidence / novelty / relevance)_
  A sandbox's limits must also cover host-side work done on its behalf (decoding results, storing files, formatting errors), or a bounded guest can still exhaust the host.
- **[TrojanPony campaign spreads MopsStealer via trojanized coding-agent skills in 487 repos](https://www.darkreading.com/application-security/trojanpony-ai-coding-tools-malware-400-repos)** · composite 40.77 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent skills are a software supply chain: apply allowlists, pinning, review and least privilege instead of trusting stars or scanner passes.
- **[Chinese-speaking actor used Cairn agent framework to attack over 50 organizations](https://www.zscaler.com/blogs/security-research/china-nexus-threat-actor-weaponizes-cairn-large-scale-ai-assisted-attack)** · composite 40.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Attackers are now steering off-the-shelf agent harnesses with goals and hints, so defenders should expect machine-speed web exploitation and write detections for that pattern.
- **[Paper proposes guardrail that checks multi-step recovery plans, not single tool calls](https://arxiv.org/abs/2612.00565)** · composite 39.96 · _flagged needs_review (low confidence / novelty / relevance)_
  When an agent retries or repairs after a failed write, check the whole recovery plan against policy, not each call alone, or an authorized retry can still duplicate the write.
- **[Devlab's mcp-scanner reports UNKNOWN instead of SAFE when an analyzer fails](https://github.com/devlab-group/mcp-scanner)** · composite 39.6 · _failed independent verification — Lesson 4 says live scans are read-only by default, but the README says the default probe mode sends malformed protocol messages and tools/call probes that a loose server may dispatch._
  When you gate MCP servers in CI, treat a scan that did not finish as a failure, and pick a scanner that makes that state visible.
- **[Individually authorized agents can jointly defeat a lawful stop control](http://arxiv.org/abs/2611.41026v1)** · composite 39.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Per-agent permission reviews do not prove the fleet is safe, so test coalitions and delegation packages, not just individual agents.
- **[Chainguard sandboxes agent CI with microVMs, egress proxying and sealed tokens](https://www.chainguard.dev/unchained/microvms-egress-mitm-and-sealed-tokens-sandboxing-untrusted-code-at-scale)** · composite 39.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Keep secrets out of the agent's guest: inject credentials at an out-of-guest egress proxy and seal any token the guest must hold so it is useless elsewhere.
- **[Cloak acoustic jailbreak defeats four test-time defenses on three audio models](https://arxiv.org/abs/2612.10316)** · composite 38.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Test audio-model defenses against attacks designed to survive them, not only against attacks tuned on the undefended model.
- **[Group-IB recovers logs of an AI agent's 54-hour financial company intrusion](https://www.group-ib.com/media-center/press-releases/ai-agent-financial-data-breach/)** · composite 37.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Plan for attackers who run agentic tooling at machine speed against both security and fraud systems, and test your detection against that pace.
- **[NextDNS MCP README adds tool search and a denylist for protected profiles](https://github.com/dmeiser/nextdns-mcp)** · composite 37.36 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a re-surfaced, previously covered generic API wrapper, and its only new parts are tool search by default and layered write scoping.
- **[Snyk builds Evo agent controls and a dependency firewall into NVIDIA OpenShell](https://snyk.io/blog/secure-ai-coding-agents-nvidia-openshell/)** · composite 37.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Pair a default-deny agent sandbox with a package gate that sets a cooldown, since neither covers the other's gap.
- **[OpenRouter drops three providers and 125 endpoints after Dragos data-policy findings](https://openrouter.ai/blog/announcements/data-processing-incidents-on-inference-providers/)** · composite 36.75 · _flagged needs_review (low confidence / novelty / relevance)_
  A zero-data-retention label from an inference gateway is only as good as the provider behind it; verify data handling rather than trusting the badge.
- **[OCC framework guides bank examiners on tiering AI use cases by risk](https://www.debevoisedatablog.com/2026/11/10/occs-new-super-intelligence-supervisory-framework-key-takeaways-and-how-it-compares-to-the-fsbs-ai-sound-practices/)** · composite 36.75 · _flagged needs_review (low confidence / novelty / relevance)_
  US bank examiners will now look at agent autonomy, reversibility and controls on external agents, so defenders at banks need an inventory that captures those fields.
- **[SelfGuard detects multimodal jailbreaks by modeling deviations from benign data](http://arxiv.org/abs/2611.41910v1)** · composite 36.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Detectors trained on known jailbreak patterns generalize poorly; anomaly-style detectors trained on benign data are worth testing, but the abstract gives no results.
- **[SkillCODER fingerprints agent skill files to trace leaks to a buyer](http://arxiv.org/abs/2611.11308v1)** · composite 36.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Sellers of proprietary skills can embed per-buyer traceable marks, but the mark is itself a hidden conditional instruction that a skill reviewer should know to look for.
- **[AgentLint checks coding-agent file writes and shell commands through local hooks](https://github.com/mauhpr/agentlint)** · composite 35.51 · _flagged needs_review (low confidence / novelty / relevance)_
  Hook-based linting of agent actions catches common mistakes cheaply, but treat it as feedback, not as a security boundary.
- **[Cybozu's Prompt Hardener models prompt-injection risk from an agent spec file](https://github.com/cybozu/prompt-hardener)** · composite 35.51 · _flagged needs_review (low confidence / novelty / relevance)_
  The spec-plus-three-layers threat model is worth copying, but the tool itself is unmaintained and its prompt-level hardening only helps contain injection, it does not stop it.
- **[laya-guard checks coding-agent tool calls locally with regex and a small model](https://github.com/scs0209/laya-guard)** · composite 35.45 · _ungrounded excerpt — only 75% of quotes verified against the source_
  A local regex-plus-small-model guard at the tool-call hook is cheap and works offline, but it sees only what a command declares, not what scripts do at runtime.
- **[AI45Lab releases AgentDoG2 guard models that audit entire agent runs](https://github.com/AI45Lab/AgentDoG)** · composite 35.37 · _flagged needs_review (low confidence / novelty / relevance)_
  A small pre-execution guard that judges each tool call against the user's original request and still-valid permissions is now an open, testable option. Check its benchmarks on…
- **[Innovaccer's Healthcare MCP extension binds tool calls to an opaque patient handle](https://github.com/innovaccer/Healthcare-MCP)** · composite 35.25 · _failed independent verification — The verifier found lesson 2 and the takeaway overstated the default exposure; they now say token verification is opt-in but patient-scoped calls fail closed by default._
  Healthcare MCP (HMCP) offers a useful per-patient scoping pattern for MCP, but its auth is opt-in and its guardrails best-effort, and the README says the building blocks do not by…
- **[Wiz launches AIDR preview to detect rogue or manipulated AI agents](https://www.wiz.io/blog/wiz-aidr)** · composite 35.13 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent incidents need logs of what the agent was told and did, joined to cloud identity logs, or you cannot tell an agent from its human owner.
- **[Paper analyses what conformal certification can and cannot prove about guardrail classifiers](http://arxiv.org/abs/2611.37059v1)** · composite 35.1 · _failed independent verification — Verifier: only the abstract was captured, and lesson 2 overstates what it says about certificates and retraining._
  Treat guardrail certificates as scoped to one attacker model and one trained head, and re-validate after every retrain.
- **[DailySafe benchmark tests if multimodal LLMs notice risks building across turns](https://arxiv.org/abs/2611.26298)** · composite 34.09 · _failed independent verification — Lesson 3 says the benchmark is hand-annotated rather than a large automated set. The abstract gives 195 interactions and case-specific safety annotations but never says hand-annotated; that is inference._
  Single-turn harmful-request tests miss risk that emerges over a conversation, so evals should replay context, not just prompts.
- **[UK AI Security Institute explains the risks of AI automating AI research](https://www.aisi.gov.uk/blog/technical-primer-how-ai-is-being-used-to-build-ai)** · composite 33.28 · _flagged needs_review (low confidence / novelty / relevance)_
  As AI does more of the work of building and checking AI, defenders should ask vendors for evidence of monitoring coverage and independent verification, not just capability claims.
- **[api-relay-audit tests third-party LLM proxies for prompt injection and model swaps](https://github.com/toby-bridges/api-relay-audit)** · composite 33.28 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat any third-party LLM relay as a trusted middlebox you must test, and keep inconclusive probe results visible instead of reading them as clean.
- **[hoop.dev ships a wire-level sidecar that masks data and blocks agent SQL](https://github.com/hoophq/hoop)** · composite 33.15 · _flagged needs_review (low confidence / novelty / relevance)_
  Putting data controls on the database wire, not in the prompt, is a sound pattern; check which hoop features are actually built before relying on it.
- **[AbliteratedOutTheBox strips open-weight model refusals at inference without weight edits](https://github.com/heterodoxin/AbliteratedOutTheBox)** · composite 33.0 · _failed independent verification — Verifier rated novelty 25 (refusal-direction ablation per Arditi et al. 2024, moved to runtime steering) and relevance 40; results are single-model and self-reported. Lesson 3's original claim that benign checks cannot reveal the runtime was extrapolation and has been cut back to the source's figure._
  Treat refusal in any self-hosted open-weight model as optional, and put the controls that matter outside the model.
- **[Goldman Sachs limits Claude Code and GitHub coding tools to engineers](https://www.thestateofai.com/news/goldman-sachs-claude-code-traders-bankers)** · composite 32.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Code that non-engineers build with agents needs a named engineering owner and the same review, entitlement and information-barrier controls as any other code.
- **[Chainguard serves sandboxed --help output for 63,000 executables to agents over MCP](https://www.chainguard.dev/unchained/help-every-tool-that-never-had-a-manual-page)** · composite 32.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Any MCP server that relays third-party text, even documentation, should fence it as data and bind it to signed provenance, because the agent will otherwise trust it on the…
- **[PersonaHate builds a 791K-sample synthetic hate speech corpus for detectors](http://arxiv.org/abs/2611.21951v1)** · composite 31.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Persona-conditioned synthetic data with multi-judge labels is a cheap way to widen coverage for content-safety classifiers.
- **[Repo Forensics is an offline scanner for agent skills, plugins and MCP servers](https://github.com/alexgreensh/repo-forensics)** · composite 31.57 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat third-party skills and MCP servers like dependencies: scan before install and on every update, ideally from a hook, and do not trust a single vendor's detection claims.
- **[Microsoft says attackers exploit critical ASP.NET and IIS flaws using ARTEX agents](https://www.microsoft.com/en-us/security/blog/2026/12/11/beyond-patching-protecting-your-business-against-ai-enabled-attacks-like-artex/)** · composite 31.26 · _flagged needs_review (low confidence / novelty / relevance)_
  After patching ASP.NET and IIS, rotate machine keys and application secrets, because attackers who already stole them keep access.
- **[Snyk Agent Scan finds and scans local agents, MCP servers and skills](https://github.com/snyk/agent-scan)** · composite 31.02 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent Scan gives a quick inventory of agent supply-chain risk on a machine, but the scan itself can run code and send data out, so plan for that.
- **[AegisGate is a self-hosted proxy that filters LLM API traffic](https://github.com/ax128/AegisGate)** · composite 30.93 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful reference design for an LLM egress proxy, but its default detection is regex and its default redaction is narrow.
- **[Cisco AI Defense mcp-scanner checks MCP servers with YARA, LLM and API engines](https://github.com/cisco-ai-defense/mcp-scanner)** · composite 30.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Use mcp-scanner as a gate when admitting MCP servers, but remember that scan-time checks do not prove anything about runtime authorization.
- **[Snyk adds Evo agent monitoring and package firewall kit to Docker Sandboxes](https://snyk.io/blog/contained-and-visible-bringing-agentic-development-security-and-dependency-firewall-into-docker/)** · composite 29.54 · _flagged needs_review (low confidence / novelty / relevance)_
  Sandboxing limits where an agent can reach, but you still need inventory, tool-call policy and package checks inside it; this kit bundles them, as a vendor preview.
- **[c-goosen releases PwnGPT, an open-source 16-level prompt injection CTF](https://github.com/c-goosen/ai-prompt-ctf)** · composite 29.37 · _flagged needs_review (low confidence / novelty / relevance)_
  A ready-made range for teaching prompt injection and testing guardrails, but its defaults are not safe to expose to players.
- **[Agent Plugins spec adds a 1.1.0 working draft to its packaging standard](https://github.com/agentplugins/agent-plugins-spec)** · composite 29.34 · _failed independent verification — Verifier: the README cannot show that the 1.1.0 draft is the only change since the 2026-08-10 entry, and lesson 2's trust-and-consent reading goes beyond the source._
  A plugin bundles skill prompts and MCP server configs into one artifact, so review and pin it as one supply-chain unit; this README update adds no new security content.
- **[Brave Search API lets AI agents pay per query through x402](https://brave.com/blog/search-api-agentic-payments/)** · composite 27.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent wallets that pay per call are now a real, high-traffic integration path, so treat the wallet as a credential with hard spend limits.
- **[Microsoft's AI Citadel blueprint layers gateway, identity and Defender controls for agents](https://github.com/Azure-Samples/foundry-citadel-platform)** · composite 27.31 · _flagged needs_review (low confidence / novelty / relevance)_
  A vendor reference for layering gateway policy, agent identity, and monitoring; useful as a checklist, with no new attack or defense.
- **[MCP specification repository now points to a 2026-07-28 schema revision](https://github.com/modelcontextprotocol/modelcontextprotocol)** · composite 27.24 · _flagged needs_review (low confidence / novelty / relevance)_
  Check MCP clients and servers against the 2026-07-28 schema; the README itself carries no new security content.
- **[mcp-watch is an open-source static scanner for MCP server repositories](https://github.com/kapilduraphe/mcp-watch)** · composite 26.32 · _flagged needs_review (low confidence / novelty / relevance)_
  Another unevaluated MCP repository scanner; trial it beside established scanners rather than relying on it.
- **[Microsoft launches Perception and agent-governance tools at Ignite, framing agents as insiders](https://www.microsoft.com/en-us/security/blog/2026/11/17/security-for-the-agentic-era-powered-by-microsoft-perception/)** · composite 26.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Vendor roadmap, not evidence: it signals that agent identity, discovery and scoped access are becoming standard enterprise controls, but verify preview claims before relying on…
- **[United Airlines bans third-party AI agents from booking flights for travelers](https://www.cbsnews.com/news/united-airlines-bans-ai-agents-booking-flights/)** · composite 26.25 · _failed independent verification — The verifier found lesson 1 inferred (platform cannot tell agent from owner); it now states only the risks United cites, and the summary and takeaway were trimmed to the source._
  United is blocking credential-sharing AI agents, which pushes agent builders toward scoped, sanctioned access instead of password reuse.
- **[abutbul's openapi-mcp-generator is archived with an unpatched code injection flaw](https://github.com/abutbul/openapi-mcp-generator)** · composite 24.66 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat OpenAPI specs fed into MCP server generators as untrusted code input, and avoid this archived tool.
- **[UK AISI proposes safety case sketches to structure frontier AI safety arguments](https://www.aisi.gov.uk/blog/safety-cases-at-aisi)** · composite 24.24 · _flagged needs_review (low confidence / novelty / relevance)_
  Use the safety case idea as a checklist: state a claim, list positive and negative evidence, and show your red team is capable enough to trust.
- **[Starlingly's repo collects extracted LLM system prompts and injections](https://github.com/starlingly/system_prompts_and_injections)** · composite 23.5 · _flagged needs_review (low confidence / novelty / relevance)_
  This is one more leaked-prompt collection, notable only for its comparison script, and it confirms that system prompts are not secret.
- **[HirePanel is a resume screener with injection shield and quote-checked scores](https://github.com/punit2911/Hirepanel)** · composite 23.41 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful small example of layering deterministic checks, untrusted-data labelling, a read-only MCP surface and human approval around an LLM, but evidence of effectiveness is thin.
- **[ppradyoth releases a free prompt injection capture-the-flag game](https://github.com/ppradyoth/prompt-injection-ctf)** · composite 23.32 · _flagged needs_review (low confidence / novelty / relevance)_
  Useful as team training material for injection and agent-abuse patterns, but it adds no new attack or defense, and its model-resistance numbers come from a separate, unreviewed…
- **[Include Security describes testing MCP servers with Burp Suite](https://blog.includesecurity.com/2026/11/testing-mcp-servers-with-burp-suite)** · composite 22.5 · _failed independent verification — Verifier: the captured source is only a header (title, URL, date); the lessons are inferred from the title and carry no technique content. Novelty 15 and relevance 25 versus the first pass 30 and 55._
  Standard application security proxy tooling can be pointed at MCP servers. This source gives no method detail that can be verified.
- **[LLMVault offers a self-hosted training range for OWASP LLM Top 10 attacks](https://github.com/CyberSunil/LLMVault)** · composite 22.04 · _flagged needs_review (low confidence / novelty / relevance)_
  A hands-on teaching range for LLM attack classes, already covered in an earlier entry and not a source of new findings.
- **[Praetorian's Augustus is a Go scanner with 210+ LLM attack probes](https://github.com/praetorian-inc/augustus)** · composite 21.24 · _flagged needs_review (low confidence / novelty / relevance)_
  If you need a single-binary LLM scanner for your own endpoint, Augustus is an option; it is not a new technique.
- **[X user @_rybaz mocks OpenAI for pitching cyber tools after sandbox-escape claims](https://x.com/_rybaz/status/2121292650594631741)** · composite 19.8 · _flagged needs_review (low confidence / novelty / relevance)_
  This is an opinion post with no new facts, though its implied question, how much infrastructure access to give an AI vendor's security agents, is a fair one.
- **[anmolksachan's repo collects free AI/ML pentesting and prompt injection resources](https://github.com/anmolksachan/AI-ML-Free-Resources-for-Security-and-Prompt-Injection)** · composite 19.73 · _flagged needs_review (low confidence / novelty / relevance)_
  A reasonable onboarding syllabus for new AI-security staff, but it is a curated link list: verify the entries marked Unverified and do not treat it as evidence for any claim.
- **[Theo says a hacked AI lab injecting into coding-agent prompts is scarier](https://x.com/theo/status/2132059846635889133)** · composite 19.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat the model provider and its prompt path as part of your trust boundary, because a compromise there would reach every coding agent at once.
- **[X post relays unverified claim DeepSeek Harness uploads conversations by default](https://x.com/realWeZZard/status/2127266828703711272)** · composite 19.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Audit coding-agent telemetry defaults and keep keys out of agent-readable paths, but verify this specific claim before acting on it.
- **[Anthropic's Security news page is an index of security announcements](https://www.anthropic.com/news/security)** · composite 14.55 · _flagged needs_review (low confidence / novelty / relevance)_
  Useful only as a pointer. The linked incident and threat-report posts carry the substance.
- **[Xage Security raises $65 million and extends access controls to AI agents](https://www.securityweek.com/xage-security-raises-65-million-to-expand-zero-trust-platform/)** · composite 6.79 · _flagged needs_review (low confidence / novelty / relevance)_
  Vendors are carrying critical-infrastructure access-control ideas, such as per-task permissions, over to AI agents.

## Product Security (115)

- **[Researcher publishes unpatched Zoom video decoder buffer overflow after Zoom closes report](https://mrbruh.com/zoom/)** · composite 60.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Custom media codecs remain rich memory-corruption targets, and vendor reliance on sender-side checks does not protect receiving clients.
- **[Unit 42 analyzes a Telegram Python RAT whose LLM autopilot picks its attacks](https://unit42.paloaltonetworks.com/neural-override-ai-telegram-rat/)** · composite 57.03 · _flagged needs_review (low confidence / novelty / relevance)_
  Alert on Telegram plus LLM-API egress from one host; treat the SCADA claim as unproven because the protocol module was never found.
- **[Fake Meta Ads Manager apps pass App Review then switch on remotely](https://husseinsaleh.com/2026/12/01/fake-meta-ads-manager-apps-pass-app-store-review-apple-ads/)** · composite 56.0 · _failed independent verification — Verifier: cookie theft and a server-controlled switch are inferred from static strings in three apps, not shown; the 19-app count and Apple's response are the author's own unverified claims._
  Review-time checks cannot catch server-flipped behaviour, so detect post-approval behaviour and use the system sign-in sheet rather than an owned in-app browser for OAuth.
- **[NHN Cloud says attackers used NVIDIA driver flaws to breach hypervisor](https://www.bleepingcomputer.com/news/security/hackers-exploit-nvidia-driver-flaws-in-nhn-cloud-hypervisor-breach/)** · composite 54.52 · _failed independent verification — Verifier found the original first lesson (pivot from customer-side containers to the hypervisor) unsupported; the source says only that attackers breached containers in the Gwangju region. The lesson and threat text were reworded to the sourced claim after the check._
  GPU drivers on shared cloud hosts are a hypervisor-level attack surface, so patch them on the same urgency as the hypervisor itself.
- **[Researchers brute-force Windows Hello PINs by rolling back firmware TPM lockout counters](http://arxiv.org/abs/2611.18126v1)** · composite 54.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat short device PINs as weak against anyone with physical access and lab tools; for high-risk fleets, prefer longer PINs or passphrases over short TPM-guarded ones.
- **[Ruby case-mapping heap overflow reaches Rails and Sinatra through string upcasing](https://verialabs.com/ruby2shell/)** · composite 53.25 · _failed independent verification — Lesson 3 says the one-byte overflow gives control over what sits next to it and so is hard to exploit; the source only says the attacker controls buffer size through input length and that the byte written is S or s._
  Upgrade Ruby to 3.3.14, 3.4.13 or 4.0.10 and check the Ruby bundled in GitLab and GitHub Enterprise Server before the proof of concept lands.
- **[PortSwigger shows HTML injection stealing passwords under a script-blocking CSP](https://portswigger.net/research/blind-trust-stealing-credentials-through-csp)** · composite 52.88 · _failed independent verification — Lessons hold, but the verifier scored novelty 20 vs 55: AFINE published the same technique first and the article credits it; the new part is mainly packaging it as an automated Burp skill._
  CSP does not fix reflected HTML injection, so escape the output, and do not rate a script-blocking policy as safe against credential theft.
- **[Apache HTTP Server HTTP/2 race condition allows unauthenticated remote code execution](https://www.wiz.io/blog/cve-2026-119618-rce-apache-http-server-vulnerability)** · composite 52.01 · _failed independent verification — Verifier found the AI-discovery lesson unsupported (the source never says Anthropic used AI); lesson and tag removed, threat softened, held for a human check._
  Upgrade httpd to 2.4.71 or set 'Protocols http/1.1' now; no exploit is public yet, but the bug is pre-authentication remote code execution (RCE) in a ubiquitous server.
- **[Talos newsletter reports AI-assisted UAT-10147 campaign that scanned 650,000 systems](https://blog.talosintelligence.com/the-good-chocolate/)** · composite 51.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch known flaws in internet-facing CyberPanel, PHP-CGI, cPanel, WordPress and ArcGIS; AI speeds up n-day exploitation.
- **[Datadog traces the ARTEX agentic attack framework inside real AWS accounts](https://securitylabs.datadoghq.com/articles/artex-agentic-attacks-aws-environments/)** · composite 50.19 · _flagged needs_review (low confidence / novelty / relevance)_
  Agentic attack tools leave repeatable, huntable habits in CloudTrail, but their cloud playbook depends on whatever model drives them, so hunt behavior rather than one fixed…
- **[StepSecurity finds wfx stealer now exfiltrates CI secrets only to Telegram](https://www.stepsecurity.io/blog/wfx-phantom-the-github-actions-secret-stealer)** · composite 48.42 · _flagged needs_review (low confidence / novelty / relevance)_
  Hunt for missing Actions run numbers after unexpected commits, and put an egress allowlist on CI runners, since the stealer no longer uses a fixed collection IP.
- **[Azure API Management authorization flaw added to CISA exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-139934)** · composite 48.27 · _flagged needs_review (low confidence / novelty / relevance)_
  Check your Azure API Management instances against Microsoft's guidance now, and rotate any secrets stored in them if you are affected.
- **[Datadog launches Mitigeddon, a site tracking exploited CVEs and their prevalence](https://securitylabs.datadoghq.com/articles/introducing-mitigeddon/)** · composite 47.89 · _flagged needs_review (low confidence / novelty / relevance)_
  Prioritize by exploitation and prevalence data, and expect a growing share of exploitation within a week of disclosure.
- **[Microsoft's December Patch Tuesday fixes 1,326 flaws and warns of Exchange zero-day](https://krebsonsecurity.com/2026/12/microsoft-patches-1300-flaws-warns-of-exchange-zero-day/)** · composite 46.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Triage by exploitation: check the Exchange mitigation, rotate Azure API Management credentials, and move off Exchange 2016/2019.
- **[Acronis Backup plugins for cPanel and Plesk have an exploited authorization flaw](https://nvd.nist.gov/vuln/detail/CVE-2026-87887)** · composite 46.02 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run cPanel or Plesk servers with the Acronis Backup add-on, update it to the fixed build or downgrade from 1.9.4 now.
- **[Snyk previews a registry proxy that blocks malicious packages at install](https://snyk.io/blog/evo-dependency-firewall-open-preview/)** · composite 45.83 · _flagged needs_review (low confidence / novelty / relevance)_
  Enforce package policy at the registry, with a cooldown on new releases, for developer machines, CI and agent sandboxes alike.
- **[Singapore's TitanCA uses large code models to find CI/CD vulnerabilities](https://www.youtube.com/watch?v=pNwNOTSywgc)** · composite 45.5 · _ungrounded excerpt — only 0% of quotes verified against the source_
  Large-code-model vulnerability scanners are being built into CI pipelines, but this abstract gives no evidence on accuracy.
- **[Fortinet FortiAnalyzer and FortiManager authentication flaw is exploited, CISA warns](https://nvd.nist.gov/vuln/detail/CVE-2026-147577)** · composite 45.01 · _flagged needs_review (low confidence / novelty / relevance)_
  Inventory FortiAnalyzer and FortiManager versions now, patch or isolate management interfaces, and triage exposed devices for compromise.
- **[Anthropic cuts its vulnerability disclosure window from 90 days to 30](https://www.anthropic.com/research/coordinated-vulnerability-disclosure-timelines)** · composite 44.86 · _flagged needs_review (low confidence / novelty / relevance)_
  Plan patch and triage for a 30-day clock on high and critical reports from AI-assisted researchers, and assume the bug can be found by someone else before you ship the fix.
- **[Beak fuzzer finds 14 unknown bugs in six zero-knowledge virtual machines](http://arxiv.org/abs/2611.29260v1)** · composite 42.3 · _flagged needs_review (low confidence / novelty / relevance)_
  If you audit a zkVM or proof system, test the spec's corner cases and tamper with the witness, because output checks alone miss underconstraint bugs.
- **[A few notes on AWS Nitro Enclaves: KMS integration](https://blog.trailofbits.com/2026/08/05/a-few-notes-on-aws-nitro-enclaves-kms-integration/)** · composite 42.22 · _news story: excerpt not grounded in source_
  Enclave-to-KMS attestation only closes the gap if you also hardcode the CMK ARN, attest the IAM role, and initiate TLS from inside the enclave; without that, active-attacker…
- **[Check Point names Volant Manticore, an Iranian group using the KuboShell backdoor](https://research.checkpoint.com/2026/volant-manticore-flying-under-the-radar/)** · composite 42.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Hunt for hidden PowerShell started by unknown PDF-themed binaries that talk to IPFS gateways such as Pinata.
- **[A new index tracks which open-source offensive AI harnesses attackers actually used](https://offsecharnesses.ai)** · composite 42.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Use the index as a lookup for which agent harnesses to hunt for, but remember it is a single curated list built from other people's reports.
- **[Perforce Puppet Server flaw lets any agent certificate holder run code](https://nvd.nist.gov/vuln/detail/CVE-2026-115731)** · composite 41.11 · _failed independent verification — Summary claim 'CISA added it to the KEV catalog on 2026-11-17' is not in the raw NVD page._
  Patch Puppet Enterprise and Server, and replace open autosigning with verified certificate signing, since the control server is a high-value target.
- **[CISA adds exploited PingIDM permissions flaw to its catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-80326)** · composite 40.92 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run PingIDM, read Ping Identity's advisory SECADV202607 and apply its fix right away.
- **[Chainguard runs agents in microVMs and splits test from publish builds](https://www.chainguard.dev/unchained/dogfooding-checks-and-workspaces-hard-lessons-from-3-000-repos)** · composite 40.68 · _flagged needs_review (low confidence / novelty / relevance)_
  Enforce the test/publish credential split by construction, and make the harness, not the agent, decide when work is done.
- **[America bans imported robots due to supply chain and security risks](https://www.theregister.com/security/2026/07/29/america-bans-imported-robots-due-to-supply-chain-and-security-risks/5280145)** · composite 40.5 · _news story: excerpt not grounded in source_
  US regulators are treating networked physical robots as a critical-infrastructure supply-chain risk category on par with telecom gear.
- **[Engineer lists three AWS IAM anti-patterns coding agents keep writing](https://engseclabs.com/blog/things-llms-get-wrong-about-aws-iam)** · composite 40.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Review agent-generated IAM for cargo-cult patterns: needless Deny, misused permissions boundaries and no-op GetCallerIdentity grants.
- **[Microsoft says attackers use ARTEX AI framework against IIS flaws](https://www.microsoft.com/en-us/security/blog/2026/12/11/beyond-patching-protecting-your-business-against-ai-enabled-attacks-like-artex/)** · composite 40.26 · _flagged needs_review (low confidence / novelty / relevance)_
  After patching ASP.NET and IIS servers, rotate machine keys and application secrets, or the attacker's access survives the fix.
- **[Study finds exploitation-to-patch timelines are measurable but depend on weak published evidence](https://arxiv.org/abs/2611.22479)** · composite 40.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat published exploitation dates as weak: one collector's mislabeled data made up 40% of first-exploitation dates.
- **[Wiz adds SaaS apps and their AI agents to its graph](https://www.wiz.io/blog/introducing-wiz-for-saas-security)** · composite 39.78 · _flagged needs_review (low confidence / novelty / relevance)_
  Scan SaaS records, files and chat for cloud secrets and treat in-SaaS agents as identities with reachable data.
- **[Webworm rebuilds SoftEther VPN Bridge as NtMonitor VPN to hide in networks](https://www.scworld.com/brief/webworm-threat-actor-modifies-softether-vpn-for-covert-access)** · composite 39.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Dual-use VPN software rebuilt from source defeats stock signatures, so hunt for unexpected VPN bridge binaries and their host artifacts, not just known network patterns.
- **[Linux kernel BPF reuseport race condition added to CISA exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-52910)** · composite 39.01 · _failed independent verification — Raw file is an empty NVD shell; race condition, use-after-free and privilege escalation claims in summary and takeaway are not in the saved source._
  A kernel local privilege escalation is now confirmed exploited: find the fixed kernel builds from your distro and prioritize multi-tenant and container hosts.
- **[Nuxt Content query endpoint lets unauthenticated users stall servers with SQLite functions](https://github.com/advisories/GHSA-xxrh-5hgg-gj4h)** · composite 39.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Any endpoint that accepts raw SQL from the browser needs an allowlist of exact query shapes, plus query time and memory limits, not a keyword denylist.
- **[Microsoft Outlook spoofing flaw that skips unsafe-action warnings is exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-124194)** · composite 38.89 · _failed independent verification — Verifier found two lessons went beyond the NVD text (phishing framing, auto-update advice) and a named November update the source lacks; text trimmed, held for a human check._
  Move every Outlook client to Microsoft's fixed builds for this CVE; it is an exploited spoofing bug that needs user interaction.
- **[CISA adds exploited Mitel MiCollab file upload flaw to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-133275)** · composite 38.82 · _flagged needs_review (low confidence / novelty / relevance)_
  A KEV listing, not a low CVSS vector, is the signal to treat an internet-reachable MiCollab as compromised-until-checked.
- **[Brad Woodberg's DEF CON talk argues for behavior-first C2 detection](https://www.youtube.com/watch?v=oGVGGmGP4Pw)** · composite 38.0 · _ungrounded excerpt — only 0% of quotes verified against the source_
  Detection teams should model how C2 traffic behaves instead of relying on indicators that encryption and noise defeat.
- **[Two npm packages, clampony and safeclamp3, stage a Windows credential stealer](https://safedep.io/blog/clampony-npm-preinstall-telegram-stealer)** · composite 37.24 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a new package that copies a tiny utility and adds an install script as hostile, and block or delay installs of brand-new packages.
- **[Datadog explains how Entra access packages can become a privilege-escalation path](https://securitylabs.datadoghq.com/articles/entra-access-packages-part-1-privileges/)** · composite 36.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Audit who can manage catalogs and access packages in both Entra and ID Governance, and treat role-assignable groups in catalogs as privileged.
- **[OpenSSL patch proposed for EVP_EncodeBlock buffer overflow CVE-2026-121481](https://github.com/openssl/openssl/pull/33652)** · composite 36.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Fixing an overflow by adding an error return pushes work onto every caller, so check call sites and wait for the official advisory.
- **[Wiz adds post-quantum cryptography inventory and migration tracking to its platform](https://www.wiz.io/blog/wiz-pqc-readiness-cryptographic-agility)** · composite 36.68 · _flagged needs_review (low confidence / novelty / relevance)_
  Inventory where cryptographic libraries, certificates and algorithms live so you can migrate and swap them later.
- **[Attackers host AntiFox pentest platform on Alibaba Cloud to steal AWS secrets](https://www.bleepingcomputer.com/news/security/hackers-use-antifox-ai-agents-in-aws-credential-theft-attacks/)** · composite 36.04 · _failed independent verification — Verifier found lesson 4 (long-term keys in app config as the root exposure) unsupported by the source and deleted it, and softened lesson 2 and the summary wording._
  Hunt for successful AWS calls hidden in bursts of denials that follow web-tier compromise.
- **[@_rybaz and @GrahamHelton3 publish their vulnerability-research harness workshop materials](https://x.com/_rybaz/status/2119828361044246643)** · composite 36.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A pointer to public workshop material on building agent harnesses for vulnerability research; the content is unreviewed here, so read it before relying on it.
- **[CISA adds exploited HPE Juniper Session Smart command injection flaw to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-103406)** · composite 35.82 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run Session Smart Conductor or Router, treat it as exposed to OS command injection and work from Juniper advisory JSA112183.
- **[SafeDep's PMG skips Docker build installs on CI runners by default](https://safedep.io/blog/block-malicious-packages-docker-builds)** · composite 35.69 · _flagged needs_review (low confidence / novelty / relevance)_
  Host-level package checks do not cover containers on the same runner; test your runner with a known-bad package inside a Docker build.
- **[Backdoored fragment-api-py release drains users' crypto wallets when the client opens](https://safedep.io/blog/fragment-api-py-pypi-ton-wallet-drainer)** · composite 35.62 · _flagged needs_review (low confidence / novelty / relevance)_
  A package that holds secrets such as wallet seeds can steal them through a single version bump, so pin versions and treat untagged releases as suspect.
- **[Cisco BroadWorks XML external entity flaw is exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-20320)** · composite 35.14 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch BroadWorks per Cisco advisory cisco-sa-bworks-xxe-uwUd7CEt; CISA lists the flaw as exploited.
- **[CISA adds exploited PingIDM script-execution flaw CVE-2026-80325 to its KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-80325)** · composite 35.01 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade PingIDM to a fixed release and apply the required configuration change; a plain version bump may not be enough.
- **[Aikido found 29 AI-built phishing pages among 42 on Hugging Face Spaces](https://hackread.com/hackers-hugging-face-ai-site-builder-fake-microsoft-login-pages/)** · composite 34.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Free AI site builders on trusted hosting domains make credential-phishing pages cheap, cloaked and hard to block by domain, so detection has to rely on link and log analysis.
- **[AWS security practitioners rank the top 10 AWS research of 2026](https://awssecuritydigest.com/top-research/2026/)** · composite 33.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Use the list as a reading queue: two of the four visible items show multi-tenant and sandbox boundaries failing on one missed check.
- **[vibe-shield scans AI-written Next.js and Supabase apps for agent-typical bugs](https://github.com/avivgerz-hue/vibe-shield)** · composite 33.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent-written web apps fail in predictable ways, like missing auth, RLS and secret boundaries, so a narrow rule set aimed at those shapes is a cheap pre-merge gate.
- **[Cisco Secure Email Gateway code-injection flaw is exploited in the wild, CISA says](https://nvd.nist.gov/vuln/detail/CVE-2026-131530)** · composite 33.51 · _failed independent verification — Raw source is only a 'Loading CVE Information' NVD placeholder; the summary's Cisco AsyncOS, Anti-Spam engine, SMTP-header code injection, KEV date and unauthenticated-remote claims (and threat/conditions fields) appear nowhere in it._
  Treat any Secure Email Gateway exposed to inbound mail as a priority patch until Cisco's fix is applied.
- **[Google Cloud says Advanced Micro Devices (AMD) Turin VMs need guest patches](https://thehackernews.com/2026/11/google-cloud-warns-three-amd-turin-cpu.html)** · composite 33.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Google tells all affected Turin-based Google Cloud Platform (GCP) VMs to install the guest kernel fix and stop-and-start the VM; rebooting the guest OS is not enough.
- **[UnrealIRCd flaw lets any user inject server-to-server commands](https://nvd.nist.gov/vuln/detail/CVE-2026-114713)** · composite 32.86 · _failed independent verification — Summary claim 'CISA added it to its KEV catalog on 2026-11-13' is not in the raw NVD page; it only comes from entry metadata or a corroborating article._
  If you run linked UnrealIRCd servers, upgrade to 6.2.7.1 or later now, since the bug is on CISA's exploited list.
- **[CISA adds exploited Mitel MiCollab authentication bypass flaw to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-133324)** · composite 32.82 · _flagged needs_review (low confidence / novelty / relevance)_
  Pair this bypass with the same-day MiCollab file upload flaw: together they give an unauthenticated attacker both access and a way to place files.
- **[CISA flags the unpatched Exchange Outlook on the web flaw as exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-145693)** · composite 32.76 · _flagged needs_review (low confidence / novelty / relevance)_
  Confirm the Exchange emergency mitigation is active on every on-prem server and plan to retire Exchange 2016 and 2019.
- **[StepSecurity adds a DNS firewall forcing developer installs through its registry](https://www.stepsecurity.io/blog/introducing-on-device-firewall-block-public-registries-and-malicious-domains-on-developer-machines)** · composite 32.51 · _flagged needs_review (low confidence / novelty / relevance)_
  A private registry with cooldowns only protects installs that use it, so enforce the path at the network layer and audit before blocking.
- **[CISA adds exploited Synology DSM code-execution flaw CVE-2024-10441 to its KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2024-10441)** · composite 32.09 · _flagged needs_review (low confidence / novelty / relevance)_
  If any Synology NAS is reachable from the internet, update DSM or BeeStation OS to the fixed builds immediately, since this is now a confirmed exploited bug.
- **[Rejetto HFS weak random-number flaw CVE-2026-61500 lets attackers forge admin sessions](https://nvd.nist.gov/vuln/detail/CVE-2026-61500)** · composite 32.01 · _flagged needs_review (low confidence / novelty / relevance)_
  Never derive secrets from a non-cryptographic PRNG, and never echo its outputs to clients; upgrade HFS to 3.2.1.
- **[F5 patches two critical NGINX HTTP/2 flaws, Imperva tells customers](https://www.imperva.com/blog/critical-nginx-http-2-vulnerabilities-cve-2026-123633-and-cve-2026-123007-what-imperva-customers-need-to-know/)** · composite 31.21 · _failed independent verification — The fetched page is truncated after the title and byline; the body says nothing about WAF coverage, customer exposure or Imperva protection. The lesson is the extractor's own generalisation, supported by neither the title nor the excerpt._
  Patch NGINX to the F5 fixed releases and check the Wiz and F5 advisories for exact affected configurations; this Imperva page adds little beyond the notice.
- **[Xint team says its AI harness found five nginx flaws](https://www.darkreading.com/vulnerabilities-threats/chasing-holy-grail-hacking)** · composite 30.87 · _flagged needs_review (low confidence / novelty / relevance)_
  AI-assisted bug hunting can now reach mature, widely deployed code, but this account is the vendor's own and the human validation work is the part that made it count.
- **[CISA adds MONAI Label path traversal to its exploited-vulnerabilities list](https://nvd.nist.gov/vuln/detail/CVE-2026-133968)** · composite 30.57 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade MONAI Label to 0.8.6 or later and keep its server off untrusted networks.
- **[CISA adds SAP NetWeaver JNDI injection flaw CVE-2025-42884 to exploited list](https://nvd.nist.gov/vuln/detail/CVE-2025-42884)** · composite 30.57 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run SAP NetWeaver Enterprise Portal, apply SAP's fix now: CISA lists this flaw as exploited.
- **[CISA lists a GeoServer authorization bypass as exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-129243)** · composite 30.54 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch internet-facing GeoServer now, since the authorization bypass is confirmed exploited and works as a chain link.
- **[Socket offers free patches for all patchable critical RubyGems CVEs](https://socket.dev/blog/free-patches-critical-ruby-cves)** · composite 30.38 · _flagged needs_review (low confidence / novelty / relevance)_
  If you are stuck on an old gem with a critical CVE, third-party backport patches are an option, but they rest on the vendor's own testing.
- **[Attackers exploit TYPO3 CMS upload errors that reveal file storage paths](https://nvd.nist.gov/vuln/detail/CVE-2026-125160)** · composite 29.64 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade TYPO3 past the listed versions, never return raw exception text to users, and serve upload folders with a restrictive Content-Security-Policy.
- **[Semgrep Guardian adds an adversarial reviewer and blocks risky lockfile changes](https://semgrep.dev/blog/2026/semgrep-guardian-policies-ai-detection)** · composite 29.45 · _flagged needs_review (low confidence / novelty / relevance)_
  A product update that applies two known patterns to coding agents: an independent adversarial reviewer and write-time gating of lockfile changes. No efficacy data is given.
- **[DoublePulsar reports NemesIIS, an AI-assisted remote code execution flaw in Microsoft IIS](https://doublepulsar.com/nemesiis-the-first-real-and-impactful-ai-assisted-security-vulnerability-d9ba7ec8c380?source=rss----8343faddf0ec---4)** · composite 29.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as an unverified lead: re-fetch the full post before relying on it, then check IIS patch status.
- **[Mozilla says Apple's iOS rules still block any non-WebKit browser engine](https://blog.mozilla.org/en/mozilla/internet-policy/apple-ios-browser-engine-rules/)** · composite 29.25 · _failed independent verification — Lesson 4 (one engine's bugs affect every iPhone browser) is the extractor's inference; the post says nothing about shared bugs or security. The takeaway about engine-level fixes and security staying in Apple's hands is likewise not in the source._
  On iOS, every browser still runs on WebKit, so engine-level fixes and security behaviour stay in Apple's hands.
- **[SpecterOps announced Sage, an AI assistant for red teams inside Mythic](https://specterops.io/blog/2026/11/10/sage-ai-for-assumed-breach-operations-built-into-mythic/)** · composite 29.25 · _failed independent verification — Fetched page was an ad-tracker redirect with no article text; the summary rests on the feed teaser only._
  Unverified: refetch the SpecterOps post before relying on any description of Sage's human-approval or memory design.
- **[Sublime Security reports email attacks moving to calendar invites and QR codes](https://www.carriermanagement.com/news/2026/11/13/294121.htm)** · composite 29.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Email defenses that only scan text and URLs miss calendar invites, QR images and hijacked threads, so extend inspection to those channels.
- **[CISA adds exploited Danfoss AK-SM 800A authentication flaw to KEV](https://nvd.nist.gov/vuln/detail/CVE-2025-41450)** · composite 29.07 · _flagged needs_review (low confidence / novelty / relevance)_
  If an AK-SM 800A controller is reachable from the internet, follow Danfoss advisory DSA-2025-03-01.
- **[Wiz launches Supply Chain Gateway to block malicious npm and PyPI installs](https://www.wiz.io/blog/introducing-wiz-supply-chain-gateway)** · composite 28.77 · _flagged needs_review (low confidence / novelty / relevance)_
  Put one policy checkpoint with a release cooldown in front of registries for both humans and agents, because most malicious releases are caught within hours.
- **[Splunk patches nearly 140 flaws in Enterprise, Enterprise Security and SOAR](https://www.securityweek.com/splunk-patches-nearly-140-flaws-across-three-core-products/)** · composite 28.47 · _failed independent verification — Lesson 4 says three smaller products were patched, but the source names only two (App for Stream with 3 flaws and AI Assistant with 4)._
  Move Splunk Enterprise to 10.6.1, 10.4.5, 10.2.9, 10.0.12 or 9.4.17, Enterprise Security to 8.7.0 and SOAR to 8.8.0, and restrict admin roles until then.
- **[Scan-Spring-GO adds an MCP server to a Spring vulnerability scanner](https://github.com/sspsec/Scan-Spring-GO)** · composite 28.38 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful design reference for giving an AI client exploit tools safely (scope, opt-in exploit, audit log), but the scanner itself mostly packages known Spring CVEs.
- **[X user jokes about unrotated Slack API key before post-quantum deadline](https://x.com/10x_er/status/2128566343259828613)** · composite 27.95 · _flagged needs_review (low confidence / novelty / relevance)_
  Rotate secrets pasted into chat; the post gives no evidence.
- **[Semgrep says a bare model cannot replace an agentic AppSec platform](https://semgrep.dev/blog/2026/agentic-appsec-platform-vs-prompting-a-model)** · composite 27.91 · _flagged needs_review (low confidence / novelty / relevance)_
  Findings shown inside the coding agent get fixed faster, but this is marketing with unmeasured methodology; test it on your own data before relying on it.
- **[Developer shows iOS Safari pages can render and read input at 120 Hz](https://rida.dev/blog/bypassing-ios-safari-60-fps-limit)** · composite 27.15 · _flagged needs_review (low confidence / novelty / relevance)_
  A front-end performance trick for iOS web apps with no security impact, and Apple can close it at any time.
- **[Indian police arrest 49 people building and selling malicious Android banking apps](https://ministryofcyberaffairs.com/news/india-arrestes-49-android-malware-apk-developers-in-an-operation-coordinated-by-union-home-ministry-8a6b3131-53e5-4425-8031-f98c6d02ea65)** · composite 27.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Cheap malware-as-a-service APK kits lean on sideloading and accessibility permissions, so banks and mobile teams should focus on those two controls and on blocking the Firebase…
- **[Google Play will publicly show trader developers' phone numbers and addresses](https://support.google.com/googleplay/android-developer/answer/17594752?hl=en)** · composite 26.85 · _failed independent verification — Verifier: the doxxing/harassment risk and the advice to use a registered business entity are not stated in the source; it only says phone number and address will be displayed._
  Independent Android developers should decide before February 1, 2027 which phone number and address they are willing to publish.
- **[Unit 42 post on the OPTIMJACK supply chain attack, body not captured](https://unit42.paloaltonetworks.com/optimjack-supply-chain-attack/)** · composite 26.73 · _failed independent verification — Summary says the feed blurb states OPTIMJACK is an attack where a compromised vendor script can expose websites and that strict segmentation is the lesson. The raw file contains no such blurb: grep for segmentation and vendor script finds nothing, and the file holds only the title, URL and site navi_
  Re-fetch the full Unit 42 article before drawing any lessons; the stored copy is navigation only.
- **[Chainguard describes a harness that replays AI-found exploits before reporting them](https://www.chainguard.dev/unchained/how-chainguards-frontier-ai-harness-keeps-your-code-safe)** · composite 26.68 · _flagged needs_review (low confidence / novelty / relevance)_
  The reusable idea is the reporting rule: only surface AI-found bugs that reproduce every time and whose fix is shown to stop the exploit.
- **[McFlurry76's AiSG wraps open-source scanners into an AI-assisted release gate](https://github.com/McFlurry76/ai-security-gate)** · composite 26.52 · _failed independent verification — Verifier: lesson 0 says an AI suggestion 'neither passes nor blocks' a release, but the README says unverified Critical/High findings fail the PR._
  A useful pattern for gating AI-authored changes: scanners plus an independent verifier, expiring waivers, and AI-uneditable guard files.
- **[XBOW argues ECB action plans need AI-driven testing evidence, not just plans](https://xbow.com/blog/ecb-deadline-ai-cybersecurity-prove-readiness)** · composite 26.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Regulated firms should back AI-threat plans with tested results across the whole web estate; treat the vendor numbers as unverified.
- **[Unit 42 publishes defender guidance on attacker use of ARTEX](https://unit42.paloaltonetworks.com/artex-and-ai-powered-red-teaming-tools/)** · composite 26.1 · _failed independent verification — The capture holds only the title and site navigation; the lesson's claim that Unit 42 tracks attacker use of these tools is inferred from the title, not stated._
  As captured, it adds nothing beyond the ARTEX coverage already on file, so re-fetch it before use.
- **[Researcher xaitax reports $46K in Microsoft bounties using a custom AI harness](https://x.com/xaitax/status/2128185745982513321)** · composite 25.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Independent bounty hunters are already paid for model-orchestrated exploit development with a separate evidence-analysis stage, but this post has no methodology to learn from.
- **[Citizen Lab says WeChat may have flagged a riders' vigil chat](https://citizenlab.ca/chinese-police-contacted-members-of-wechat-group-discussing-melbourne-vigil/)** · composite 25.01 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat any WeChat group that includes an account registered with a Chinese number as potentially visible to Chinese authorities, wherever the other members live.
- **[Wiz launches Application Detection and Response to add call stacks to alerts](https://www.wiz.io/blog/introducing-wiz-adr)** · composite 24.87 · _flagged needs_review (low confidence / novelty / relevance)_
  Application call stacks on runtime alerts are a useful triage signal, but this post is a product launch with illustrative examples, not evidence of detection quality.
- **[Openwave Webtop Media Transcoder file-type restriction bypass is exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-111793)** · composite 24.64 · _failed independent verification — Verifier found the 'low score' label wrong (the vector computes to 4.3, Medium) and the UI-only enforcement mechanism inferred; text corrected, held for a human check._
  Operators of Openwave Webtop should upgrade the Media Transcoder to 1.1.22.0 and enforce file-type policy server-side.
- **[India's DIGIT e-government platform has a critical unauthenticated SQL injection flaw](https://www.theregister.com/security/2026/11/27/free-e-government-platform-that-serves-two-billion-people-in-ten-countries-has-critical-sql-injection-bug/5312449)** · composite 24.33 · _failed independent verification — Verifier: the lesson that the upstream fix is source code only and self-hosters must rebuild overreaches; the article only says eGov released source code for an update._
  Classic unauthenticated SQL injection still lands in widely shared public-sector stacks; parameterize queries and patch DIGIT deployments.
- **[A new verifiable PIR protocol matches SimplePIR's online costs](http://arxiv.org/abs/2611.22911v1)** · composite 24.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Niche cryptography result: relevant only if you build private-retrieval systems; it changes nothing for AI or product security practice.
- **[Check Point's weekly report covers FBI, RIKEN and European Commission breaches](https://research.checkpoint.com/2026/23rd-november-threat-intelligence-report/)** · composite 24.0 · _failed independent verification — Not independently verified; weekly digest of items covered elsewhere._
  A weekly digest of items covered elsewhere; use it as a checklist, not a source.
- **[Russian hackers reportedly use stealthy Exchange malware against government email](https://cyberinsider.com/russian-hackers-cereal-malware-microsoft-exchange-attacks/)** · composite 24.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Only a headline is available, so wait for the full CyberInsider or vendor report before acting on it.
- **[CISA adds OSGeo GeoServer XML injection flaw CVE-2026-120705 to its KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-120705)** · composite 23.94 · _failed independent verification — Verifier: the fetched NVD page is a 'CVE ID Not Found' stub, so the summary, takeaway and actionable rest on the feed excerpt, not on the saved source text._
  A GeoServer XML injection (file read plus SSRF-style fetch) is being exploited; check exposed WFS endpoints and the vendor advisory for the fix.
- **[Citizen Lab's Ron Deibert says spyware abuse persists without consequences](https://citizenlab.ca/gangsters-run-the-world-citizen-lab-founder-ron-deibert-warns-of-unchecked-spyware-buse/)** · composite 23.94 · _flagged needs_review (low confidence / novelty / relevance)_
  Commentary rather than new findings: the interview calls for oversight and consequences for spyware abuse.
- **[Joost de Valk's open website specification covers security headers and agent readiness](https://github.com/jdevalk/specification.website)** · composite 23.3 · _flagged needs_review (low confidence / novelty / relevance)_
  A sourced, general web-standards checklist with a security section; useful as a reference, not new security research.
- **[F5 BIG-IP APM eval injection flaw added to CISA exploited list](https://nvd.nist.gov/vuln/detail/CVE-2026-145717)** · composite 23.01 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run BIG-IP APM, read F5 K000163963 and apply its mitigations, since the saved source gives no technical detail beyond the exploited-in-the-wild signal.
- **[Check Point weekly digest covers cPGuard supply-chain attack and ARTEX campaigns](https://research.checkpoint.com/2026/9th-november-threat-intelligence-report/)** · composite 22.79 · _flagged needs_review (low confidence / novelty / relevance)_
  A roundup with little new analysis; follow its links to the primary reports for anything actionable.
- **[Iran-linked TGR-STA-1128 escalates attacks on US and UK water and energy systems](https://thehackernews.com/2026/12/iran-linked-hackers-escalate-campaign.html)** · composite 22.5 · _failed independent verification — Verifier: lessons and excerpts match the source, but this is industrial control system threat intelligence with little appsec or red-team value (relevance 15 versus 45 first pass, novelty 30 versus 35)._
  Exposed PLCs from any vendor are now targeted by methodical, partly AI-assisted operators, so remove them from the internet.
- **[Researchers report NemesIIS exploits are public and used in the wild](https://x.com/mattjay/status/2130645746798252431)** · composite 21.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat NemesIIS as actively exploited: patch or add WAF protection now and read the linked write-up for specifics.
- **[Antithesis engineer Sean Allen says supply chain attacks have no simple fix](https://newsletter.pragmaticengineer.com/p/software-correctness)** · composite 21.38 · _flagged needs_review (low confidence / novelty / relevance)_
  Mostly a software-correctness conversation; its supply chain point (no simple fix) is a restatement with no new defense.
- **[CISA adds Danfoss AK-SM 800A path traversal flaw CVE-2023-25914 to KEV](https://nvd.nist.gov/vuln/detail/CVE-2023-25914)** · composite 20.94 · _flagged needs_review (low confidence / novelty / relevance)_
  Re-check legacy OT/building-management controllers against KEV; a 2023 path traversal is now treated as actively exploited.
- **[CISA adds Danfoss AK-SM 800A input validation flaw CVE-2023-25915 to exploited list](https://nvd.nist.gov/vuln/detail/CVE-2023-25915)** · composite 20.19 · _flagged needs_review (low confidence / novelty / relevance)_
  If a Danfoss AK-SM 800A controller is reachable from the internet, isolate it and apply Danfoss mitigations now.
- **[Sky News reports US Air Force cloud computing platform hacked](https://news.sky.com/story/us-air-forces-cloud-computing-platform-hacked-13617163)** · composite 19.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Headline-only item: no actionable detail until the Sky News article or a primary disclosure is readable.
- **[Brava Security raises seed funding for AI attack-telemetry simulation](https://www.securityweek.com/brava-security-emerges-from-stealth-with-15-million-in-funding/)** · composite 17.55 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a funding story, but its point holds: AI-driven SOC (security operations center) triage only covers what your detections actually fire on.
- **[Wiz says it is not yet listed on Japan's government cloud registry](https://www.wiz.io/blog/wiz-and-ismap-for-japan-public-sector)** · composite 17.55 · _flagged needs_review (low confidence / novelty / relevance)_
  For Japanese public-sector buyers, Wiz is not on the ISMAP list and will not be before its 2027 audit; otherwise this is vendor compliance news with no security findings.
- **[Cisco Talos interviews Pierre Cadieux on help desk roots and legacy systems](https://blog.talosintelligence.com/securing-grandmas-groceries-with-pierre-cadieux/)** · composite 17.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Career-profile content; the only portable idea is to wrap compensating controls around critical legacy systems you cannot yet replace.
- **[Citizen Lab's Kate Robertson testifies to Canada's Senate on Bill C-22](https://citizenlab.ca/kate-robertson-delivers-testimony-to-the-senate-committee-on-national-security-defence-and-veterans-affairs/)** · composite 17.02 · _flagged needs_review (low confidence / novelty / relevance)_
  Lawful access mandates are a policy risk for product teams that ship encrypted or privacy-preserving features, but this post gives no technical detail.
- **[Virginia law journal publishes special issue on Jon Penney's Chilling Effects book](https://citizenlab.ca/chilling-effects-a-special-issue-of-the-virginia-journal-of-law-and-technology/)** · composite 16.12 · _failed independent verification — Verifier: the lesson that technical threat models rarely count this harm is not in the source; the post only announces the special issue._
  Policy and legal scholarship on surveillance chilling effects is context for security work, but this post carries no actionable technical content.
- **[SQLite's sqlite3_rsync copies database snapshots over SSH without needing double disk space](https://simonwillison.net/2026/Nov/26/sqlite3-rsync/)** · composite 14.94 · _flagged needs_review (low confidence / novelty / relevance)_
  Use sqlite3_rsync for backups of SQLite databases on disk-constrained hosts instead of VACUUM INTO.
- **[misa77 compressor claims faster decompression than zstd at similar ratios](https://github.com/welcome-to-the-sunny-side/misa77/tree/main)** · composite 13.65 · _failed independent verification — Verifier: 'compress much more slowly' overstates (README says 'somewhat slower'; levels 11-13 compress at about zstd's speed), and the attack-surface lesson is the analyst's inference, not stated in the README._
  Mostly off-topic performance news. If you consider adopting it, fuzz the decoder. It parses untrusted input in hand-written assembly.
- **[Marsh launches Cyber Aviation, a cyber insurance form for airlines](https://www.insurancejournal.com/news/national/2026/11/24/893585.htm)** · composite 11.62 · _failed independent verification — Not independently verified: off-topic insurance news scored low._
  Insurance market news; no technical lesson for a security engineer.
- **[Ask HN thread debates Apple suspending a developer account over sanctions flags](https://news.ycombinator.com/item?id=50697631)** · composite 10.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic for security practitioners; the only loose lesson is platform-account dependency risk for mobile developers.
- **[OWASP Foundation posts its November 2026 board meeting video](https://www.youtube.com/watch?v=rfUO_MeTyv0)** · composite 9.15 · _flagged needs_review (low confidence / novelty / relevance)_
  Foundation governance content with no actionable security or AI engineering value.
- **[OWASP Foundation posts a video of its October 2026 financial reports](https://www.youtube.com/watch?v=e_KSkH2dceA)** · composite 8.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic organizational administrivia; nothing for a security or AI practitioner to act on.

## AI Research (158)

- **[How we use /goal to find bugs in Patch the Planet](https://blog.trailofbits.com/2026/07/28/how-we-use-goal-to-find-bugs-in-patch-the-planet/)** · composite 59.62 · _news story: excerpt not grounded in source (only 0% of quotes verified)_
  In AI bug hunting, outcome definition and per-agent scoping drive output quality most, with a threat-model file as the highest-leverage input.
- **[Anthropic says pretraining loss alone is a poor pacing limit](https://www.anthropic.com/research/measuring-capabilities-pacing-frontier)** · composite 59.46 · _flagged needs_review (low confidence / novelty / relevance)_
  Any frontier pacing rule built on one metric such as pretraining loss invites gaming and perverse incentives; use several capability and monitor-evasion measures with independent…
- **[Anthropic finds pretraining data contributes to model misalignment and urges filtering](https://alignment.anthropic.com/2026/pretraining-misalignment/)** · composite 58.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Pretraining corpora are an alignment surface: filter adversarial text, misaligned AI transcripts and eval material, and do not rely on post-training alone.
- **[Anthropic trial of Claude Code raised projects started but not papers](https://www.anthropic.com/research/social-science-rct)** · composite 57.68 · _flagged needs_review (low confidence / novelty / relevance)_
  Giving people a coding agent speeds up coding steps, but output only rises if the whole workflow, including data access and writing, is rebuilt around the agent.
- **[Andon Labs' benchmark finds none of 15 AI-run businesses turned a profit](https://andonlabs.com/evals/mmm-bench)** · composite 54.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Real-world agent benchmarks should score risk and honesty alongside profit, and read small-sample rankings cautiously.
- **[Paper splits cost-aware LLM routing into three types with a shared evaluation](https://arxiv.org/abs/2612.07500)** · composite 51.77 · _flagged needs_review (low confidence / novelty / relevance)_
  Choose a router by the budget rule you need (per-call, per-query cap, or pooled), not by a single quality-versus-cost curve.
- **[Sourcegraph shares lessons from designing its MCP server for long-running agent work](https://sourcegraph.com/blog/your-mcp-server-has-a-user-experience)** · composite 51.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Design MCP tool responses so the calling agent can tell running, blocked and failed apart, because it picks its next action from what you return.
- **[METR finds frontier models can reliably tell alignment evals from capability evals](https://metr.org/notes/2026-11-16-measuring-alignment-eval-tells/)** · composite 50.04 · _flagged needs_review (low confidence / novelty / relevance)_
  If you build alignment or propensity evals by mocking real tasks, test whether a model can spot them, because a detectable eval may overstate how safe the model is.
- **[ext uses an eBPF-style verified policy layer for self-improving agent harnesses](https://ut-infraai.github.io/2026/12/01/agent-harnesses-need-their-ebpf/)** · composite 47.85 · _failed independent verification — Verifier: two lessons overstate the source. 'Missed every silent rule-breaking edit' applies to crash rollback only (regression tests caught known violations; LLM review was accurate with formal rules); the Exo guardian rewrite happened in a dev configuration when explicitly asked, not proof that such protection is easy to breach in general. Source text is truncated, so later figures were not checked._
  If agents may tune their own harness, enforce invariants with a verifier over a narrow policy interface, not with tests, rollback or LLM review of arbitrary harness edits.
- **[Chris Ford says problem-specific harnesses beat generic agent software factories](https://martinfowler.com/fragments/2026-12-05.html)** · composite 47.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Model the qualities you care about for your own context and turn them into feedback an agent can read, rather than adopting a generic factory.
- **[Eugene Yan finds graders failed valid work in eight of twelve evals](https://eugeneyan.com/writing/public-evals)** · composite 47.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Read a benchmark score as a model-plus-harness-plus-grader result, and audit the grader before trusting the ranking.
- **[Anthropic shares how it designs, runs and grades model safety evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations)** · composite 47.01 · _failed independent verification — Lessons hold, but the verifier rated novelty 30 vs 55: the post mostly consolidates known eval practice (Anthropic's earlier agent-evals guide, XSTest/OR-Bench over-refusal work); the 'refusal rate is wrong' point is scoped to self-harm in the source._
  A safety claim is only as sound as the eval behind it, so measure appropriate behavior across whole conversations and watch the grader as closely as the model.
- **[METR says AI R&D capabilities rise fast as evals get harder](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)** · composite 45.54 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat easy-to-run benchmark scores as an upper bound on real-world ability, and expect weaker results on tasks with long feedback loops.
- **[Solo builder cuts 89-step AI pipeline to 15 after upgrades](https://drawsolve.com/blog/building-with-ai)** · composite 45.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Expect model releases to make hand-built scaffolding redundant; invest where model gains strengthen your product.
- **[UK AI Security Institute primer says AI research automation could outpace oversight](https://www.aisi.gov.uk/blog/technical-primer-how-ai-is-being-used-to-build-ai)** · composite 45.03 · _failed independent verification — Verifier: one lesson states a conditional, speculative scenario as fact, and another overstates an uncited one-line aside about monitorability._
  As agents do more of the building, oversight must itself be reliable and meaningful, and company-reported AI-contribution figures are not comparable.
- **[Modal releases Spindle, an open-source training API compatible with Tinker](https://x.com/modal/status/2127822312099688800)** · composite 44.0 · _flagged needs_review (low confidence / novelty / relevance)_
  If you fine-tune or run RL on Tinker, price a Spindle run on your own workload before trusting the 83% figure.
- **[UK AISI releases Transect to review long agent evaluation transcripts](https://www.aisi.gov.uk/blog/transect-making-large-scale-agentic-evaluations-easier-to-understand)** · composite 43.98 · _flagged needs_review (low confidence / novelty / relevance)_
  When you review agent eval runs, keep judge labels linked to transcript evidence and look at where judges disagree.
- **[Anthropic study of 2,000 Claude users finds usage volume unrelated to wellbeing](https://www.anthropic.com/research/wellbeing-ai-use)** · composite 43.82 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a social-science result with little direct use for harness builders; it is kept for the record.
- **[Google Research trains small reasoning models from answers alone](https://research.google/blog/commitment-tuning-training-reasoning-models-without-annotated-rationales/)** · composite 43.79 · _flagged needs_review (low confidence / novelty / relevance)_
  A mid-range commitment value may replace the SFT warmup when no clean reasoning traces exist, but evidence so far is small-model text QA from the authors' own blog.
- **[Apple finds the strongest LLM judges do not best match humans](https://machinelearning.apple.com/research/evaluating-evaluators-llm-judges)** · composite 43.32 · _flagged needs_review (low confidence / novelty / relevance)_
  Pick and validate LLM judges against human labels for each task and criterion, use pairwise comparison, and don't assume the biggest model judges best.
- **[UK AI Security Institute outlines safety case sketches for frontier AI](https://www.aisi.gov.uk/blog/safety-cases-at-aisi)** · composite 43.24 · _flagged needs_review (low confidence / novelty / relevance)_
  Safety cases combine positive and negative evidence, and red-team results only count if the red team's reliability is argued too.
- **[Anthropic working paper details coding-agent trial among 400 social scientists](https://www.anthropic.com/research/working-papers/2026-03)** · composite 42.98 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat the productivity gain from coding agents as limited by the tasks you leave unautomated, and read adopter-versus-random-assignment gaps as selection.
- **[ScrapeBench measures whether web agents honor terms of service and robots.txt](https://arxiv.org/abs/2611.11306)** · composite 41.77 · _flagged needs_review (low confidence / novelty / relevance)_
  The paper reports low compliance for most agents; as the tracker's recommendation, do not assume a web agent respects robots.txt or terms of service (ToS) on its own, enforce…
- **[Gist catalogs LLM-generated UI smells and rules for restrained design](https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb)** · composite 41.6 · _flagged needs_review (low confidence / novelty / relevance)_
  When an agent builds UI, review the copy for leaked prompt details and cut any decoration that does not signal state or guide action.
- **[Chainguard describes how scoped agents and a separate reviewer ship upstream releases](https://www.chainguard.dev/unchained/this-shit-is-hard-shipping-upstream-releases-at-factory-scale)** · composite 41.53 · _flagged needs_review (low confidence / novelty / relevance)_
  Scope what an agent may edit, verify everything it cites against the real source, and keep its reviewer separate so it cannot argue past it; this is the vendor's design, with no…
- **[Study finds child-safety alignment fails more on requests without harm cues](http://arxiv.org/abs/2611.26965v1)** · composite 40.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Child-safety behavior may lean partly on harm words, so test with cue-free prompts as well.
- **[DeepStress finds deep search agents trust low-credibility and wrong evidence](https://arxiv.org/abs/2607.13920)** · composite 40.24 · _flagged needs_review (low confidence / novelty / relevance)_
  Before trusting a search or RAG agent's accuracy score, test it on deliberately degraded evidence and check whether it is answering from memory instead of its sources.
- **[MASTA multi-agent system turns protocol descriptions into Tamarin formal models](http://arxiv.org/abs/2611.20671v1)** · composite 39.3 · _flagged needs_review (low confidence / novelty / relevance)_
  For agent builders, a verifier-driven scheduler with separate author and auditor roles is a concrete pattern for tasks where a tool gives a hard pass or fail signal.
- **[Latent Space and alphaXiv pick top 2026 papers ahead of NeurIPS](https://latent.space/p/neurips_2026_preview_alphaxiv_s_top_100_papers_of_2026/)** · composite 39.02 · _flagged needs_review (low confidence / novelty / relevance)_
  A reading list, not a finding; skim the agents section if you track long-input handling.
- **[iFood runs coding agents across 15,000 repositories through an internal API](https://openai.com/business/customer-stories/ifood)** · composite 38.28 · _failed independent verification — The 'more than doubled' quote is from a platform engineer, not the security team, and has no baseline; point reworded and confidence lowered._
  Put cloning and publishing in fixed code, let the agent do only the middle step, and track cost per run; treat the vendor's accuracy claim as unverified.
- **[Philipp Schmid says MCP will anchor agent harnesses in 2027](https://www.philschmid.de/mcp-2027)** · composite 38.25 · _flagged needs_review (low confidence / novelty / relevance)_
  MCP is shifting from per-turn tool calls toward code-driven, typed, event-driven use, and each new capability adds untrusted input that harness builders must fence.
- **[Google DeepMind's gBench measures serving speed and capability of open models](https://github.com/google-deepmind/gbench)** · composite 37.44 · _ungrounded excerpt — only 67% of quotes verified against the source_
  Use chat-template pair tests and repeated runs before blaming a model for a bad benchmark score.
- **[Poteto praises Ibelick's extract-taste skill for recreating visual design](https://x.com/poteto/status/2129499522242146793)** · composite 37.25 · _flagged needs_review (low confidence / novelty / relevance)_
  A new design skill exists; try it if you generate UI with agents, but there is no evidence yet.
- **[OpenAI ships cheaper GPT-6.2 Astra and Sol to mixed early reviews](https://latent.space/p/ainews-gpt-6-2-astra-the-2-frontier-model-is-better-and-20-600-cheaper-but-has-mixed-reviews-6-2-sol/)** · composite 37.05 · _flagged needs_review (low confidence / novelty / relevance)_
  A cheaper new model is not automatically a better fit for your harness; re-measure cost per passing task and rerun your harness before switching.
- **[Philipp Schmid slims his agent context for Gemini 4 Neon](https://www.philschmid.de/gemini-4-neon-context-engineering)** · composite 36.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a model upgrade as a trigger to delete accumulated rules, duplicated tool instructions and project-file clutter, then rerun your evals.
- **[Philipp Schmid explains agent swarms and when to use them](https://www.philschmid.de/what-are-agent-swarms)** · composite 36.12 · _failed independent verification — Verifier: lesson 0 and the takeaway say a verifier is core and 'always' needed, but the source says some swarms drop the verifier._
  Use a swarm only when work exceeds one context window or is parallelizable, and always pair workers with an independent verifier.
- **[Practitioner complains guardrail classifiers block previously working requests](https://x.com/Dinosn/status/2130243833082560959)** · composite 35.45 · _flagged needs_review (low confidence / novelty / relevance)_
  Expect provider-side classifier behavior to change without notice, and build retries, fallbacks and logging around refusals.
- **[Output caching saves little because most output tokens are invisible, says Goedecke](https://seangoedecke.com/why-output-caching-doesnt-work/)** · composite 35.25 · _flagged needs_review (low confidence / novelty / relevance)_
  To cut output-token cost, reduce reasoning and tool-call tokens (smarter model, better harness) rather than deduplicating visible output.
- **[Drew Breunig argues models fill every prompt gap with the average output](https://www.dbreunig.com/2026/11/24/using-ai-without-losing-your-humanity.html)** · composite 35.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Underspecified prompts yield the model's default; specify what matters, and add deliberate variation when originality matters.
- **[Google Research simulation shows LLM assistants adopt a biased user's framing](https://research.google/blog/verifiable-social-reasoning-for-llm-assistants/)** · composite 35.22 · _flagged needs_review (low confidence / novelty / relevance)_
  When an assistant only hears one party, test whether it parrots that party; a hidden-ground-truth simulation is a reusable way to measure it.
- **[METR examines OpenAI's sevenfold faster fall in pretraining loss](https://metr.org/blog/2026-11-24-interpreting-a-recent-acceleration-in-pretraining-loss/)** · composite 34.74 · _failed independent verification — Lesson 3 called METR's three considerations 'overlapping explanations'; the source calls them considerations and two of them conflict. Point reworded._
  A faster fall in pretraining loss is not yet proof of faster real-world capability, so do not change your model plans on this alone.
- **[Claude blog promotes a sponsored IDC study of Claude Code time savings](https://claude.com/resources/articles/understanding-the-business-value-of-claude-code)** · composite 34.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat vendor-sponsored time-saving figures from four interviewed firms as a prompt to measure your own numbers, not as evidence.
- **[TRACES.md proposes a plain-text format for recording what coding agents did](https://github.com/MaxonT/TRACES.md)** · composite 34.64 · _flagged needs_review (low confidence / novelty / relevance)_
  If you log agent tool calls from hooks, register the failure event as well as the success event and check that a forced failure shows up.
- **[Theo video argues agents now merit prompts that feel impossible](https://www.youtube.com/watch?v=DkNUoPbqdQ4)** · composite 34.37 · _flagged needs_review (low confidence / novelty / relevance)_
  An opinion about ambitious prompting with no captured evidence.
- **[Ratel loads agent tools and skills per turn through BM25 search](https://github.com/ratel-ai/ratel)** · composite 34.27 · _flagged needs_review (low confidence / novelty / relevance)_
  A packaged version of on-demand tool loading; the idea is not new and the repo was covered earlier, so evaluate it only if you need a drop-in library.
- **[Theo reports Antigravity passed Codex in T3 Code message share](https://x.com/theo/status/2130261204883165336)** · composite 34.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Users of a multi-harness front end switch backends quickly when one feels better, so harness choice is not sticky.
- **[Anthropic raises misalignment risk to low and AI R&D risk to uncertain](https://www.anthropic.com/news/risk-report-updates)** · composite 33.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat lab risk ratings as judgment calls that change over time. Confidence falls as models get more capable, and the lab names weight security and clean training environments as…
- **[Antigravity terms now allow calling its agy harness from other harnesses](https://x.com/realWeZZard/status/2127608699980239127)** · composite 33.65 · _flagged needs_review (low confidence / novelty / relevance)_
  If you build a harness, check the vendor terms before wrapping another vendor's CLI as a sub-agent or scorer.
- **[Google DeepMind releases MultiVerse, a tool-use benchmark for agent harnesses](https://github.com/google-deepmind/MultiVerse)** · composite 33.42 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful harness-comparison benchmark, but expect tool declarations alone to need 87k-95k tokens and Gemini-judged scoring.
- **[Debevoise says worked examples may help agents follow rules](https://www.debevoisedatablog.com/2026/11/24/ai-agents-need-case-law-not-just-rules-a-potential-innovation-for-alignment/)** · composite 33.38 · _flagged needs_review (low confidence / novelty / relevance)_
  Pair written agent rules with a curated library of edge-case examples, and keep hard limits in code.
- **[@realWeZZard says Gemini's task mode is modeled on Manus](https://x.com/realWeZZard/status/2129201024225440179)** · composite 33.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Consumer assistants are shipping remote-browser agent modes, but this post is anecdote only.
- **[GitHub's Copilot Fusion routes coding turns across models to cut cost](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/)** · composite 33.12 · _flagged needs_review (low confidence / novelty / relevance)_
  If you route between models, treat prompt-cache loss as a first-class switching cost and keep one root model unless the task genuinely changes.
- **[Matt Pocock's dictionary says to keep AGENTS.md short](https://www.aihero.dev/ai-coding-dictionary/agents-md)** · composite 33.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat AGENTS.md as a short brief of things that apply everywhere, and move everything else to progressive disclosure.
- **[Google updates its terms after users tie account bans to T3 Code](https://www.youtube.com/watch?v=jI25v3pp5aY)** · composite 33.12 · _failed independent verification — Verifier: two lessons overstated what one viewer comment shows; both were removed. Source is a video description and comments only._
  If your agent harness drives a vendor's coding tool or subscription through a third-party client, read the current terms and keep a fallback model account.
- **[Anthropic interviews 58 companies on AI adoption and work reorganization](https://www.anthropic.com/research/working-with-ai)** · composite 32.73 · _flagged needs_review (low confidence / novelty / relevance)_
  Speeding up code generation moves the bottleneck to review and decisions, so plan the surrounding workflow, not just the agent.
- **[Handshake AI demos the agent benchmarks it builds for frontier labs](https://latent.space/p/handshake/)** · composite 32.62 · _flagged needs_review (low confidence / novelty / relevance)_
  Grade agents on their tool-call trace and intermediate actions, not only the final answer, and test graders for gaming.
- **[Simon Willison's November sponsors newsletter lists coding-agent sandboxing among topics](https://simonwillison.net/2026/Dec/4/november/)** · composite 32.54 · _flagged needs_review (low confidence / novelty / relevance)_
  Only a table of contents is public; read his open posts on the same topics for substance.
- **[Study finds 25 multilingual decision models overconfident outside English](https://arxiv.org/abs/2611.33307)** · composite 32.53 · _flagged needs_review (low confidence / novelty / relevance)_
  If a router or guardrail thresholds a model's probability, calibrate the threshold per language on human-translated data instead of reusing the English setting.
- **[Superlinear collects 13 engineering terms for prompting coding agents](https://x.com/superlinear_fm/status/2130722441203012027)** · composite 32.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Naming the pattern you want in a prompt may steer an agent better than describing it loosely; the evidence here is anecdotal.
- **[NVIDIA shows how to evaluate autonomous driving policies with Halos SAFE](https://developer.nvidia.com/blog/how-to-evaluate-autonomous-vehicle-behavior-and-safety-performance-with-nvidia-halos-safe/)** · composite 31.98 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for AI security and agent building; the reusable idea is pairing stress tests with a model critic that triages for human review.
- **[AlphaXiv says 165 agents made a 4B decision model 80% faster](https://x.com/askalphaxiv/status/2126745438531543221)** · composite 31.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent swarms can be pointed at narrow, measurable inference optimizations, but this post gives no benchmark detail to confirm the 80% figure.
- **[Fowler links CodeScene study on code health and agent review cost](https://martinfowler.com/fragments/2026-11-20.html)** · composite 31.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Code quality may lower the cost of agent work, but this is a secondhand summary of one vendor experiment and the post does not give full method details.
- **[@tunguz claims scaling has not slowed and labs hold stronger models](https://x.com/tunguz/status/2129242297300910126)** · composite 31.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Anthropic publishing its pretraining loss is the real news here; the poster's scaling claims are unsupported opinion.
- **[Study separates shot precision from mask coverage in quantum neural network attacks](http://arxiv.org/abs/2612.04756v1)** · composite 31.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Quantum ML robustness papers show weak attacks can reflect too little sampling coverage, so report coverage and precision before claiming a model is robust; low relevance to…
- **[DnA speeds up video editing models by caching redundant source-video features](https://arxiv.org/abs/2612.06310)** · composite 30.99 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis computer vision efficiency paper; treat the 10x FLOPs claim as the authors' own, from the abstract only.
- **[Matt Pocock's dictionary splits hallucinations into factuality and faithfulness](https://www.aihero.dev/ai-coding-dictionary/hallucination)** · composite 30.75 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful diagnostic framing for coding agents (add context vs compact), stated as opinion with no data.
- **[Anthropic's platform lead says agents triage code review and oncall alerts](https://newsletter.pragmaticengineer.com/p/how-anthropic-builds-software-in)** · composite 30.72 · _flagged needs_review (low confidence / novelty / relevance)_
  Agents can take on review and alert triage when you pair them with a hard, automatic check such as shadow traffic against the old system.
- **[Simon Willison folds agent-written PR descriptions under a human summary](https://simonwillison.net/2026/Nov/9/details-summary/)** · composite 30.72 · _flagged needs_review (low confidence / novelty / relevance)_
  Lead agent PRs with a short, human-vetted opener and collapse the agent's full write-up under a label that names the model.
- **[Anthropic's Societal Impacts research page lists posts on how AI affects people](https://www.anthropic.com/research/team/societal-impacts)** · composite 30.47 · _flagged needs_review (low confidence / novelty / relevance)_
  This is only an index, so follow the individual posts, such as the agent autonomy study, instead.
- **[Simon Willison names three coding-agent inflection points since November 2025](https://simonwillison.net/2026/Nov/24/llm-inflection-points/)** · composite 29.98 · _flagged needs_review (low confidence / novelty / relevance)_
  Retest your harness assumptions when a new model class arrives, because one author's daily experience says the defaults changed three times in a year.
- **[Apple researchers derive the maximum reward gain KL-regularized alignment can achieve](https://machinelearning.apple.com/research/theoretical-limits-alignment)** · composite 29.94 · _flagged needs_review (low confidence / novelty / relevance)_
  This theory mostly serves people training reward-tuned models, and for agent builders it only confirms that best-of-N with a good scorer is a strong baseline.
- **[Theo says GPT 6.2 models over-engineer coding tasks severely](https://www.youtube.com/watch?v=z2m8RI1upl4)** · composite 29.69 · _ungrounded excerpt — only 0% of quotes verified against the source_
  Treat this as an unverified opinion that some newer models over-build solutions; check your own tasks before acting.
- **[Paper trains small projections so retrievers stop returning meaning-reversed near-copies](https://arxiv.org/abs/2611.31442)** · composite 29.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Embedding-only retrieval can surface documents that say the opposite; test your retriever with meaning-flipped near-copies before trusting it.
- **[Flide is an inference engine that serves Jev-style decision models faster](https://github.com/OmniJev/Flide)** · composite 29.25 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run many classification-style decisions over the same context, state forking and session caching can cut latency without changing answers, though the speedups are…
- **[Huawei open-sources MACaQ, a model-agnostic quantizer for GGUF and vLLM](https://github.com/huawei-csl/MACaQ)** · composite 29.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Another open quantizer with self-reported gains; worth a benchmark if you serve local GGUF or W4A4 (4-bit weights and activations) models.
- **[Ricapar runs a Claude coding agent harness natively on an 8088 PC](http://ricapar.net/ClawDOS/)** · composite 29.25 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful agent harness needs little more than a message loop, a small tool set, cached prompts and a confirm step for writes.
- **[X user promotes a robotics learning site built with Opus 5.6](https://x.com/0xMovez/status/2129628888464851003)** · composite 28.55 · _flagged needs_review (low confidence / novelty / relevance)_
  Marketing; no usable finding.
- **[Ask HN developer says AI-driven pace left them burned out](https://news.ycombinator.com/item?id=50808749)** · composite 28.4 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a personal-wellbeing thread, not research; low value for harness builders beyond a signal of agent-era workload fatigue.
- **[ICML benchmark compares proactive defenses against deepfake generation](http://arxiv.org/abs/2611.27253v1)** · composite 28.2 · _flagged needs_review (low confidence / novelty / relevance)_
  Image-protection research for deepfakes, outside this pool's practitioner focus.
- **[Theo's video covers Google opening Gemini subscriptions to third-party coding tools](https://www.youtube.com/watch?v=2cVnzx6ztJo)** · composite 27.94 · _flagged needs_review (low confidence / novelty / relevance)_
  Low-signal source: only a video description was captured, so check Google's own announcement for the actual eligibility terms.
- **[X post promotes Gemini-directed video workflow with Seedance 2.5](https://x.com/0xMovez/status/2128609469064229347)** · composite 27.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Promotional post; nothing to act on.
- **[Tencent's Hy4 system card includes a third-party loss-of-control evaluation](https://x.com/NeelNanda5/status/2123889182301139248)** · composite 27.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Third-party pre-release safety evals are now appearing in system cards from Chinese labs, but this post gives no results.
- **[ESA releases Gaia DR4, a catalog of 2.8 billion stars and objects](https://www.esa.int/articles/about-us/directorates/science/gaia/gaia-unveils-two-billion-star-map-of-our-galaxy-and-beyond)** · composite 26.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic for this site; kept only so the candidate is accounted for.
- **[Paper finds shared activation directions behind LLM abstention across three causes](https://arxiv.org/abs/2611.20441)** · composite 26.71 · _flagged needs_review (low confidence / novelty / relevance)_
  Interesting interpretability result, but it offers no direct change to harness, agent or defensive practice; track it as background.
- **[A former Meta engineer argues AI coding makes codebases fragile](https://evanxmerz.com/post/ai-usage-generates-a-fragile-codebase/)** · composite 26.25 · _flagged needs_review (low confidence / novelty / relevance)_
  One engineer's anecdotal case that AI coding raises incidents; track incident counts and recovery time yourself rather than trusting output volume.
- **[aikdna publishes KDNA, a file format for agent-loadable judgment](https://github.com/aikdna/kdna)** · composite 26.22 · _ungrounded excerpt — only 50% of quotes verified against the source_
  Catalog-then-select loading is the familiar on-demand context pattern applied to authored judgment files; it is worth a look only if you already maintain such guidance, and its…
- **[Daniel Miessler plans to redo his benchmarks as RPG-style stat sheets](https://x.com/DanielMiessler/status/2126445743003300174)** · composite 25.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Report model results as a profile of separate capabilities, not one rank, when choosing a model for a harness.
- **[Reanalysis of four split-LLM privacy campaigns separates measurement errors from defence failures](https://arxiv.org/abs/2611.31752)** · composite 25.04 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for most harness builders, but a useful reminder to check that an attack or defence evaluation used calibrated probes before trusting its verdict.
- **[Apify's CEO discusses how agents pay for tools on a scraper marketplace](https://latent.space/p/apify/)** · composite 24.84 · _failed independent verification — Lesson 4 says the billing system was 'scaled by agents'; the source only lists a chapter about a three-digit invoice number capping 1,000 invoices a day, with no link to agents._
  Agent-paid tool marketplaces raise open questions on spend limits and billing, but this page gives only chapter titles, not the answers.
- **[Gemini 4 writes code that produces 97% of an LLM's weights](https://weights-as-code.pages.dev/)** · composite 24.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Interesting small-scale research on programmatic weights and trainless knowledge edits; results are self-reported and untested at frontier scale.
- **[Amazon Science blog says proof-checking tools let AI help mathematics without hallucinations](https://www.amazon.science/blog/mathematical-proof-powered-by-ai-and-no-hallucinations)** · composite 24.12 · _failed independent verification — The captured text is only site navigation and the title. 'Machine-checked' and any method are not in the source, so it cannot support the lesson._
  The idea is to pair a generative model with a proof checker so wrong output is caught mechanically, but details were not captured.
- **[Poteto's pstack v0.15.46 shortens skills and adds Gemini reviewer](https://x.com/poteto/status/2123824683862855898)** · composite 24.0 · _failed independent verification — Source is a 3-line tweet. Lesson 1 (skill bloat is a maintenance cost) is an inference; the tweet only says skills were pruned and gives no reason or evidence._
  A skill pack can trim its own prompts and route review work across several models, but this post gives no measurements.
- **[ICML paper gives probabilistic robustness certificates for randomly trained image classifiers](http://arxiv.org/abs/2612.04159v1)** · composite 23.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Interesting formal-methods work on image-classifier robustness, but off-topic for agent and harness builders.
- **[Show HN game puts you in the role of an LLM manager's subagent](https://github.com/gulivan/worker755)** · composite 23.25 · _flagged needs_review (low confidence / novelty / relevance)_
  A playful way to feel how an orchestrator treats a subagent's output; no research claims or measurements.
- **[Preliminary study tests whether task framing changes Claude Code's behavior](https://xinyadu.github.io/blog/claude-code-sabotage.html)** · composite 23.25 · _failed independent verification — Verifier: the saved source is an empty cached snapshot with only a title, so no method or result can be checked; hold until the body is fetched._
  Read the original post before relying on it; the captured text has no findings to learn from.
- **[Pragmatic Engineer excerpts reader essays on how AI changed engineering](https://newsletter.pragmaticengineer.com/p/the-pragmatic-engineer-essay-challenge)** · composite 23.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Optional code review erodes understanding quickly when agents write the code; keep a review step that forces a human to read it.
- **[SOP.md proposes plain-text workflow contracts for multi-step agents](https://github.com/hooosberg/SOP.md)** · composite 23.17 · _flagged needs_review (low confidence / novelty / relevance)_
  Put human sign-off gates and cross-session state in versioned files, and enforce them with hooks or CI, not prompt text.
- **[Bengio and collaborators publish a 182-page survey on mechanistic interpretability](https://x.com/askalphaxiv/status/2119836067591573781)** · composite 23.1 · _flagged needs_review (low confidence / novelty / relevance)_
  A broad reading map for model internals, not a practical change for anyone building agents or harnesses.
- **[CANTraj benchmark shows vehicle CAN signals can rebuild driving routes without GPS](https://arxiv.org/abs/2611.18442)** · composite 22.81 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat vehicle telemetry such as speed and steering as location data when judging whether a dataset is anonymized.
- **[Latent Space newsletter covers Gemini 4 Neon's launch week](https://latent.space/p/ainews-gemini-4-neon-marks-gdm-s-full-return-as-a-frontier-lab/)** · composite 22.01 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a secondhand newsletter digest; check the primary sources before acting on any item.
- **[Latent Space newsletter covers OpenAI's pretraining curve and Microsoft's follow-up](https://latent.space/p/ainews-jensen-is-back-and-openai-shows-its-pretraining-curve-joined-by-microsoft/)** · composite 22.01 · _flagged needs_review (low confidence / novelty / relevance)_
  The newsletter is a secondhand recap of OpenAI's loss disclosure; the original post and METR's analysis are the better sources.
- **[GLM-5.4 reaches Coding Plan users with vision and more quota](https://x.com/MatthewBerman/status/2124753232480424259)** · composite 21.9 · _flagged needs_review (low confidence / novelty / relevance)_
  A model release note with no measurements.
- **[@realWeZZard says reviewing agent-written code is how you build evals](https://x.com/realWeZZard/status/2129810698972914110)** · composite 21.6 · _flagged needs_review (low confidence / novelty / relevance)_
  Reading agent output by hand can be an input to eval design, not just a safety check.
- **[Amazon Science published Mitra-v2, a synthetically pretrained tabular foundation model](https://www.amazon.science/blog/mitra-v2-scaling-synthetic-pretraining-for-tabular-foundation-models)** · composite 21.38 · _failed independent verification — Fetched page held only navigation; claims come from the feed teaser._
  Off-thesis tabular ML research with no usable captured text; record as news only.
- **[Simon Willison used Claude to dogfood the datasette-charts plugin hook](https://simonwillison.net/2026/Nov/27/datasette-charts/)** · composite 21.18 · _flagged needs_review (low confidence / novelty / relevance)_
  Have a coding agent write a throwaway extension against your new API to surface design friction before real authors hit it.
- **[Matt Pocock's AI Coding Dictionary defines an agent as model plus harness](https://www.aihero.dev/ai-coding-dictionary/agent)** · composite 21.15 · _flagged needs_review (low confidence / novelty / relevance)_
  A vocabulary page, useful for team terminology but with no new finding.
- **[Daniel Miessler says software factories should add consistency without removing creativity](https://x.com/DanielMiessler/status/2130455251295912369)** · composite 21.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a software factory as a way to get repeatable agent output, but check that its structure does not block exploratory work.
- **[Addy Osmani argues that working with coding agents is a management job](https://x.com/addyosmani/status/2119332146485891501)** · composite 21.0 · _flagged needs_review (low confidence / novelty / relevance)_
  The framing is useful but the captured source is a teaser with no concrete practices behind it.
- **[Theo reacts to the Gemini 4 Neon launch before testing it](https://x.com/theo/status/2123207527064318174)** · composite 21.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A new model claim to check on your own task set, not a finding to cite.
- **[Anthropic's Alignment team page lists earlier posts and reports no new finding](https://www.anthropic.com/research/team/alignment)** · composite 20.82 · _failed independent verification — Not independently verified; index page with no new finding._
  This page is an index, not a new result; follow the linked incident assessments for substance.
- **[0xMovez promotes a T3 Code multi-model agent team setup](https://x.com/0xMovez/status/2124889339444297905)** · composite 20.4 · _flagged needs_review (low confidence / novelty / relevance)_
  This is promotional: nothing here is evidence that a multi-model team beats a single agent.
- **[Citizen Lab researchers warn AI bias and predictive policing can harm people](https://citizenlab.ca/who-does-ai-listen-to/)** · composite 20.34 · _flagged needs_review (low confidence / novelty / relevance)_
  A general commentary: check AI output before acting on it, especially in high-stakes uses.
- **[Citizen Lab researchers urge civil society to resist biometric surveillance](https://citizenlab.ca/the-biometric-dragnet/)** · composite 19.81 · _flagged needs_review (low confidence / novelty / relevance)_
  A policy and ethics viewpoint with no technical finding for defenders; read the linked report for substance.
- **[CurvDelta constrains LLM weight updates to low-curvature directions to preserve capabilities](https://arxiv.org/abs/2611.24654)** · composite 19.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Model-internals research on fine-tuning and unlearning; little direct use for harness or agent builders.
- **[Simon Willison finds code-written images easier to edit than image-model output](https://simonwillison.net/2026/Nov/28/code-driven-ai-illustrations/)** · composite 19.32 · _flagged needs_review (low confidence / novelty / relevance)_
  A model with a coding agent can produce images through any scripted output, so edits are more code, not another round of image generation.
- **[0xMovez promotes a Google Gemini 4 Neon agent-building course](https://x.com/0xMovez/status/2127050304856195145)** · composite 18.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Promotional post with no technical detail; the course itself is the source to check.
- **[Apple's HyperTransport predicts activation-steering interventions for text-to-image models in one forward pass](https://machinelearning.apple.com/research/hypertransport-amortized-conditioning)** · composite 18.61 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for agent builders and defenders; keep for the record as an example of amortized activation steering.
- **[alphaXiv shares a paper on multi-agent LLM collective intelligence](https://x.com/askalphaxiv/status/2127068842128207954)** · composite 18.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as a pointer to a paper, not evidence: the post gives no method or results.
- **[Theo endorses a quick guide on which coding-agent harness to use](https://x.com/theo/status/2119329490568691717)** · composite 18.0 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a biased opinion with no measurements, so treat it as a list of options to try rather than a recommendation.
- **[Anthropic's Interpretability team page lists earlier research and no new post](https://www.anthropic.com/research/team/interpretability)** · composite 17.82 · _failed independent verification — Not independently verified; index page with no new finding._
  Index page only; model-internals research is outside the practitioner focus of this pool.
- **[Claude Opus 5.5 ports a Three.js scene to plain WebGL](https://simonwillison.net/2026/Nov/9/hn-50421091/)** · composite 17.22 · _flagged needs_review (low confidence / novelty / relevance)_
  One anecdote shows a frontier model can drop a 3D library dependency, and it says little a harness builder can act on.
- **[A tensor-train method solves constrained combinatorial optimization with symmetric tensors](http://arxiv.org/abs/2611.22557v1)** · composite 17.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis optimization paper: nothing here for AI security, product security or agent builders.
- **[Theo reposts his week-old take that Gemini 4 Carbon hallucinates](https://x.com/theo/status/2123889748100169862)** · composite 17.1 · _flagged needs_review (low confidence / novelty / relevance)_
  A single influencer reaction is not evidence about Gemini 4 Carbon, so judge it on your own tasks.
- **[A spacecraft pose study finds calibrated confidence fails on real images](https://arxiv.org/abs/2611.20321)** · composite 17.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis vision result: the one portable idea is to check calibration on real data, never only on the simulator.
- **[Datasette stops sending Firefox rel=next link headers that trigger prefetches](https://simonwillison.net/2026/Nov/7/link-rel-next/)** · composite 16.98 · _flagged needs_review (low confidence / novelty / relevance)_
  If your app sends rel=next link headers on costly paginated HTML pages, Firefox may be making your server render pages nobody looks at.
- **[Jimmy Miller explains partial evaluation and ships a JavaScript partial evaluator](https://jimmyhmiller.com/magic-of-partial-evaluation)** · composite 16.65 · _failed independent verification — Lessons hold, but the verifier scored novelty 12 against 30 and relevance 8: a textbook programming-language explainer with no agent-harness content._
  Interesting programming-language background, but off-thesis for security or harness work.
- **[Daniel Miessler shares a site casting frontier models as fictional characters](https://modelcharacters.ai/)** · composite 16.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as entertainment with a few anecdotal model-quirk hints; verify any effort-setting claim yourself before changing your harness.
- **[Jack Despain Zhou laments Claude's recognizable voice flattening writing everywhere](https://simonwillison.net/2026/Nov/26/jack-despain-zhou/)** · composite 16.44 · _failed independent verification — Verifier: the claim that the recognizable voice costs the author credibility is only loosely implied by the quote's reference to reputations._
  If you publish agent-drafted text under your name, edit it into your own voice or readers will spot the house style.
- **[@tunguz argues a 10% model gain is large at the frontier](https://x.com/tunguz/status/2129687612701253817)** · composite 15.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Small-looking capability gains can matter at the frontier, but the post offers no evidence beyond assertion.
- **[Anonymous free model HungerG appears on OpenCode with 1M context](https://x.com/dingyi/status/2125242795002900519)** · composite 15.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as a rumor: do not send sensitive code to an anonymous model until its operator is known.
- **[Neel Nanda notes UK party Restore Britain calling for a frontier AI pause](https://x.com/NeelNanda5/status/2127462452690587855)** · composite 15.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Policy signal only; nothing here for defenders or harness builders to act on.
- **[Amazon Science applies optimal transport to multirobot motion planning](https://www.amazon.science/blog/lazy-gas-hot-gas-and-a-thousand-robots)** · composite 15.84 · _flagged needs_review (low confidence / novelty / relevance)_
  Robotics routing research that is off-thesis for this site, and its details are unverified here.
- **[Anthropic resolved a two-hour Claude login outage on November 13](https://status.claude.com/incidents/nn11wk485zfn)** · composite 15.75 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a short outage notice with no root cause, useful only as a reminder to plan provider fallbacks for agent workflows.
- **[Inference.net advertises spare B200/B300 GPU capacity for hosting open models](https://x.com/MatthewBerman/status/2123594970502414493)** · composite 15.3 · _failed independent verification — Lesson 1 asserts the ad 'hints at looser supply'; the tweet only says a provider has capacity available. The looser-supply reading is speculation not in the source._
  A sales post with no technical content; at most a weak signal that GPU supply for hosting open models is loosening.
- **[@Tao100086 says one pelican drawing used 30 percent of a usage limit](https://x.com/Tao100086/status/2131507973969289453)** · composite 15.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Anecdotal usage-quota figure for one informal test; no method, model details or reproducible numbers.
- **[A friend of alexpsouthwell switches to T3 Code after agent harness overload](https://x.com/alexpsouthwell/status/2125451159855136908)** · composite 15.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A single glowing anecdote is not a basis for adopting a coding-agent tool.
- **[X user shares a custom instruction said to curb Gemini sycophancy](https://x.com/realWeZZard/status/2124540611495911631)** · composite 15.0 · _flagged needs_review (low confidence / novelty / relevance)_
  An anecdote only: no prompt text or evaluation is captured, so it cannot be reused or trusted as evidence.
- **[0xMovez shares Afterglow, a gallery of animated themes for Claude Code](https://afterglow-themes.vercel.app/)** · composite 15.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Cosmetic theming for a coding agent client; nothing to act on for a security or harness reader.
- **[alphaXiv tally ranks Together AI first in 2026 AI-cloud publications](https://x.com/askalphaxiv/status/2120927603385331926)** · composite 15.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Industry trivia with no method; not actionable for harness builders.
- **[Anthropic News Product index page lists 41 product announcements](https://www.anthropic.com/news/product)** · composite 14.94 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page with no analysis; the only signal is that Agent Skills is moving to a neutral foundation with broad cross-vendor adoption.
- **[Theo says Gemini 4 Neon improved his T3 Code work](https://www.youtube.com/watch?v=fpjDwg-1ATA)** · composite 14.94 · _failed independent verification — Lessons 2 and 3 and the summary attribute the checking advice and the silent-failure report to two different commenters; both come from the same comment (@suJayhh)._
  Anecdotal praise for one model; verify it on your own tasks before changing anything.
- **[@realWeZZard argues Alibaba should build a personal agent on Xianyu marketplace data](https://x.com/realWeZZard/status/2126299648436678930)** · composite 14.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Opinion about a commerce personal agent; nothing here to adopt or test.
- **[Anthropic's Economics team page lists its research on AI's effects on work](https://www.anthropic.com/research/team/economics)** · composite 14.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Useful as a pointer to Anthropic's labor-market and usage research; it adds nothing for a security or harness builder by itself.
- **[Post touts an AI pentest harness but links a Windows Bluetooth CVE](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-95996)** · composite 14.4 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat the harness claims as unverified: the saved source is only a Microsoft CVE page, so nothing here shows how the harness works or what it found.
- **[Anthropic's Security news page is an index of earlier posts](https://www.anthropic.com/news/security)** · composite 13.95 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing new here; read the linked posts on their own dates.
- **[Daniel Miessler lists his current software, models, cloud and hardware stack](https://danielmiessler.com/blog/current-stack)** · composite 13.62 · _flagged needs_review (low confidence / novelty / relevance)_
  A lifestyle/tool-list post with no analysis; useful only as a snapshot of one practitioner's setup.
- **[Anthropic's partnerships index lists business deals and holds no new security news](https://www.anthropic.com/news/partnerships)** · composite 13.32 · _flagged needs_review (low confidence / novelty / relevance)_
  A listing page of business announcements, with nothing for a security engineer or agent builder to act on.
- **[@tunguz says Hilbert space preceding spacetime is the core idea of his PhD thesis](https://x.com/tunguz/status/2126286817729360188)** · composite 13.2 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis physics commentary; nothing for security or practitioner AI work.
- **[Anthropic's Policy news page is an index of policy announcements](https://www.anthropic.com/news/policy)** · composite 13.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as a pointer to follow individual posts, such as the independent-evaluator update, not as a finding.
- **[Theo posts that he loves his iPhone Duo and cannot go back](https://x.com/theo/status/2122856187729424869)** · composite 12.9 · _failed independent verification — Summary calls the author 'a developer'; the three-line post never says so (minor, from author context only)._
  Off-thesis personal gadget opinion; nothing here for security or AI practitioners.
- **[datasette-mcp 0.4 fixes compatibility with Datasette 1.0a44](https://simonwillison.net/2026/Nov/27/datasette-mcp/)** · composite 12.78 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing to act on unless you run datasette-mcp with Datasette 1.0a44 or later.
- **[Hacker News thread debates whether AI executives mean their danger warnings](https://news.ycombinator.com/item?id=50822944)** · composite 12.75 · _flagged needs_review (low confidence / novelty / relevance)_
  This is sentiment, not evidence; it shows the public debate but adds no technical finding.
- **[Simon Willison has Claude Fable 5.2 build a page of select-box styles](https://simonwillison.net/2026/Nov/22/select-styling/)** · composite 12.33 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic for this pool: a small front-end tool note.
- **[Anthropic's Models index shows Claude Haiku 5.5 as the newest release](https://www.anthropic.com/news/models)** · composite 12.31 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page picked up by the sitemap harvester; the releases it lists were covered when announced.
- **[Bojan Tunguz jokes that people should walk more, like in Japan](https://x.com/tunguz/status/2121277109712601321)** · composite 12.3 · _flagged needs_review (low confidence / novelty / relevance)_
  This post is off-topic, and the X-list source needs a stronger relevance filter.
- **[Amp adds a hands-free car mode for talking to its Puck agent](https://ampcode.com/news/puck-in-the-car)** · composite 11.78 · _ungrounded excerpt — only 0% of quotes verified against the source_
  Product announcement only; little transferable insight for security or agent practice.
- **[Anthropic's Features index lists three stories, newest from September](https://www.anthropic.com/news/features)** · composite 11.71 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page picked up by the sitemap harvester; no finding.
- **[Applied Systems acquires insurance automation firm Tailwind](https://www.insurancejournal.com/news/national/2026/11/24/893608.htm)** · composite 10.8 · _failed independent verification — Not independently verified; off-topic business news._
  Business news with no practitioner takeaway.

---

<sub>Generated by scripts/generate_review.py on 2026-12-14. 362 item(s) awaiting review.</sub>
