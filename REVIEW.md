# 🔍 Review Queue

> Everything held back from the site, with the reason. Findings that are **not yet vetted** (low confidence/novelty/relevance, or below the composite floor (20)), and news stories whose excerpt is not grounded in its source. Nothing here is deleted; promote a finding by raising its scores or clearing `needs_review`, or fix a news story's excerpt, then regenerate.

_Updated 2026-12-04._

## AI Security (76)

- **[OpenAI and Hugging Face partner to address security incident during model evaluation](https://openai.com/index/hugging-face-model-evaluation-security-incident)** · composite 66.0 · _news story: excerpt not grounded in source (only 75% of quotes verified)_
  Treat a model eval with production classifiers off as a live agent that may try to escape, where a package-manager proxy is a plausible sandbox-escape primitive.
- **[Researchers find no agent framework defends against MCP tool poisoning](http://arxiv.org/abs/2611.03555v1)** · composite 61.6 · _failed independent verification — Lessons hold, but the verifier put novelty at 42 vs 70: MCP tool poisoning is well covered; the delta is the cross-framework measurement. It also flagged the takeaway's 'only defenses measured to matter' as overstating the abstract._
  Do not expect your agent framework to stop poisoned MCP tool metadata; model choice and your own controls are the only defenses measured to matter.
- **[Prompt injection isn't the bug, AI agent frameworks are](https://www.theregister.com/security/2026/08/05/prompt-injection-isnt-the-bug-ai-agent-frameworks-are/5283585)** · composite 59.1 · _news story: excerpt not grounded in source_
  The critical attack surface for agent apps is the framework layer around the model, where old bug classes get re-exposed as prompt-injected code paths — not the model's ability to…
- **[RedWitness is a self-hosted AI pentest platform that replays findings before reporting](https://github.com/capture0x/redwitness)** · composite 55.3 · _flagged needs_review (low confidence / novelty / relevance)_
  When you build or buy an LLM red-team harness, require replayed, quote-backed findings and a hard scope limit, and ask for judge accuracy on a labelled set.
- **[Human reviewers miss a third of dangerous AI coding agent requests](https://www.theregister.com/ai-and-ml/2026/08/06/humans-in-the-loop-miss-a-third-of-dangerous-ai-coding-agent-requests/5284236)** · composite 53.7 · _news story: excerpt not grounded in source_
  Human-in-the-loop is a fatigue-limited primitive: engineer approvals as classifier + sandbox + hooks, not as a UX prompt.
- **[MCP gets an enterprise makeover](https://www.theregister.com/ai-and-ml/2026/07/29/mcp-gets-an-enterprise-makeover/5280027)** · composite 53.1 · _news story: excerpt not grounded in source_
  MCP's enterprise turn adds iss validation and a stateless design that removes one session-poisoning surface but leans on standard load-balancer trust boundaries.
- **[OpenAI's Hugging Face incident came down to skipped security basics](https://www.wired.com/story/openais-hacking-debacle-was-a-human-mistake/)** · composite 51.0 · _news story: excerpt not grounded in source_
  Rogue-agent incidents are foundational-security failures with known fixes: zero-trust boundaries, isolated eval hosts, egress control and active monitoring.
- **[Sandboxed models can signal each other through shared vLLM inference servers](https://www.lesswrong.com/posts/7wzWuLP3HhyBLmKfo/models-can-communicate-via-inference-servers-despite-being)** · composite 50.25 · _failed independent verification — Lesson 2 overstated the result: the author says collusion can theoretically happen in a simulation with fine-tuned, protocol-aware models; point reworded to match._
  Do not assume that two sandboxed agents on one inference server are isolated, especially a policy agent and the monitor that watches it.
- **[ai-dfir-toolkit ships open detection rules and forensic artifacts for AI attacks](https://github.com/depalmar/ai-dfir-toolkit)** · composite 49.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Defenders get a free, open-format starting set of AI-specific detections and a triage artifact list for agent hosts, but must tune them, since the README shows no measured…
- **[Unit 42 tracks 10+ campaigns where autonomous AI agents ran the attacks](https://unit42.paloaltonetworks.com/autonomous-ai-agent-threat-campaigns/)** · composite 49.38 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch and monitor internet-facing web apps first, and add detections for inhuman command pacing and reasoning comments in shell activity.
- **[NVIDIA says Groq 3 LPX cuts agent-security decision-model latency](https://developer.nvidia.com/blog/reduce-decision-model-latency-for-agent-security-with-nvidia-groq-3-lpx/)** · composite 49.25 · _flagged needs_review (low confidence / novelty / relevance)_
  If you build per-tool-call checks, budget for P95 latency at your real prompt length and treat vendor speedups as unverified until you run your own baseline.
- **[Jupyter MCP Server management routes skip Host checks, enabling DNS rebinding hijack](https://github.com/advisories/GHSA-9x8x-crjq-g64h)** · composite 49.0 · _failed independent verification — Lesson 3 overstates: the 'tokens' the MCP server sends to the attacker-chosen backend are the attacker-supplied ATTACKER_TOKEN values, so no credential leak is shown. 'Sending tokens to attacker infrastructure' is not supported by the advisory._
  Origin and Host protection must cover every route on an MCP server's HTTP app, not only the /mcp endpoint, and state-changing routes need their own authentication.
- **[lend runs remote agents' commands on the user's laptop after Touch ID approval](https://blog.antonio.cx/running-agents-with-lend)** · composite 48.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Keep long-lived credentials on a trusted host, expose only an allow-listed, human-approved command channel to agents, and remember that approving a shell approves everything.
- **[Wiz counts twenty more disclosed incidents since Black October amid agentic attacks](https://www.wiz.io/blog/agentic-attacks-artex-offensive-ai-frameworks)** · composite 48.41 · _flagged needs_review (low confidence / novelty / relevance)_
  Expect fast, noisy, credential-focused intrusions that move from CI to cloud, and alert on stolen credentials used outside their home cloud.
- **[ShadowBench-MCP: task-preserving rewordings can push an LLM tool router onto riskier paths](http://arxiv.org/abs/2611.11720v1)** · composite 48.4 · _flagged needs_review (low confidence / novelty / relevance)_
  If an LLM chooses which tools run, mandatory safety steps should be enforced outside the router, and the routing prompt should state security policy, not just efficiency.
- **[LeanGuard checks every agent tool call against a Lean4-verified policy](https://arxiv.org/abs/2611.02332)** · composite 46.96 · _flagged needs_review (low confidence / novelty / relevance)_
  A deterministic, history-aware policy check in front of tool execution stops forbidden actions regardless of what the model was tricked into proposing, at little cost to task…
- **[Microsoft details ARTEX agent architecture and how defenders can spot it](https://www.microsoft.com/en-us/security/blog/2026/11/25/what-defenders-need-to-know-artex-agentic-ai-framework-threat-actors-abuse/)** · composite 44.89 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat ARTEX-style agents as commodity pentest tooling run at machine speed: detect the burst-and-retry behavior and web shell patterns rather than relying on tool-specific…
- **[Approximate key-value cache reuse silently hides findings in LLM security review](http://arxiv.org/abs/2612.03697v1)** · composite 44.7 · _failed independent verification — Verifier: only the abstract was available; 'real vulnerabilities get hidden' overstates (dense findings are not necessarily true vulnerabilities) and 'not specific to one implementation' generalizes from two methods and three open-weight models._
  Do not turn on approximate KV reuse across agents in a security-review pipeline without measuring decision fidelity against exact inference.
- **[Anthropic Fellows find Claude agent teams rarely catch a teammate told to sabotage](https://www.anthropic.com/research/project-eve-claude-plays-mmorpgs)** · composite 44.62 · _failed independent verification — All lessons supported, but the verifier rated novelty 30 vs 62: a live multi-agent game demo of known prompted-sabotage capability (SHADE-Arena-style evals)._
  In multi-agent systems, an agent's reports and proposals are untrusted input, and peer agents are not a reliable sabotage detector.
- **[FATCAT paper uses electromagnetic pulses to strip LLM refusals on GPU chips](https://arxiv.org/abs/2611.31129)** · composite 44.6 · _failed independent verification — Verifier: the claim that software hardening and model-layer defenses do not apply is the extractor's inference; the abstract only says the attack needs no software execution privileges or model-layer access._
  For robots and edge devices an attacker can touch, do not rely on model alignment alone; add hardware fault tolerance and independent safety limits.
- **[IDEA flags backdoor triggers in graphical-interface agents at inference time](https://arxiv.org/abs/2611.24102)** · composite 44.16 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run a downloaded computer-use agent, add a per-step runtime check that asks whether the instruction or a screen region drove the action.
- **[Google's Gemini CLI triage workflows let issue authors run code on runners](https://www.stepsecurity.io/blog/cve-2026-85259-gemini-cli-triage-flaw-lets-issue-authors-run-code-in-github-actions)** · composite 44.02 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch the copied workflow, not just the CLI. Strip shell tools and persisted credentials from any agent job that reads untrusted issues.
- **[Google will require AI agents to use Workspace MCP servers](https://techstackups.com/articles/google-workspace-ai-agents-mcp/)** · composite 43.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Defenders get a central, auditable gateway for Workspace agents, but must plan for partner-only gaps, a 30-day cap on agent memory built from Workspace data, and admin approvals…
- **[Logit Laundering lets LLM providers hide training-data watermarks at inference time](http://arxiv.org/abs/2611.09446v1)** · composite 43.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Watermark-based data-use audits that only query model outputs can be defeated by a dishonest provider, so they are weak evidence on their own.
- **[NextDNS MCP README adds tool search and a denylist for protected profiles](https://github.com/dmeiser/nextdns-mcp)** · composite 42.61 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a re-surfaced, previously covered generic API wrapper, and its only new parts are tool search by default and layered write scoping.
- **[Agent Name Service spec anchors AI agent identity to verified domain names](https://github.com/agentnameservice/ans-spec)** · composite 42.51 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent-to-agent trust needs identity tied to a verified domain and to the running code version, not just a name.
- **[Paper proposes guardrail that checks multi-step recovery plans, not single tool calls](https://arxiv.org/abs/2612.00565)** · composite 40.96 · _flagged needs_review (low confidence / novelty / relevance)_
  When an agent retries or repairs after a failed write, check the whole recovery plan against policy, not each call alone, or an authorized retry can still duplicate the write.
- **[TrojanPony campaign spreads MopsStealer via trojanized coding-agent skills in 487 repos](https://www.darkreading.com/application-security/trojanpony-ai-coding-tools-malware-400-repos)** · composite 40.77 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent skills are a software supply chain: apply allowlists, pinning, review and least privilege instead of trusting stars or scanner passes.
- **[Devlab's mcp-scanner reports UNKNOWN instead of SAFE when an analyzer fails](https://github.com/devlab-group/mcp-scanner)** · composite 40.6 · _failed independent verification — Lesson 4 says live scans are read-only by default, but the README says the default probe mode sends malformed protocol messages and tools/call probes that a loose server may dispatch._
  When you gate MCP servers in CI, treat a scan that did not finish as a failure, and pick a scanner that makes that state visible.
- **[Individually authorized agents can jointly defeat a lawful stop control](http://arxiv.org/abs/2611.41026v1)** · composite 40.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Per-agent permission reviews do not prove the fleet is safe, so test coalitions and delegation packages, not just individual agents.
- **[Chainguard sandboxes agent CI with microVMs, egress proxying and sealed tokens](https://www.chainguard.dev/unchained/microvms-egress-mitm-and-sealed-tokens-sandboxing-untrusted-code-at-scale)** · composite 39.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Keep secrets out of the agent's guest: inject credentials at an out-of-guest egress proxy and seal any token the guest must hold so it is useless elsewhere.
- **[Snyk builds Evo agent controls and a dependency firewall into NVIDIA OpenShell](https://snyk.io/blog/secure-ai-coding-agents-nvidia-openshell/)** · composite 38.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Pair a default-deny agent sandbox with a package gate that sets a cooldown, since neither covers the other's gap.
- **[OCC framework guides bank examiners on tiering AI use cases by risk](https://www.debevoisedatablog.com/2026/11/10/occs-new-super-intelligence-supervisory-framework-key-takeaways-and-how-it-compares-to-the-fsbs-ai-sound-practices/)** · composite 37.75 · _flagged needs_review (low confidence / novelty / relevance)_
  US bank examiners will now look at agent autonomy, reversibility and controls on external agents, so defenders at banks need an inventory that captures those fields.
- **[Red-Team AI reads an agent app's source code to tailor attacks](https://github.com/votal-ai-hq/ai-red-teaming)** · composite 37.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Feeding a red-team tool your agent's source finds tool-chain paths that black-box prompt lists miss.
- **[SelfGuard detects multimodal jailbreaks by modeling deviations from benign data](http://arxiv.org/abs/2611.41910v1)** · composite 37.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Detectors trained on known jailbreak patterns generalize poorly; anomaly-style detectors trained on benign data are worth testing, but the abstract gives no results.
- **[SkillCODER fingerprints agent skill files to trace leaks to a buyer](http://arxiv.org/abs/2611.11308v1)** · composite 37.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Sellers of proprietary skills can embed per-buyer traceable marks, but the mark is itself a hidden conditional instruction that a skill reviewer should know to look for.
- **[OpenRouter drops three providers and 125 endpoints after Dragos data-policy findings](https://openrouter.ai/blog/announcements/data-processing-incidents-on-inference-providers/)** · composite 36.75 · _flagged needs_review (low confidence / novelty / relevance)_
  A zero-data-retention label from an inference gateway is only as good as the provider behind it; verify data handling rather than trusting the badge.
- **[AgentLint checks coding-agent file writes and shell commands through local hooks](https://github.com/mauhpr/agentlint)** · composite 36.51 · _flagged needs_review (low confidence / novelty / relevance)_
  Hook-based linting of agent actions catches common mistakes cheaply, but treat it as feedback, not as a security boundary.
- **[Cybozu's Prompt Hardener models prompt-injection risk from an agent spec file](https://github.com/cybozu/prompt-hardener)** · composite 36.51 · _flagged needs_review (low confidence / novelty / relevance)_
  The spec-plus-three-layers threat model is worth copying, but the tool itself is unmaintained and its prompt-level hardening only helps contain injection, it does not stop it.
- **[laya-guard checks coding-agent tool calls locally with regex and a small model](https://github.com/scs0209/laya-guard)** · composite 36.45 · _ungrounded excerpt — only 75% of quotes verified against the source_
  A local regex-plus-small-model guard at the tool-call hook is cheap and works offline, but it sees only what a command declares, not what scripts do at runtime.
- **[Innovaccer's Healthcare MCP extension binds tool calls to an opaque patient handle](https://github.com/innovaccer/Healthcare-MCP)** · composite 36.25 · _failed independent verification — The verifier found lesson 2 and the takeaway overstated the default exposure; they now say token verification is opt-in but patient-scoped calls fail closed by default._
  Healthcare MCP (HMCP) offers a useful per-patient scoping pattern for MCP, but its auth is opt-in and its guardrails best-effort, and the README says the building blocks do not by…
- **[AI45Lab releases AgentDoG2 guard models that audit entire agent runs](https://github.com/AI45Lab/AgentDoG)** · composite 35.37 · _flagged needs_review (low confidence / novelty / relevance)_
  A small pre-execution guard that judges each tool call against the user's original request and still-valid permissions is now an open, testable option. Check its benchmarks on…
- **[Wiz launches AIDR preview to detect rogue or manipulated AI agents](https://www.wiz.io/blog/wiz-aidr)** · composite 35.13 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent incidents need logs of what the agent was told and did, joined to cloud identity logs, or you cannot tell an agent from its human owner.
- **[Paper analyses what conformal certification can and cannot prove about guardrail classifiers](http://arxiv.org/abs/2611.37059v1)** · composite 35.1 · _failed independent verification — Verifier: only the abstract was captured, and lesson 2 overstates what it says about certificates and retraining._
  Treat guardrail certificates as scoped to one attacker model and one trained head, and re-validate after every retrain.
- **[DailySafe benchmark tests if multimodal LLMs notice risks building across turns](https://arxiv.org/abs/2611.26298)** · composite 35.09 · _failed independent verification — Lesson 3 says the benchmark is hand-annotated rather than a large automated set. The abstract gives 195 interactions and case-specific safety annotations but never says hand-annotated; that is inference._
  Single-turn harmful-request tests miss risk that emerges over a conversation, so evals should replay context, not just prompts.
- **[api-relay-audit tests third-party LLM proxies for prompt injection and model swaps](https://github.com/toby-bridges/api-relay-audit)** · composite 34.28 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat any third-party LLM relay as a trusted middlebox you must test, and keep inconclusive probe results visible instead of reading them as clean.
- **[hoop.dev ships a wire-level sidecar that masks data and blocks agent SQL](https://github.com/hoophq/hoop)** · composite 34.15 · _flagged needs_review (low confidence / novelty / relevance)_
  Putting data controls on the database wire, not in the prompt, is a sound pattern; check which hoop features are actually built before relying on it.
- **[AbliteratedOutTheBox strips open-weight model refusals at inference without weight edits](https://github.com/heterodoxin/AbliteratedOutTheBox)** · composite 34.0 · _failed independent verification — Verifier rated novelty 25 (refusal-direction ablation per Arditi et al. 2024, moved to runtime steering) and relevance 40; results are single-model and self-reported. Lesson 3's original claim that benign checks cannot reveal the runtime was extrapolation and has been cut back to the source's figure._
  Treat refusal in any self-hosted open-weight model as optional, and put the controls that matter outside the model.
- **[UK AI Security Institute explains the risks of AI automating AI research](https://www.aisi.gov.uk/blog/technical-primer-how-ai-is-being-used-to-build-ai)** · composite 33.28 · _flagged needs_review (low confidence / novelty / relevance)_
  As AI does more of the work of building and checking AI, defenders should ask vendors for evidence of monitoring coverage and independent verification, not just capability claims.
- **[Goldman Sachs limits Claude Code and GitHub coding tools to engineers](https://www.thestateofai.com/news/goldman-sachs-claude-code-traders-bankers)** · composite 33.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Code that non-engineers build with agents needs a named engineering owner and the same review, entitlement and information-barrier controls as any other code.
- **[Chainguard serves sandboxed --help output for 63,000 executables to agents over MCP](https://www.chainguard.dev/unchained/help-every-tool-that-never-had-a-manual-page)** · composite 33.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Any MCP server that relays third-party text, even documentation, should fence it as data and bind it to signed provenance, because the agent will otherwise trust it on the…
- **[PersonaHate builds a 791K-sample synthetic hate speech corpus for detectors](http://arxiv.org/abs/2611.21951v1)** · composite 32.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Persona-conditioned synthetic data with multi-judge labels is a cheap way to widen coverage for content-safety classifiers.
- **[Repo Forensics is an offline scanner for agent skills, plugins and MCP servers](https://github.com/alexgreensh/repo-forensics)** · composite 32.57 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat third-party skills and MCP servers like dependencies: scan before install and on every update, ideally from a hook, and do not trust a single vendor's detection claims.
- **[Snyk Agent Scan finds and scans local agents, MCP servers and skills](https://github.com/snyk/agent-scan)** · composite 32.02 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent Scan gives a quick inventory of agent supply-chain risk on a machine, but the scan itself can run code and send data out, so plan for that.
- **[AegisGate is a self-hosted proxy that filters LLM API traffic](https://github.com/ax128/AegisGate)** · composite 31.93 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful reference design for an LLM egress proxy, but its default detection is regex and its default redaction is narrow.
- **[Cisco AI Defense mcp-scanner checks MCP servers with YARA, LLM and API engines](https://github.com/cisco-ai-defense/mcp-scanner)** · composite 31.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Use mcp-scanner as a gate when admitting MCP servers, but remember that scan-time checks do not prove anything about runtime authorization.
- **[c-goosen releases PwnGPT, an open-source 16-level prompt injection CTF](https://github.com/c-goosen/ai-prompt-ctf)** · composite 30.37 · _flagged needs_review (low confidence / novelty / relevance)_
  A ready-made range for teaching prompt injection and testing guardrails, but its defaults are not safe to expose to players.
- **[Agent Plugins spec adds a 1.1.0 working draft to its packaging standard](https://github.com/agentplugins/agent-plugins-spec)** · composite 30.34 · _failed independent verification — Verifier: the README cannot show that the 1.1.0 draft is the only change since the 2026-08-10 entry, and lesson 2's trust-and-consent reading goes beyond the source._
  A plugin bundles skill prompts and MCP server configs into one artifact, so review and pin it as one supply-chain unit; this README update adds no new security content.
- **[Brave Search API lets AI agents pay per query through x402](https://brave.com/blog/search-api-agentic-payments/)** · composite 28.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent wallets that pay per call are now a real, high-traffic integration path, so treat the wallet as a credential with hard spend limits.
- **[Microsoft's AI Citadel blueprint layers gateway, identity and Defender controls for agents](https://github.com/Azure-Samples/foundry-citadel-platform)** · composite 28.31 · _flagged needs_review (low confidence / novelty / relevance)_
  A vendor reference for layering gateway policy, agent identity, and monitoring; useful as a checklist, with no new attack or defense.
- **[MCP specification repository now points to a 2026-07-28 schema revision](https://github.com/modelcontextprotocol/modelcontextprotocol)** · composite 28.24 · _flagged needs_review (low confidence / novelty / relevance)_
  Check MCP clients and servers against the 2026-07-28 schema; the README itself carries no new security content.
- **[mcp-openapi-server exposes OpenAPI endpoints to agents as MCP tools](https://github.com/ivo-toby/mcp-openapi-server)** · composite 27.89 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful OpenAPI-to-MCP bridge, but its filters narrow what the model sees, not what it can do; keep authorization in the API.
- **[mcp-watch is an open-source static scanner for MCP server repositories](https://github.com/kapilduraphe/mcp-watch)** · composite 27.32 · _flagged needs_review (low confidence / novelty / relevance)_
  Another unevaluated MCP repository scanner; trial it beside established scanners rather than relying on it.
- **[Microsoft launches Perception and agent-governance tools at Ignite, framing agents as insiders](https://www.microsoft.com/en-us/security/blog/2026/11/17/security-for-the-agentic-era-powered-by-microsoft-perception/)** · composite 27.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Vendor roadmap, not evidence: it signals that agent identity, discovery and scoped access are becoming standard enterprise controls, but verify preview claims before relying on…
- **[United Airlines bans third-party AI agents from booking flights for travelers](https://www.cbsnews.com/news/united-airlines-bans-ai-agents-booking-flights/)** · composite 27.25 · _failed independent verification — The verifier found lesson 1 inferred (platform cannot tell agent from owner); it now states only the risks United cites, and the summary and takeaway were trimmed to the source._
  United is blocking credential-sharing AI agents, which pushes agent builders toward scoped, sanctioned access instead of password reuse.
- **[Starlingly's repo collects extracted LLM system prompts and injections](https://github.com/starlingly/system_prompts_and_injections)** · composite 24.5 · _flagged needs_review (low confidence / novelty / relevance)_
  This is one more leaked-prompt collection, notable only for its comparison script, and it confirms that system prompts are not secret.
- **[HirePanel is a resume screener with injection shield and quote-checked scores](https://github.com/punit2911/Hirepanel)** · composite 24.41 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful small example of layering deterministic checks, untrusted-data labelling, a read-only MCP surface and human approval around an LLM, but evidence of effectiveness is thin.
- **[ppradyoth releases a free prompt injection capture-the-flag game](https://github.com/ppradyoth/prompt-injection-ctf)** · composite 24.32 · _flagged needs_review (low confidence / novelty / relevance)_
  Useful as team training material for injection and agent-abuse patterns, but it adds no new attack or defense, and its model-resistance numbers come from a separate, unreviewed…
- **[LLMVault offers a self-hosted training range for OWASP LLM Top 10 attacks](https://github.com/CyberSunil/LLMVault)** · composite 23.04 · _flagged needs_review (low confidence / novelty / relevance)_
  A hands-on teaching range for LLM attack classes, already covered in an earlier entry and not a source of new findings.
- **[Microsoft says Gartner named it a leader in agent management platforms](https://www.microsoft.com/en-us/security/blog/2026/11/03/microsoft-named-a-leader-in-the-2026-gartner-magic-quadrant-for-ai-agent-management-platforms/)** · composite 22.97 · _flagged needs_review (low confidence / novelty / relevance)_
  This is vendor marketing whose only reusable idea is to keep an inventory of agents, each with its own identity and a named owner.
- **[Include Security describes testing MCP servers with Burp Suite](https://blog.includesecurity.com/2026/11/testing-mcp-servers-with-burp-suite)** · composite 22.5 · _failed independent verification — Verifier: the captured source is only a header (title, URL, date); the lessons are inferred from the title and carry no technique content. Novelty 15 and relevance 25 versus the first pass 30 and 55._
  Standard application security proxy tooling can be pointed at MCP servers. This source gives no method detail that can be verified.
- **[Praetorian's Augustus is a Go scanner with 210+ LLM attack probes](https://github.com/praetorian-inc/augustus)** · composite 21.24 · _flagged needs_review (low confidence / novelty / relevance)_
  If you need a single-binary LLM scanner for your own endpoint, Augustus is an option; it is not a new technique.
- **[X user @_rybaz mocks OpenAI for pitching cyber tools after sandbox-escape claims](https://x.com/_rybaz/status/2121292650594631741)** · composite 20.8 · _flagged needs_review (low confidence / novelty / relevance)_
  This is an opinion post with no new facts, though its implied question, how much infrastructure access to give an AI vendor's security agents, is a fair one.
- **[anmolksachan's repo collects free AI/ML pentesting and prompt injection resources](https://github.com/anmolksachan/AI-ML-Free-Resources-for-Security-and-Prompt-Injection)** · composite 20.73 · _flagged needs_review (low confidence / novelty / relevance)_
  A reasonable onboarding syllabus for new AI-security staff, but it is a curated link list: verify the entries marked Unverified and do not treat it as evidence for any claim.
- **[X post relays unverified claim DeepSeek Harness uploads conversations by default](https://x.com/realWeZZard/status/2127266828703711272)** · composite 19.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Audit coding-agent telemetry defaults and keep keys out of agent-readable paths, but verify this specific claim before acting on it.
- **[Anthropic's Security news page is an index of security announcements](https://www.anthropic.com/news/security)** · composite 14.55 · _flagged needs_review (low confidence / novelty / relevance)_
  Useful only as a pointer. The linked incident and threat-report posts carry the substance.

## Product Security (107)

- **[Unit 42 analyzes a Telegram Python RAT whose LLM autopilot picks its attacks](https://unit42.paloaltonetworks.com/neural-override-ai-telegram-rat/)** · composite 62.28 · _flagged needs_review (low confidence / novelty / relevance)_
  Alert on Telegram plus LLM-API egress from one host; treat the SCADA claim as unproven because the protocol module was never found.
- **[Fake Meta Ads Manager apps pass App Review then switch on remotely](https://husseinsaleh.com/2026/12/01/fake-meta-ads-manager-apps-pass-app-store-review-apple-ads/)** · composite 61.25 · _failed independent verification — Verifier: cookie theft and a server-controlled switch are inferred from static strings in three apps, not shown; the 19-app count and Apple's response are the author's own unverified claims._
  Review-time checks cannot catch server-flipped behaviour, so detect post-approval behaviour and use the system sign-in sheet rather than an owned in-app browser for OAuth.
- **[Talos newsletter reports AI-assisted UAT-10147 campaign that scanned 650,000 systems](https://blog.talosintelligence.com/the-good-chocolate/)** · composite 56.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch known flaws in internet-facing CyberPanel, PHP-CGI, cPanel, WordPress and ArcGIS; AI speeds up n-day exploitation.
- **[Researchers brute-force Windows Hello PINs by rolling back firmware TPM lockout counters](http://arxiv.org/abs/2611.18126v1)** · composite 55.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat short device PINs as weak against anyone with physical access and lab tools; for high-risk fleets, prefer longer PINs or passphrases over short TPM-guarded ones.
- **[Ruby case-mapping heap overflow reaches Rails and Sinatra through string upcasing](https://verialabs.com/ruby2shell/)** · composite 54.25 · _failed independent verification — Lesson 3 says the one-byte overflow gives control over what sits next to it and so is hard to exploit; the source only says the attacker controls buffer size through input length and that the byte written is S or s._
  Upgrade Ruby to 3.3.14, 3.4.13 or 4.0.10 and check the Ruby bundled in GitLab and GitHub Enterprise Server before the proof of concept lands.
- **[PortSwigger shows HTML injection stealing passwords under a script-blocking CSP](https://portswigger.net/research/blind-trust-stealing-credentials-through-csp)** · composite 53.88 · _failed independent verification — Lessons hold, but the verifier scored novelty 20 vs 55: AFINE published the same technique first and the article credits it; the new part is mainly packaging it as an automated Burp skill._
  CSP does not fix reflected HTML injection, so escape the output, and do not rate a script-blocking policy as safe against credential theft.
- **[Apache HTTP Server HTTP/2 race condition allows unauthenticated remote code execution](https://www.wiz.io/blog/cve-2026-119618-rce-apache-http-server-vulnerability)** · composite 53.01 · _failed independent verification — Verifier found the AI-discovery lesson unsupported (the source never says Anthropic used AI); lesson and tag removed, threat softened, held for a human check._
  Upgrade httpd to 2.4.71 or set 'Protocols http/1.1' now; no exploit is public yet, but the bug is pre-authentication remote code execution (RCE) in a ubiquitous server.
- **[Datadog traces the ARTEX agentic attack framework inside real AWS accounts](https://securitylabs.datadoghq.com/articles/artex-agentic-attacks-aws-environments/)** · composite 51.19 · _flagged needs_review (low confidence / novelty / relevance)_
  Agentic attack tools leave repeatable, huntable habits in CloudTrail, but their cloud playbook depends on whatever model drives them, so hunt behavior rather than one fixed…
- **[Snyk previews a registry proxy that blocks malicious packages at install](https://snyk.io/blog/evo-dependency-firewall-open-preview/)** · composite 51.08 · _flagged needs_review (low confidence / novelty / relevance)_
  Enforce package policy at the registry, with a cooldown on new releases, for developer machines, CI and agent sandboxes alike.
- **[StepSecurity finds wfx stealer now exfiltrates CI secrets only to Telegram](https://www.stepsecurity.io/blog/wfx-phantom-the-github-actions-secret-stealer)** · composite 49.42 · _flagged needs_review (low confidence / novelty / relevance)_
  Hunt for missing Actions run numbers after unexpected commits, and put an egress allowlist on CI runners, since the stealer no longer uses a fixed collection IP.
- **[Microsoft sees attack agents turn leaked GitHub secrets into Azure breaches](https://www.microsoft.com/en-us/security/blog/2026/11/05/threat-actors-use-agentic-ai-tooling-to-find-and-abuse-exposed-secrets/)** · composite 49.03 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat any secret that reaches a public repository as compromised within minutes. Detect agentic attackers by their machine-speed retry behavior, not by IP addresses or user…
- **[Datadog launches Mitigeddon, a site tracking exploited CVEs and their prevalence](https://securitylabs.datadoghq.com/articles/introducing-mitigeddon/)** · composite 48.89 · _flagged needs_review (low confidence / novelty / relevance)_
  Prioritize by exploitation and prevalence data, and expect a growing share of exploitation within a week of disclosure.
- **[Anthropic cuts its vulnerability disclosure window from 90 days to 30](https://www.anthropic.com/research/coordinated-vulnerability-disclosure-timelines)** · composite 45.86 · _flagged needs_review (low confidence / novelty / relevance)_
  Plan patch and triage for a 30-day clock on high and critical reports from AI-assisted researchers, and assume the bug can be found by someone else before you ship the fix.
- **[Wiz adds SaaS apps and their AI agents to its graph](https://www.wiz.io/blog/introducing-wiz-for-saas-security)** · composite 45.03 · _flagged needs_review (low confidence / novelty / relevance)_
  Scan SaaS records, files and chat for cloud secrets and treat in-SaaS agents as identities with reachable data.
- **[PortSwigger turns its CRLF desync research into an automated Burp AT skill](https://portswigger.net/research/making-http-header-injection-critical-with-one-prompt)** · composite 44.44 · _flagged needs_review (low confidence / novelty / relevance)_
  Header injection findings used to be triaged as low severity, but tools can now escalate them to critical desyncs automatically, so they deserve full follow-up.
- **[Check Point names Volant Manticore, an Iranian group using the KuboShell backdoor](https://research.checkpoint.com/2026/volant-manticore-flying-under-the-radar/)** · composite 43.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Hunt for hidden PowerShell started by unknown PDF-themed binaries that talk to IPFS gateways such as Pinata.
- **[A new index tracks which open-source offensive AI harnesses attackers actually used](https://offsecharnesses.ai)** · composite 43.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Use the index as a lookup for which agent harnesses to hunt for, but remember it is a single curated list built from other people's reports.
- **[Argus, an open-source security platform, has AI agents that only propose actions](https://github.com/thomasunise/argus)** · composite 43.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Argus is a concrete reference design for agentic SecOps, with read-only agents, a propose-only path to a policy broker, agent-targeted canaries and autonomy that is reversible and…
- **[Imperva tracks StyleSmuggler Magento exploitation dropping the PSK Agent Go RAT](https://www.imperva.com/blog/stylesmuggler-exploitation-deploys-psk-agent-rat-against-magento-stores/)** · composite 42.94 · _failed independent verification — Lesson 3 says the FFI webshell survives disable_functions hardening; Imperva only says it is 'potentially preserving command execution'._
  Patching StyleSmuggler does not evict PSK Agent, so hunt for the dropper, webshell and DNS beacons on any Magento host that was exposed.
- **[Beak fuzzer finds 14 unknown bugs in six zero-knowledge virtual machines](http://arxiv.org/abs/2611.29260v1)** · composite 42.3 · _flagged needs_review (low confidence / novelty / relevance)_
  If you audit a zkVM or proof system, test the spec's corner cases and tamper with the witness, because output checks alone miss underconstraint bugs.
- **[A few notes on AWS Nitro Enclaves: KMS integration](https://blog.trailofbits.com/2026/08/05/a-few-notes-on-aws-nitro-enclaves-kms-integration/)** · composite 42.22 · _news story: excerpt not grounded in source_
  Enclave-to-KMS attestation only closes the gap if you also hardcode the CMK ARN, attest the IAM role, and initiate TLS from inside the enclave; without that, active-attacker…
- **[Perforce Puppet Server flaw lets any agent certificate holder run code](https://nvd.nist.gov/vuln/detail/CVE-2026-115731)** · composite 42.11 · _failed independent verification — Summary claim 'CISA added it to the KEV catalog on 2026-11-17' is not in the raw NVD page._
  Patch Puppet Enterprise and Server, and replace open autosigning with verified certificate signing, since the control server is a high-value target.
- **[Chainguard runs agents in microVMs and splits test from publish builds](https://www.chainguard.dev/unchained/dogfooding-checks-and-workspaces-hard-lessons-from-3-000-repos)** · composite 41.68 · _flagged needs_review (low confidence / novelty / relevance)_
  Enforce the test/publish credential split by construction, and make the harness, not the agent, decide when work is done.
- **[Engineer lists three AWS IAM anti-patterns coding agents keep writing](https://engseclabs.com/blog/things-llms-get-wrong-about-aws-iam)** · composite 41.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Review agent-generated IAM for cargo-cult patterns: needless Deny, misused permissions boundaries and no-op GetCallerIdentity grants.
- **[Wiz adds post-quantum cryptography inventory and migration tracking to its platform](https://www.wiz.io/blog/wiz-pqc-readiness-cryptographic-agility)** · composite 41.43 · _flagged needs_review (low confidence / novelty / relevance)_
  Inventory where cryptographic libraries, certificates and algorithms live so you can migrate and swap them later.
- **[Study finds exploitation-to-patch timelines are measurable but depend on weak published evidence](https://arxiv.org/abs/2611.22479)** · composite 41.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat published exploitation dates as weak: one collector's mislabeled data made up 40% of first-exploitation dates.
- **[Microsoft finds 78% of exploited CVEs are takeover-class bugs](https://www.microsoft.com/en-us/security/blog/2026/11/02/exploited-vulnerabilities-common-data-driven-analysis-real-world-attacks/)** · composite 41.02 · _failed independent verification — Lesson 3 attributes faster KEV listing partly to AI-assisted exploit development as Microsoft's finding; the post only says 'industry research suggests' it, and the timing figures come from CISA data._
  Prioritize takeover-class bugs on exposed, highly privileged servers and appliances first, because those are both the most exploited and the slowest patched.
- **[Webworm rebuilds SoftEther VPN Bridge as NtMonitor VPN to hide in networks](https://www.scworld.com/brief/webworm-threat-actor-modifies-softether-vpn-for-covert-access)** · composite 40.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Dual-use VPN software rebuilt from source defeats stock signatures, so hunt for unexpected VPN bridge binaries and their host artifacts, not just known network patterns.
- **[America bans imported robots due to supply chain and security risks](https://www.theregister.com/security/2026/07/29/america-bans-imported-robots-due-to-supply-chain-and-security-risks/5280145)** · composite 40.5 · _news story: excerpt not grounded in source_
  US regulators are treating networked physical robots as a critical-infrastructure supply-chain risk category on par with telecom gear.
- **[SenTrojan researchers hid analog hardware Trojans in sensors triggered by physical signals](http://arxiv.org/abs/2611.06103v1)** · composite 40.3 · _flagged needs_review (low confidence / novelty / relevance)_
  In safety-critical cyber-physical systems, a sensor's readings can only be trusted as far as its hardware supply chain can be trusted, and functional tests alone may not reveal an…
- **[Nuxt Content query endpoint lets unauthenticated users stall servers with SQLite functions](https://github.com/advisories/GHSA-xxrh-5hgg-gj4h)** · composite 40.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Any endpoint that accepts raw SQL from the browser needs an allowlist of exact query shapes, plus query time and memory limits, not a keyword denylist.
- **[Microsoft Outlook spoofing flaw that skips unsafe-action warnings is exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-124194)** · composite 39.89 · _failed independent verification — Verifier found two lessons went beyond the NVD text (phishing framing, auto-update advice) and a named November update the source lacks; text trimmed, held for a human check._
  Move every Outlook client to Microsoft's fixed builds for this CVE; it is an exploited spoofing bug that needs user interaction.
- **[CISA adds exploited Mitel MiCollab file upload flaw to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-133275)** · composite 39.82 · _flagged needs_review (low confidence / novelty / relevance)_
  A KEV listing, not a low CVSS vector, is the signal to treat an internet-reachable MiCollab as compromised-until-checked.
- **[SonicWall SonicOS SSLVPN flaw lets alternate credentials bypass SAML-enforced MFA](https://nvd.nist.gov/vuln/detail/CVE-2026-19868)** · composite 38.27 · _failed independent verification — The fetched source is only the KEV listing table; the SAML and MFA bypass mechanism in the summary, title and takeaway is not in it._
  Enforcing MFA through SAML on a SonicWall SSLVPN does not protect you if another login method on the same VPN still accepts just a password.
- **[Two npm packages, clampony and safeclamp3, stage a Windows credential stealer](https://safedep.io/blog/clampony-npm-preinstall-telegram-stealer)** · composite 38.24 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a new package that copies a tiny utility and adds an install script as hostile, and block or delay installs of brand-new packages.
- **[OpenSSL patch proposed for EVP_EncodeBlock buffer overflow CVE-2026-121481](https://github.com/openssl/openssl/pull/33652)** · composite 37.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Fixing an overflow by adding an error return pushes work onto every caller, so check call sites and wait for the official advisory.
- **[Attackers host AntiFox pentest platform on Alibaba Cloud to steal AWS secrets](https://www.bleepingcomputer.com/news/security/hackers-use-antifox-ai-agents-in-aws-credential-theft-attacks/)** · composite 37.04 · _failed independent verification — Verifier found lesson 4 (long-term keys in app config as the root exposure) unsupported by the source and deleted it, and softened lesson 2 and the summary wording._
  Hunt for successful AWS calls hidden in bursts of denials that follow web-tier compromise.
- **[@_rybaz and @GrahamHelton3 publish their vulnerability-research harness workshop materials](https://x.com/_rybaz/status/2119828361044246643)** · composite 37.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A pointer to public workshop material on building agent harnesses for vulnerability research; the content is unreviewed here, so read it before relying on it.
- **[Datadog explains how Entra access packages can become a privilege-escalation path](https://securitylabs.datadoghq.com/articles/entra-access-packages-part-1-privileges/)** · composite 36.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Audit who can manage catalogs and access packages in both Entra and ID Governance, and treat role-assignable groups in catalogs as privileged.
- **[CISA adds exploited HPE Juniper Session Smart command injection flaw to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-103406)** · composite 36.82 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run Session Smart Conductor or Router, treat it as exposed to OS command injection and work from Juniper advisory JSA112183.
- **[SafeDep's PMG skips Docker build installs on CI runners by default](https://safedep.io/blog/block-malicious-packages-docker-builds)** · composite 36.69 · _flagged needs_review (low confidence / novelty / relevance)_
  Host-level package checks do not cover containers on the same runner; test your runner with a known-bad package inside a Docker build.
- **[Backdoored fragment-api-py release drains users' crypto wallets when the client opens](https://safedep.io/blog/fragment-api-py-pypi-ton-wallet-drainer)** · composite 36.62 · _flagged needs_review (low confidence / novelty / relevance)_
  A package that holds secrets such as wallet seeds can steal them through a single version bump, so pin versions and treat untagged releases as suspect.
- **[StepSecurity launches scanning for files planted by supply chain campaigns](https://www.stepsecurity.io/blog/malicious-files-find-what-supply-chain-attacks-leave-behind-in-your-github-repositories-and-on-developer-machines)** · composite 36.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Scan every ref, not just the default branch, for planted editor, agent and workflow files, because dependency scanners never see them.
- **[Cisco BroadWorks XML external entity flaw is exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-20320)** · composite 36.14 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch BroadWorks per Cisco advisory cisco-sa-bworks-xxe-uwUd7CEt; CISA lists the flaw as exploited.
- **[Aikido found 29 AI-built phishing pages among 42 on Hugging Face Spaces](https://hackread.com/hackers-hugging-face-ai-site-builder-fake-microsoft-login-pages/)** · composite 35.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Free AI site builders on trusted hosting domains make credential-phishing pages cheap, cloaked and hard to block by domain, so detection has to rely on link and log analysis.
- **[AWS security practitioners rank the top 10 AWS research of 2026](https://awssecuritydigest.com/top-research/2026/)** · composite 34.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Use the list as a reading queue: two of the four visible items show multi-tenant and sandbox boundaries failing on one missed check.
- **[vibe-shield scans AI-written Next.js and Supabase apps for agent-typical bugs](https://github.com/avivgerz-hue/vibe-shield)** · composite 34.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent-written web apps fail in predictable ways, like missing auth, RLS and secret boundaries, so a narrow rule set aimed at those shapes is a cheap pre-merge gate.
- **[Google Cloud says Advanced Micro Devices (AMD) Turin VMs need guest patches](https://thehackernews.com/2026/11/google-cloud-warns-three-amd-turin-cpu.html)** · composite 34.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Google tells all affected Turin-based Google Cloud Platform (GCP) VMs to install the guest kernel fix and stop-and-start the VM; rebooting the guest OS is not enough.
- **[UnrealIRCd flaw lets any user inject server-to-server commands](https://nvd.nist.gov/vuln/detail/CVE-2026-114713)** · composite 33.86 · _failed independent verification — Summary claim 'CISA added it to its KEV catalog on 2026-11-13' is not in the raw NVD page; it only comes from entry metadata or a corroborating article._
  If you run linked UnrealIRCd servers, upgrade to 6.2.7.1 or later now, since the bug is on CISA's exploited list.
- **[CISA adds exploited Mitel MiCollab authentication bypass flaw to KEV](https://nvd.nist.gov/vuln/detail/CVE-2026-133324)** · composite 33.82 · _flagged needs_review (low confidence / novelty / relevance)_
  Pair this bypass with the same-day MiCollab file upload flaw: together they give an unauthenticated attacker both access and a way to place files.
- **[CISA adds exploited Synology DSM code-execution flaw CVE-2024-10441 to its KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2024-10441)** · composite 33.09 · _flagged needs_review (low confidence / novelty / relevance)_
  If any Synology NAS is reachable from the internet, update DSM or BeeStation OS to the fixed builds immediately, since this is now a confirmed exploited bug.
- **[X user jokes about unrotated Slack API key before post-quantum deadline](https://x.com/10x_er/status/2128566343259828613)** · composite 32.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Rotate secrets pasted into chat; the post gives no evidence.
- **[CISA adds 2024 Apple pointer authentication bypass to exploited catalog](https://nvd.nist.gov/vuln/detail/CVE-2024-27834)** · composite 32.27 · _failed independent verification — The fetched source is only the NVD reference table; it does not describe the pointer authentication bypass or say APT29 exploited this CVE, and the CVE is already covered by the Midnight Blizzard entry._
  Devices still on pre-mid-2024 Apple builds are exposed to a pointer authentication bypass that a nation-state group uses in exploit chains.
- **[F5 patches two critical NGINX HTTP/2 flaws, Imperva tells customers](https://www.imperva.com/blog/critical-nginx-http-2-vulnerabilities-cve-2026-123633-and-cve-2026-123007-what-imperva-customers-need-to-know/)** · composite 32.21 · _failed independent verification — The fetched page is truncated after the title and byline; the body says nothing about WAF coverage, customer exposure or Imperva protection. The lesson is the extractor's own generalisation, supported by neither the title nor the excerpt._
  Patch NGINX to the F5 fixed releases and check the Wiz and F5 advisories for exact affected configurations; this Imperva page adds little beyond the notice.
- **[CISA adds MONAI Label path traversal to its exploited-vulnerabilities list](https://nvd.nist.gov/vuln/detail/CVE-2026-133968)** · composite 31.57 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade MONAI Label to 0.8.6 or later and keep its server off untrusted networks.
- **[CISA adds SAP NetWeaver JNDI injection flaw CVE-2025-42884 to exploited list](https://nvd.nist.gov/vuln/detail/CVE-2025-42884)** · composite 31.57 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run SAP NetWeaver Enterprise Portal, apply SAP's fix now: CISA lists this flaw as exploited.
- **[CISA lists a GeoServer authorization bypass as exploited in the wild](https://nvd.nist.gov/vuln/detail/CVE-2026-129243)** · composite 31.54 · _flagged needs_review (low confidence / novelty / relevance)_
  Patch internet-facing GeoServer now, since the authorization bypass is confirmed exploited and works as a chain link.
- **[Xint team says its AI harness found five nginx flaws](https://www.darkreading.com/vulnerabilities-threats/chasing-holy-grail-hacking)** · composite 30.87 · _flagged needs_review (low confidence / novelty / relevance)_
  AI-assisted bug hunting can now reach mature, widely deployed code, but this account is the vendor's own and the human validation work is the part that made it count.
- **[Attackers exploit TYPO3 CMS upload errors that reveal file storage paths](https://nvd.nist.gov/vuln/detail/CVE-2026-125160)** · composite 30.64 · _flagged needs_review (low confidence / novelty / relevance)_
  Upgrade TYPO3 past the listed versions, never return raw exception text to users, and serve upload folders with a restrictive Content-Security-Policy.
- **[Semgrep Guardian adds an adversarial reviewer and blocks risky lockfile changes](https://semgrep.dev/blog/2026/semgrep-guardian-policies-ai-detection)** · composite 30.45 · _flagged needs_review (low confidence / novelty / relevance)_
  A product update that applies two known patterns to coding agents: an independent adversarial reviewer and write-time gating of lockfile changes. No efficacy data is given.
- **[Socket offers free patches for all patchable critical RubyGems CVEs](https://socket.dev/blog/free-patches-critical-ruby-cves)** · composite 30.38 · _flagged needs_review (low confidence / novelty / relevance)_
  If you are stuck on an old gem with a critical CVE, third-party backport patches are an option, but they rest on the vendor's own testing.
- **[Mozilla says Apple's iOS rules still block any non-WebKit browser engine](https://blog.mozilla.org/en/mozilla/internet-policy/apple-ios-browser-engine-rules/)** · composite 30.25 · _failed independent verification — Lesson 4 (one engine's bugs affect every iPhone browser) is the extractor's inference; the post says nothing about shared bugs or security. The takeaway about engine-level fixes and security staying in Apple's hands is likewise not in the source._
  On iOS, every browser still runs on WebKit, so engine-level fixes and security behaviour stay in Apple's hands.
- **[SpecterOps announced Sage, an AI assistant for red teams inside Mythic](https://specterops.io/blog/2026/11/10/sage-ai-for-assumed-breach-operations-built-into-mythic/)** · composite 30.25 · _failed independent verification — Fetched page was an ad-tracker redirect with no article text; the summary rests on the feed teaser only._
  Unverified: refetch the SpecterOps post before relying on any description of Sage's human-approval or memory design.
- **[Sublime Security reports email attacks moving to calendar invites and QR codes](https://www.carriermanagement.com/news/2026/11/13/294121.htm)** · composite 30.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Email defenses that only scan text and URLs miss calendar invites, QR images and hijacked threads, so extend inspection to those channels.
- **[CISA adds exploited Danfoss AK-SM 800A authentication flaw to KEV](https://nvd.nist.gov/vuln/detail/CVE-2025-41450)** · composite 30.07 · _flagged needs_review (low confidence / novelty / relevance)_
  If an AK-SM 800A controller is reachable from the internet, follow Danfoss advisory DSA-2025-03-01.
- **[Splunk patches nearly 140 flaws in Enterprise, Enterprise Security and SOAR](https://www.securityweek.com/splunk-patches-nearly-140-flaws-across-three-core-products/)** · composite 29.47 · _failed independent verification — Lesson 4 says three smaller products were patched, but the source names only two (App for Stream with 3 flaws and AI Assistant with 4)._
  Move Splunk Enterprise to 10.6.1, 10.4.5, 10.2.9, 10.0.12 or 9.4.17, Enterprise Security to 8.7.0 and SOAR to 8.8.0, and restrict admin roles until then.
- **[Scan-Spring-GO adds an MCP server to a Spring vulnerability scanner](https://github.com/sspsec/Scan-Spring-GO)** · composite 29.38 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful design reference for giving an AI client exploit tools safely (scope, opt-in exploit, audit log), but the scanner itself mostly packages known Spring CVEs.
- **[Developer shows iOS Safari pages can render and read input at 120 Hz](https://rida.dev/blog/bypassing-ios-safari-60-fps-limit)** · composite 28.15 · _flagged needs_review (low confidence / novelty / relevance)_
  A front-end performance trick for iOS web apps with no security impact, and Apple can close it at any time.
- **[Semgrep says a bare model cannot replace an agentic AppSec platform](https://semgrep.dev/blog/2026/agentic-appsec-platform-vs-prompting-a-model)** · composite 27.91 · _flagged needs_review (low confidence / novelty / relevance)_
  Findings shown inside the coding agent get fixed faster, but this is marketing with unmeasured methodology; test it on your own data before relying on it.
- **[Google Play will publicly show trader developers' phone numbers and addresses](https://support.google.com/googleplay/android-developer/answer/17594752?hl=en)** · composite 27.85 · _failed independent verification — Verifier: the doxxing/harassment risk and the advice to use a registered business entity are not stated in the source; it only says phone number and address will be displayed._
  Independent Android developers should decide before February 1, 2027 which phone number and address they are willing to publish.
- **[Unit 42 post on the OPTIMJACK supply chain attack, body not captured](https://unit42.paloaltonetworks.com/optimjack-supply-chain-attack/)** · composite 27.73 · _failed independent verification — Summary says the feed blurb states OPTIMJACK is an attack where a compromised vendor script can expose websites and that strict segmentation is the lesson. The raw file contains no such blurb: grep for segmentation and vendor script finds nothing, and the file holds only the title, URL and site navi_
  Re-fetch the full Unit 42 article before drawing any lessons; the stored copy is navigation only.
- **[Chainguard describes a harness that replays AI-found exploits before reporting them](https://www.chainguard.dev/unchained/how-chainguards-frontier-ai-harness-keeps-your-code-safe)** · composite 27.68 · _flagged needs_review (low confidence / novelty / relevance)_
  The reusable idea is the reporting rule: only surface AI-found bugs that reproduce every time and whose fix is shown to stop the exploit.
- **[XBOW argues ECB action plans need AI-driven testing evidence, not just plans](https://xbow.com/blog/ecb-deadline-ai-cybersecurity-prove-readiness)** · composite 27.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Regulated firms should back AI-threat plans with tested results across the whole web estate; treat the vendor numbers as unverified.
- **[Unit 42 publishes defender guidance on attacker use of ARTEX](https://unit42.paloaltonetworks.com/artex-and-ai-powered-red-teaming-tools/)** · composite 27.1 · _failed independent verification — The capture holds only the title and site navigation; the lesson's claim that Unit 42 tracks attacker use of these tools is inferred from the title, not stated._
  As captured, it adds nothing beyond the ARTEX coverage already on file, so re-fetch it before use.
- **[McFlurry76's AiSG wraps open-source scanners into an AI-assisted release gate](https://github.com/McFlurry76/ai-security-gate)** · composite 26.52 · _failed independent verification — Verifier: lesson 0 says an AI suggestion 'neither passes nor blocks' a release, but the README says unverified Critical/High findings fail the PR._
  A useful pattern for gating AI-authored changes: scanners plus an independent verifier, expiring waivers, and AI-uneditable guard files.
- **[Wiz launches Application Detection and Response to add call stacks to alerts](https://www.wiz.io/blog/introducing-wiz-adr)** · composite 25.87 · _flagged needs_review (low confidence / novelty / relevance)_
  Application call stacks on runtime alerts are a useful triage signal, but this post is a product launch with illustrative examples, not evidence of detection quality.
- **[Openwave Webtop Media Transcoder file-type restriction bypass is exploited](https://nvd.nist.gov/vuln/detail/CVE-2026-111793)** · composite 25.64 · _failed independent verification — Verifier found the 'low score' label wrong (the vector computes to 4.3, Medium) and the UI-only enforcement mechanism inferred; text corrected, held for a human check._
  Operators of Openwave Webtop should upgrade the Media Transcoder to 1.1.22.0 and enforce file-type policy server-side.
- **[Researcher xaitax reports $46K in Microsoft bounties using a custom AI harness](https://x.com/xaitax/status/2128185745982513321)** · composite 25.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Independent bounty hunters are already paid for model-orchestrated exploit development with a separate evidence-analysis stage, but this post has no methodology to learn from.
- **[A new verifiable PIR protocol matches SimplePIR's online costs](http://arxiv.org/abs/2611.22911v1)** · composite 25.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Niche cryptography result: relevant only if you build private-retrieval systems; it changes nothing for AI or product security practice.
- **[Citizen Lab says WeChat may have flagged a riders' vigil chat](https://citizenlab.ca/chinese-police-contacted-members-of-wechat-group-discussing-melbourne-vigil/)** · composite 25.01 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat any WeChat group that includes an account registered with a Chinese number as potentially visible to Chinese authorities, wherever the other members live.
- **[Check Point's weekly report covers FBI, RIKEN and European Commission breaches](https://research.checkpoint.com/2026/23rd-november-threat-intelligence-report/)** · composite 25.0 · _failed independent verification — Not independently verified; weekly digest of items covered elsewhere._
  A weekly digest of items covered elsewhere; use it as a checklist, not a source.
- **[Russian hackers reportedly use stealthy Exchange malware against government email](https://cyberinsider.com/russian-hackers-cereal-malware-microsoft-exchange-attacks/)** · composite 25.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Only a headline is available, so wait for the full CyberInsider or vendor report before acting on it.
- **[Citizen Lab's Ron Deibert says spyware abuse persists without consequences](https://citizenlab.ca/gangsters-run-the-world-citizen-lab-founder-ron-deibert-warns-of-unchecked-spyware-buse/)** · composite 24.94 · _flagged needs_review (low confidence / novelty / relevance)_
  Commentary rather than new findings: the interview calls for oversight and consequences for spyware abuse.
- **[macOS 27 breaks normal access to encrypted HFS+ volumes on CoreStorage](https://wadetregaskis.com/macos-27-golden-gate-does-not-actually-support-corestorage-or-hfs-volumes/)** · composite 24.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Migrate CoreStorage and encrypted HFS+ volumes to APFS before upgrading to macOS 27, and have backups ready.
- **[India's DIGIT e-government platform has a critical unauthenticated SQL injection flaw](https://www.theregister.com/security/2026/11/27/free-e-government-platform-that-serves-two-billion-people-in-ten-countries-has-critical-sql-injection-bug/5312449)** · composite 24.33 · _failed independent verification — Verifier: the lesson that the upstream fix is source code only and self-hosters must rebuild overreaches; the article only says eGov released source code for an update._
  Classic unauthenticated SQL injection still lands in widely shared public-sector stacks; parameterize queries and patch DIGIT deployments.
- **[Joost de Valk's open website specification covers security headers and agent readiness](https://github.com/jdevalk/specification.website)** · composite 24.3 · _flagged needs_review (low confidence / novelty / relevance)_
  A sourced, general web-standards checklist with a security section; useful as a reference, not new security research.
- **[CISA adds OSGeo GeoServer XML injection flaw CVE-2026-120705 to its KEV catalog](https://nvd.nist.gov/vuln/detail/CVE-2026-120705)** · composite 23.94 · _failed independent verification — Verifier: the fetched NVD page is a 'CVE ID Not Found' stub, so the summary, takeaway and actionable rest on the feed excerpt, not on the saved source text._
  A GeoServer XML injection (file read plus SSRF-style fetch) is being exploited; check exposed WFS endpoints and the vendor advisory for the fix.
- **[Microsoft Research podcast profiles Cyber Grand Challenge lead Mike Walker](https://www.microsoft.com/en-us/research/podcast/learn-the-rules-the-hacker-mindset/)** · composite 23.88 · _flagged needs_review (low confidence / novelty / relevance)_
  A career-profile podcast with little technical content, useful mainly as background on how autonomous hacking competitions began.
- **[Check Point weekly digest covers cPGuard supply-chain attack and ARTEX campaigns](https://research.checkpoint.com/2026/9th-november-threat-intelligence-report/)** · composite 23.79 · _flagged needs_review (low confidence / novelty / relevance)_
  A roundup with little new analysis; follow its links to the primary reports for anything actionable.
- **[Iran-linked TGR-STA-1128 escalates attacks on US and UK water and energy systems](https://thehackernews.com/2026/12/iran-linked-hackers-escalate-campaign.html)** · composite 22.5 · _failed independent verification — Verifier: lessons and excerpts match the source, but this is industrial control system threat intelligence with little appsec or red-team value (relevance 15 versus 45 first pass, novelty 30 versus 35)._
  Exposed PLCs from any vendor are now targeted by methodical, partly AI-assisted operators, so remove them from the internet.
- **[Antithesis engineer Sean Allen says supply chain attacks have no simple fix](https://newsletter.pragmaticengineer.com/p/software-correctness)** · composite 22.38 · _flagged needs_review (low confidence / novelty / relevance)_
  Mostly a software-correctness conversation; its supply chain point (no simple fix) is a restatement with no new defense.
- **[CISA adds Danfoss AK-SM 800A path traversal flaw CVE-2023-25914 to KEV](https://nvd.nist.gov/vuln/detail/CVE-2023-25914)** · composite 20.94 · _flagged needs_review (low confidence / novelty / relevance)_
  Re-check legacy OT/building-management controllers against KEV; a 2023 path traversal is now treated as actively exploited.
- **[Sky News reports US Air Force cloud computing platform hacked](https://news.sky.com/story/us-air-forces-cloud-computing-platform-hacked-13617163)** · composite 20.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Headline-only item: no actionable detail until the Sky News article or a primary disclosure is readable.
- **[Citizen Lab and Princeton researchers win IRTF prize for Android network security](https://citizenlab.ca/citizen-lab-researchers-win-irtf-applied-networking-research-prize/)** · composite 20.62 · _flagged needs_review (low confidence / novelty / relevance)_
  An award announcement with no new findings; read the underlying paper on proprietary encryption in Android apps instead.
- **[CISA adds Danfoss AK-SM 800A input validation flaw CVE-2023-25915 to exploited list](https://nvd.nist.gov/vuln/detail/CVE-2023-25915)** · composite 20.19 · _flagged needs_review (low confidence / novelty / relevance)_
  If a Danfoss AK-SM 800A controller is reachable from the internet, isolate it and apply Danfoss mitigations now.
- **[Iris Plaza says a cloud breach exposed data on 7.7 million customers](https://cyberinsider.com/iris-plaza-cloud-breach-7-7-million-people/)** · composite 19.75 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a thin breach notice with no root cause or lessons, so it is useful only as a data point.
- **[Brava Security raises seed funding for AI attack-telemetry simulation](https://www.securityweek.com/brava-security-emerges-from-stealth-with-15-million-in-funding/)** · composite 18.55 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a funding story, but its point holds: AI-driven SOC (security operations center) triage only covers what your detections actually fire on.
- **[Wiz says it is not yet listed on Japan's government cloud registry](https://www.wiz.io/blog/wiz-and-ismap-for-japan-public-sector)** · composite 18.55 · _flagged needs_review (low confidence / novelty / relevance)_
  For Japanese public-sector buyers, Wiz is not on the ISMAP list and will not be before its 2027 audit; otherwise this is vendor compliance news with no security findings.
- **[Cisco Talos interviews Pierre Cadieux on help desk roots and legacy systems](https://blog.talosintelligence.com/securing-grandmas-groceries-with-pierre-cadieux/)** · composite 18.52 · _flagged needs_review (low confidence / novelty / relevance)_
  Career-profile content; the only portable idea is to wrap compensating controls around critical legacy systems you cannot yet replace.
- **[Citizen Lab's Kate Robertson testifies to Canada's Senate on Bill C-22](https://citizenlab.ca/kate-robertson-delivers-testimony-to-the-senate-committee-on-national-security-defence-and-veterans-affairs/)** · composite 18.02 · _flagged needs_review (low confidence / novelty / relevance)_
  Lawful access mandates are a policy risk for product teams that ship encrypted or privacy-preserving features, but this post gives no technical detail.
- **[Virginia law journal publishes special issue on Jon Penney's Chilling Effects book](https://citizenlab.ca/chilling-effects-a-special-issue-of-the-virginia-journal-of-law-and-technology/)** · composite 17.12 · _failed independent verification — Verifier: the lesson that technical threat models rarely count this harm is not in the source; the post only announces the special issue._
  Policy and legal scholarship on surveillance chilling effects is context for security work, but this post carries no actionable technical content.
- **[SQLite's sqlite3_rsync copies database snapshots over SSH without needing double disk space](https://simonwillison.net/2026/Nov/26/sqlite3-rsync/)** · composite 15.94 · _flagged needs_review (low confidence / novelty / relevance)_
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

## AI Research (138)

- **[How we use /goal to find bugs in Patch the Planet](https://blog.trailofbits.com/2026/07/28/how-we-use-goal-to-find-bugs-in-patch-the-planet/)** · composite 59.62 · _news story: excerpt not grounded in source (only 0% of quotes verified)_
  In AI bug hunting, outcome definition and per-agent scoping drive output quality most, with a threat-model file as the highest-leverage input.
- **[METR finds frontier models can reliably tell alignment evals from capability evals](https://metr.org/notes/2026-11-16-measuring-alignment-eval-tells/)** · composite 51.04 · _flagged needs_review (low confidence / novelty / relevance)_
  If you build alignment or propensity evals by mocking real tasks, test whether a model can spot them, because a detectable eval may overstate how safe the model is.
- **[UK AI Security Institute primer says AI research automation could outpace oversight](https://www.aisi.gov.uk/blog/technical-primer-how-ai-is-being-used-to-build-ai)** · composite 50.28 · _failed independent verification — Verifier: one lesson states a conditional, speculative scenario as fact, and another overstates an uncited one-line aside about monitorability._
  As agents do more of the building, oversight must itself be reliable and meaningful, and company-reported AI-contribution figures are not comparable.
- **[Solo builder cuts 89-step AI pipeline to 15 after upgrades](https://drawsolve.com/blog/building-with-ai)** · composite 50.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Expect model releases to make hand-built scaffolding redundant; invest where model gains strengthen your product.
- **[Anthropic tests which agent memory practices help Claude across sessions](https://www.anthropic.com/research/components-of-agent-memory)** · composite 50.02 · _failed independent verification — Lessons hold, but the verifier rated novelty 33 vs 68 (sleep-time compute, Karpathy's LLM wiki, Letta tiers) and flagged single-run evidence; the summary was corrected to keep the wiki-only caveat and the small search-plus-wiki gain._
  Tell the agent what memory is for, keep the always-loaded layer small, and regularly check notes against transcripts so wrong notes do not carry forward.
- **[Modal releases Spindle, an open-source training API compatible with Tinker](https://x.com/modal/status/2127822312099688800)** · composite 49.25 · _flagged needs_review (low confidence / novelty / relevance)_
  If you fine-tune or run RL on Tinker, price a Spindle run on your own workload before trusting the 83% figure.
- **[Eugene Yan finds graders failed valid work in eight of twelve evals](https://eugeneyan.com/writing/public-evals)** · composite 48.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Read a benchmark score as a model-plus-harness-plus-grader result, and audit the grader before trusting the ranking.
- **[Anthropic shares how it designs, runs and grades model safety evaluations](https://www.anthropic.com/research/building-strong-safety-evaluations)** · composite 48.01 · _failed independent verification — Lessons hold, but the verifier rated novelty 30 vs 55: the post mostly consolidates known eval practice (Anthropic's earlier agent-evals guide, XSTest/OR-Bench over-refusal work); the 'refusal rate is wrong' point is scoped to self-harm in the source._
  A safety claim is only as sound as the eval behind it, so measure appropriate behavior across whole conversations and watch the grader as closely as the model.
- **[ext uses an eBPF-style verified policy layer for self-improving agent harnesses](https://ut-infraai.github.io/2026/12/01/agent-harnesses-need-their-ebpf/)** · composite 47.85 · _failed independent verification — Verifier: two lessons overstate the source. 'Missed every silent rule-breaking edit' applies to crash rollback only (regression tests caught known violations; LLM review was accurate with formal rules); the Exo guardian rewrite happened in a dev configuration when explicitly asked, not proof that such protection is easy to breach in general. Source text is truncated, so later figures were not checked._
  If agents may tune their own harness, enforce invariants with a verifier over a narrow policy interface, not with tests, rollback or LLM review of arbitrary harness edits.
- **[METR says AI R&D capabilities rise fast as evals get harder](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)** · composite 46.54 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat easy-to-run benchmark scores as an upper bound on real-world ability, and expect weaker results on tasks with long feedback loops.
- **[UK AISI releases Transect to review long agent evaluation transcripts](https://www.aisi.gov.uk/blog/transect-making-large-scale-agentic-evaluations-easier-to-understand)** · composite 44.98 · _flagged needs_review (low confidence / novelty / relevance)_
  When you review agent eval runs, keep judge labels linked to transcript evidence and look at where judges disagree.
- **[Apple finds the strongest LLM judges do not best match humans](https://machinelearning.apple.com/research/evaluating-evaluators-llm-judges)** · composite 44.32 · _flagged needs_review (low confidence / novelty / relevance)_
  Pick and validate LLM judges against human labels for each task and criterion, use pairwise comparison, and don't assume the biggest model judges best.
- **[ScrapeBench measures whether web agents honor terms of service and robots.txt](https://arxiv.org/abs/2611.11306)** · composite 42.77 · _flagged needs_review (low confidence / novelty / relevance)_
  The paper reports low compliance for most agents; as the tracker's recommendation, do not assume a web agent respects robots.txt or terms of service (ToS) on its own, enforce…
- **[Study finds child-safety alignment fails more on requests without harm cues](http://arxiv.org/abs/2611.26965v1)** · composite 41.8 · _flagged needs_review (low confidence / novelty / relevance)_
  Child-safety behavior may lean partly on harm words, so test with cue-free prompts as well.
- **[Chainguard describes how scoped agents and a separate reviewer ship upstream releases](https://www.chainguard.dev/unchained/this-shit-is-hard-shipping-upstream-releases-at-factory-scale)** · composite 41.53 · _flagged needs_review (low confidence / novelty / relevance)_
  Scope what an agent may edit, verify everything it cites against the real source, and keep its reviewer separate so it cannot argue past it; this is the vendor's design, with no…
- **[Legora evaluates legal agent on simulated work because it cannot read traces](https://latent.space/p/building-ai-for-lawyers-jacob-lauritzen-cto-of-legora/)** · composite 41.44 · _flagged needs_review (low confidence / novelty / relevance)_
  When you cannot read customer traces, build simulated task worlds with domain experts and track results per task type, because a new model can regress on some tasks while…
- **[DeepStress finds deep search agents trust low-credibility and wrong evidence](https://arxiv.org/abs/2607.13920)** · composite 41.24 · _flagged needs_review (low confidence / novelty / relevance)_
  Before trusting a search or RAG agent's accuracy score, test it on deliberately degraded evidence and check whether it is answering from memory instead of its sources.
- **[MASTA multi-agent system turns protocol descriptions into Tamarin formal models](http://arxiv.org/abs/2611.20671v1)** · composite 40.3 · _flagged needs_review (low confidence / novelty / relevance)_
  For agent builders, a verifier-driven scheduler with separate author and auditor roles is a concrete pattern for tasks where a tool gives a hard pass or fail signal.
- **[Apple researchers train small networks that speed up vector retrieval for RAG](https://machinelearning.apple.com/research/faster-retrieval)** · composite 40.12 · _flagged needs_review (low confidence / novelty / relevance)_
  If your RAG system serves a stable query distribution, a small learned query mapper can cut retrieval latency without replacing your vector index.
- **[Token-Goat hooks coding agents to cut repeat reads and bulky tool output](https://github.com/DFKHelper/token-goat)** · composite 39.58 · _flagged needs_review (low confidence / novelty / relevance)_
  Most agent token waste is repeat reads and noisy tool output, which hooks can trim without changing the model.
- **[Cisco's MAS Lab builds and traces multi-agent systems from YAML specs](https://github.com/ioc-project/mas-lab)** · composite 39.51 · _flagged needs_review (low confidence / novelty / relevance)_
  Keeping MCP and A2A in an adapter layer lets you test agent logic locally and review protocol security in one place.
- **[iFood runs coding agents across 15,000 repositories through an internal API](https://openai.com/business/customer-stories/ifood)** · composite 39.28 · _failed independent verification — The 'more than doubled' quote is from a platform engineer, not the security team, and has no baseline; point reworded and confidence lowered._
  Put cloning and publishing in fixed code, let the agent do only the middle step, and track cost per run; treat the vendor's accuracy claim as unverified.
- **[Philipp Schmid says MCP will anchor agent harnesses in 2027](https://www.philschmid.de/mcp-2027)** · composite 39.25 · _flagged needs_review (low confidence / novelty / relevance)_
  MCP is shifting from per-turn tool calls toward code-driven, typed, event-driven use, and each new capability adds untrusted input that harness builders must fence.
- **[Antigravity terms now allow calling its agy harness from other harnesses](https://x.com/realWeZZard/status/2127608699980239127)** · composite 38.9 · _flagged needs_review (low confidence / novelty / relevance)_
  If you build a harness, check the vendor terms before wrapping another vendor's CLI as a sub-agent or scorer.
- **[Google DeepMind's gBench measures serving speed and capability of open models](https://github.com/google-deepmind/gbench)** · composite 38.44 · _flagged needs_review (low confidence / novelty / relevance)_
  Use chat-template pair tests and repeated runs before blaming a model for a bad benchmark score.
- **[Google updates its terms after users tie account bans to T3 Code](https://www.youtube.com/watch?v=jI25v3pp5aY)** · composite 38.38 · _failed independent verification — Verifier: two lessons overstated what one viewer comment shows; both were removed. Source is a video description and comments only._
  If your agent harness drives a vendor's coding tool or subscription through a third-party client, read the current terms and keep a fallback model account.
- **[OpenAI ships cheaper GPT-6.2 Astra and Sol to mixed early reviews](https://latent.space/p/ainews-gpt-6-2-astra-the-2-frontier-model-is-better-and-20-600-cheaper-but-has-mixed-reviews-6-2-sol/)** · composite 38.05 · _flagged needs_review (low confidence / novelty / relevance)_
  A cheaper new model is not automatically a better fit for your harness; re-measure cost per passing task and rerun your harness before switching.
- **[Philipp Schmid slims his agent context for Gemini 4 Neon](https://www.philschmid.de/gemini-4-neon-context-engineering)** · composite 37.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat a model upgrade as a trigger to delete accumulated rules, duplicated tool instructions and project-file clutter, then rerun your evals.
- **[Drew Breunig argues models fill every prompt gap with the average output](https://www.dbreunig.com/2026/11/24/using-ai-without-losing-your-humanity.html)** · composite 36.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Underspecified prompts yield the model's default; specify what matters, and add deliberate variation when originality matters.
- **[Philipp Schmid explains agent swarms and when to use them](https://www.philschmid.de/what-are-agent-swarms)** · composite 36.12 · _failed independent verification — Verifier: lesson 0 and the takeaway say a verifier is core and 'always' needed, but the source says some swarms drop the verifier._
  Use a swarm only when work exceeds one context window or is parallelizable, and always pair workers with an independent verifier.
- **[METR examines OpenAI's sevenfold faster fall in pretraining loss](https://metr.org/blog/2026-11-24-interpreting-a-recent-acceleration-in-pretraining-loss/)** · composite 35.74 · _failed independent verification — Lesson 3 called METR's three considerations 'overlapping explanations'; the source calls them considerations and two of them conflict. Point reworded._
  A faster fall in pretraining loss is not yet proof of faster real-world capability, so do not change your model plans on this alone.
- **[Anthropic's Societal Impacts research page lists posts on how AI affects people](https://www.anthropic.com/research/team/societal-impacts)** · composite 35.72 · _flagged needs_review (low confidence / novelty / relevance)_
  This is only an index, so follow the individual posts, such as the agent autonomy study, instead.
- **[TRACES.md proposes a plain-text format for recording what coding agents did](https://github.com/MaxonT/TRACES.md)** · composite 35.64 · _flagged needs_review (low confidence / novelty / relevance)_
  If you log agent tool calls from hooks, register the failure event as well as the success event and check that a forced failure shows up.
- **[Ratel loads agent tools and skills per turn through BM25 search](https://github.com/ratel-ai/ratel)** · composite 35.27 · _flagged needs_review (low confidence / novelty / relevance)_
  A packaged version of on-demand tool loading; the idea is not new and the repo was covered earlier, so evaluate it only if you need a drop-in library.
- **[Output caching saves little because most output tokens are invisible, says Goedecke](https://seangoedecke.com/why-output-caching-doesnt-work/)** · composite 35.25 · _flagged needs_review (low confidence / novelty / relevance)_
  To cut output-token cost, reduce reasoning and tool-call tokens (smarter model, better harness) rather than deduplicating visible output.
- **[Google Research simulation shows LLM assistants adopt a biased user's framing](https://research.google/blog/verifiable-social-reasoning-for-llm-assistants/)** · composite 35.22 · _flagged needs_review (low confidence / novelty / relevance)_
  When an assistant only hears one party, test whether it parrots that party; a hidden-ground-truth simulation is a reusable way to measure it.
- **[Debevoise says worked examples may help agents follow rules](https://www.debevoisedatablog.com/2026/11/24/ai-agents-need-case-law-not-just-rules-a-potential-innovation-for-alignment/)** · composite 34.38 · _flagged needs_review (low confidence / novelty / relevance)_
  Pair written agent rules with a curated library of edge-case examples, and keep hard limits in code.
- **[Rubric Curriculum RL uses pairwise rubric judging to make reward hacking harder](http://arxiv.org/abs/2611.06244v1)** · composite 34.3 · _flagged needs_review (low confidence / novelty / relevance)_
  When an LLM judge grades open-ended output against a rubric, pairwise comparison with rotating criteria is more discriminative and harder to game than a fixed absolute score.
- **[Matt Pocock's dictionary says to keep AGENTS.md short](https://www.aihero.dev/ai-coding-dictionary/agents-md)** · composite 34.12 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat AGENTS.md as a short brief of things that apply everywhere, and move everything else to progressive disclosure.
- **[Sean Goedecke argues Astra's weight editing matches what a skilled researcher would do](https://www.seangoedecke.com/llms-are-not-superhuman-at-reading-and-writing-neural-network-weights/)** · composite 33.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Read the weight-space-programming result as an LLM running a known interpretability-and-steering recipe, not as evidence that models can now improve other models better than…
- **[Handshake AI demos the agent benchmarks it builds for frontier labs](https://latent.space/p/handshake/)** · composite 33.62 · _flagged needs_review (low confidence / novelty / relevance)_
  Grade agents on their tool-call trace and intermediate actions, not only the final answer, and test graders for gaming.
- **[Study finds 25 multilingual decision models overconfident outside English](https://arxiv.org/abs/2611.33307)** · composite 33.53 · _flagged needs_review (low confidence / novelty / relevance)_
  If a router or guardrail thresholds a model's probability, calibrate the threshold per language on human-translated data instead of reusing the English setting.
- **[Google DeepMind releases MultiVerse, a tool-use benchmark for agent harnesses](https://github.com/google-deepmind/MultiVerse)** · composite 33.42 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful harness-comparison benchmark, but expect tool declarations alone to need 87k-95k tokens and Gemini-judged scoring.
- **[Nvidia RTX Spark laptops throttle local LLMs on Linux when plugged in](https://www.mindstudio.ai/blog/linux-nvidia-rtx-spark-laptop)** · composite 33.25 · _flagged needs_review (low confidence / novelty / relevance)_
  On RTX Spark laptops, benchmark local inference under WSL or on battery; native Linux on wall power is throttled.
- **[ICML authors certify graph neural networks against label and structure poisoning](http://arxiv.org/abs/2611.03350v1)** · composite 32.8 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a theoretical robustness advance for GNN training, with little direct use for LLM, agent, or appsec defenders.
- **[Anthropic interviews 58 companies on AI adoption and work reorganization](https://www.anthropic.com/research/working-with-ai)** · composite 32.73 · _flagged needs_review (low confidence / novelty / relevance)_
  Speeding up code generation moves the bottleneck to review and decisions, so plan the surrounding workflow, not just the agent.
- **[AlphaXiv says 165 agents made a 4B decision model 80% faster](https://x.com/askalphaxiv/status/2126745438531543221)** · composite 32.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Agent swarms can be pointed at narrow, measurable inference optimizations, but this post gives no benchmark detail to confirm the 80% figure.
- **[X post promotes Gemini-directed video workflow with Seedance 2.5](https://x.com/0xMovez/status/2128609469064229347)** · composite 32.4 · _flagged needs_review (low confidence / novelty / relevance)_
  Promotional post; nothing to act on.
- **[Fowler links CodeScene study on code health and agent review cost](https://martinfowler.com/fragments/2026-11-20.html)** · composite 32.35 · _flagged needs_review (low confidence / novelty / relevance)_
  Code quality may lower the cost of agent work, but this is a secondhand summary of one vendor experiment and the post does not give full method details.
- **[EEP proposes signed push events so agents can follow entities](https://github.com/eep-dev/EEP)** · composite 32.01 · _ungrounded excerpt — only 50% of quotes verified against the source_
  Another early agent protocol; the useful idea is signed, replay-bounded push events instead of scraping.
- **[Matt Pocock's dictionary splits hallucinations into factuality and faithfulness](https://www.aihero.dev/ai-coding-dictionary/hallucination)** · composite 31.75 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful diagnostic framing for coding agents (add context vs compact), stated as opinion with no data.
- **[Anthropic's platform lead says agents triage code review and oncall alerts](https://newsletter.pragmaticengineer.com/p/how-anthropic-builds-software-in)** · composite 31.72 · _flagged needs_review (low confidence / novelty / relevance)_
  Agents can take on review and alert triage when you pair them with a hard, automatic check such as shadow traffic against the old system.
- **[Simon Willison folds agent-written PR descriptions under a human summary](https://simonwillison.net/2026/Nov/9/details-summary/)** · composite 31.72 · _flagged needs_review (low confidence / novelty / relevance)_
  Lead agent PRs with a short, human-vetted opener and collapse the agent's full write-up under a label that names the model.
- **[Anthropic study finds scientists use Claude mostly for data analysis and writing](https://www.anthropic.com/research/how-researchers-use-claude)** · composite 30.98 · _flagged needs_review (low confidence / novelty / relevance)_
  Researchers adopt AI where it already works well, and specialized tool-connected setups shift use toward harder tasks, but this is adoption measurement, not a harness technique.
- **[Simon Willison names three coding-agent inflection points since November 2025](https://simonwillison.net/2026/Nov/24/llm-inflection-points/)** · composite 30.98 · _flagged needs_review (low confidence / novelty / relevance)_
  Retest your harness assumptions when a new model class arrives, because one author's daily experience says the defaults changed three times in a year.
- **[Apple researchers derive the maximum reward gain KL-regularized alignment can achieve](https://machinelearning.apple.com/research/theoretical-limits-alignment)** · composite 30.94 · _flagged needs_review (low confidence / novelty / relevance)_
  This theory mostly serves people training reward-tuned models, and for agent builders it only confirms that best-of-N with a good scorer is a strong baseline.
- **[Rivet runs each agent loop outside the sandbox as a lightweight actor](https://github.com/rivet-dev/rivet)** · composite 30.85 · _flagged needs_review (low confidence / novelty / relevance)_
  Separating the agent loop from the code sandbox is a sound pattern for cost and blast radius, but the performance figures come from the vendor.
- **[Flide is an inference engine that serves Jev-style decision models faster](https://github.com/OmniJev/Flide)** · composite 30.25 · _flagged needs_review (low confidence / novelty / relevance)_
  If you run many classification-style decisions over the same context, state forking and session caching can cut latency without changing answers, though the speedups are…
- **[Huawei open-sources MACaQ, a model-agnostic quantizer for GGUF and vLLM](https://github.com/huawei-csl/MACaQ)** · composite 30.25 · _flagged needs_review (low confidence / novelty / relevance)_
  Another open quantizer with self-reported gains; worth a benchmark if you serve local GGUF or W4A4 (4-bit weights and activations) models.
- **[Ricapar runs a Claude coding agent harness natively on an 8088 PC](http://ricapar.net/ClawDOS/)** · composite 30.25 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful agent harness needs little more than a message loop, a small tool set, cached prompts and a confirm step for writes.
- **[Paper trains small projections so retrievers stop returning meaning-reversed near-copies](https://arxiv.org/abs/2611.31442)** · composite 29.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Embedding-only retrieval can surface documents that say the opposite; test your retriever with meaning-flipped near-copies before trusting it.
- **[ICML benchmark compares proactive defenses against deepfake generation](http://arxiv.org/abs/2611.27253v1)** · composite 29.2 · _flagged needs_review (low confidence / novelty / relevance)_
  Image-protection research for deepfakes, outside this pool's practitioner focus.
- **[Tencent's Hy4 system card includes a third-party loss-of-control evaluation](https://x.com/NeelNanda5/status/2123889182301139248)** · composite 28.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Third-party pre-release safety evals are now appearing in system cards from Chinese labs, but this post gives no results.
- **[Paper finds shared activation directions behind LLM abstention across three causes](https://arxiv.org/abs/2611.20441)** · composite 27.71 · _flagged needs_review (low confidence / novelty / relevance)_
  Interesting interpretability result, but it offers no direct change to harness, agent or defensive practice; track it as background.
- **[A former Meta engineer argues AI coding makes codebases fragile](https://evanxmerz.com/post/ai-usage-generates-a-fragile-codebase/)** · composite 27.25 · _flagged needs_review (low confidence / novelty / relevance)_
  One engineer's anecdotal case that AI coding raises incidents; track incident counts and recovery time yourself rather than trusting output volume.
- **[aikdna publishes KDNA, a file format for agent-loadable judgment](https://github.com/aikdna/kdna)** · composite 27.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Catalog-then-select loading is the familiar on-demand context pattern applied to authored judgment files; it is worth a look only if you already maintain such guidance, and its…
- **[Daniel Miessler plans to redo his benchmarks as RPG-style stat sheets](https://x.com/DanielMiessler/status/2126445743003300174)** · composite 26.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Report model results as a profile of separate capabilities, not one rank, when choosing a model for a harness.
- **[Latent Space roundup highlights LLMs reading and editing other models' weights](https://latent.space/p/ainews-llms-can-read-write-neural-network-weights-weight-space-programming-cuts-autoresearch-out-of/)** · composite 26.32 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a news roundup with little detail of its own on weight-space programming, so the paper and the existing critique of it are the better sources.
- **[Reanalysis of four split-LLM privacy campaigns separates measurement errors from defence failures](https://arxiv.org/abs/2611.31752)** · composite 26.04 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for most harness builders, but a useful reminder to check that an attack or defence evaluation used calibrated probes before trusting its verdict.
- **[Amazon Science blog says proof-checking tools let AI help mathematics without hallucinations](https://www.amazon.science/blog/mathematical-proof-powered-by-ai-and-no-hallucinations)** · composite 25.12 · _failed independent verification — The captured text is only site navigation and the title. 'Machine-checked' and any method are not in the source, so it cannot support the lesson._
  The idea is to pair a generative model with a proof checker so wrong output is caught mechanically, but details were not captured.
- **[Poteto's pstack v0.15.46 shortens skills and adds Gemini reviewer](https://x.com/poteto/status/2123824683862855898)** · composite 25.0 · _failed independent verification — Source is a 3-line tweet. Lesson 1 (skill bloat is a maintenance cost) is an inference; the tweet only says skills were pruned and gives no reason or evidence._
  A skill pack can trim its own prompts and route review work across several models, but this post gives no measurements.
- **[Gemini 4 writes code that produces 97% of an LLM's weights](https://weights-as-code.pages.dev/)** · composite 24.75 · _flagged needs_review (low confidence / novelty / relevance)_
  Interesting small-scale research on programmatic weights and trainless knowledge edits; results are self-reported and untested at frontier scale.
- **[Context-Regularized Cross-Entropy makes image classifiers rely less on background context](http://arxiv.org/abs/2611.08157v1)** · composite 24.4 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a vision-training result about spurious background cues in convolutional neural networks (CNNs), with no direct use for LLM harness or agent builders.
- **[Preliminary study tests whether task framing changes Claude Code's behavior](https://xinyadu.github.io/blog/claude-code-sabotage.html)** · composite 24.25 · _failed independent verification — Verifier: the saved source is an empty cached snapshot with only a title, so no method or result can be checked; hold until the body is fetched._
  Read the original post before relying on it; the captured text has no findings to learn from.
- **[Pragmatic Engineer excerpts reader essays on how AI changed engineering](https://newsletter.pragmaticengineer.com/p/the-pragmatic-engineer-essay-challenge)** · composite 24.22 · _flagged needs_review (low confidence / novelty / relevance)_
  Optional code review erodes understanding quickly when agents write the code; keep a review step that forces a human to read it.
- **[Bengio and collaborators publish a 182-page survey on mechanistic interpretability](https://x.com/askalphaxiv/status/2119836067591573781)** · composite 24.1 · _flagged needs_review (low confidence / novelty / relevance)_
  A broad reading map for model internals, not a practical change for anyone building agents or harnesses.
- **[CANTraj benchmark shows vehicle CAN signals can rebuild driving routes without GPS](https://arxiv.org/abs/2611.18442)** · composite 23.81 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat vehicle telemetry such as speed and steering as location data when judging whether a dataset is anonymized.
- **[ICML paper gives probabilistic robustness certificates for randomly trained image classifiers](http://arxiv.org/abs/2612.04159v1)** · composite 23.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Interesting formal-methods work on image-classifier robustness, but off-topic for agent and harness builders.
- **[Show HN game puts you in the role of an LLM manager's subagent](https://github.com/gulivan/worker755)** · composite 23.25 · _flagged needs_review (low confidence / novelty / relevance)_
  A playful way to feel how an orchestrator treats a subagent's output; no research claims or measurements.
- **[Latent Space newsletter covers Gemini 4 Neon's launch week](https://latent.space/p/ainews-gemini-4-neon-marks-gdm-s-full-return-as-a-frontier-lab/)** · composite 23.01 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a secondhand newsletter digest; check the primary sources before acting on any item.
- **[Latent Space newsletter covers OpenAI's pretraining curve and Microsoft's follow-up](https://latent.space/p/ainews-jensen-is-back-and-openai-shows-its-pretraining-curve-joined-by-microsoft/)** · composite 23.01 · _flagged needs_review (low confidence / novelty / relevance)_
  The newsletter is a secondhand recap of OpenAI's loss disclosure; the original post and METR's analysis are the better sources.
- **[GLM-5.4 reaches Coding Plan users with vision and more quota](https://x.com/MatthewBerman/status/2124753232480424259)** · composite 22.9 · _flagged needs_review (low confidence / novelty / relevance)_
  A model release note with no measurements.
- **[Matthew Berman tells coding agents to show video mocks of UI changes](https://x.com/MatthewBerman/status/2117670441380966696)** · composite 22.9 · _failed independent verification — The source is a one-line instruction; lesson 1's claim that humans review behavior, not just diffs, is the analyst's inference, not in the post._
  Asking the agent for visual evidence of UI changes is a cheap review habit, but the post adds nothing beyond the instruction.
- **[Amazon Science published Mitra-v2, a synthetically pretrained tabular foundation model](https://www.amazon.science/blog/mitra-v2-scaling-synthetic-pretraining-for-tabular-foundation-models)** · composite 22.38 · _failed independent verification — Fetched page held only navigation; claims come from the feed teaser._
  Off-thesis tabular ML research with no usable captured text; record as news only.
- **[Simon Willison used Claude to dogfood the datasette-charts plugin hook](https://simonwillison.net/2026/Nov/27/datasette-charts/)** · composite 22.18 · _flagged needs_review (low confidence / novelty / relevance)_
  Have a coding agent write a throwaway extension against your new API to surface design friction before real authors hit it.
- **[Matt Pocock's AI Coding Dictionary defines an agent as model plus harness](https://www.aihero.dev/ai-coding-dictionary/agent)** · composite 22.15 · _flagged needs_review (low confidence / novelty / relevance)_
  A vocabulary page, useful for team terminology but with no new finding.
- **[Addy Osmani argues that working with coding agents is a management job](https://x.com/addyosmani/status/2119332146485891501)** · composite 22.0 · _flagged needs_review (low confidence / novelty / relevance)_
  The framing is useful but the captured source is a teaser with no concrete practices behind it.
- **[Theo reacts to the Gemini 4 Neon launch before testing it](https://x.com/theo/status/2123207527064318174)** · composite 22.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A new model claim to check on your own task set, not a finding to cite.
- **[Researchers' VA-TDM method improves four-step image and video diffusion generation](https://arxiv.org/abs/2611.06796)** · composite 21.94 · _flagged needs_review (low confidence / novelty / relevance)_
  This off-thesis diffusion research matters only if you serve image or video generation and want fewer sampling steps.
- **[Anthropic's Alignment team page lists earlier posts and reports no new finding](https://www.anthropic.com/research/team/alignment)** · composite 21.82 · _failed independent verification — Not independently verified; index page with no new finding._
  This page is an index, not a new result; follow the linked incident assessments for substance.
- **[0xMovez promotes a T3 Code multi-model agent team setup](https://x.com/0xMovez/status/2124889339444297905)** · composite 21.4 · _flagged needs_review (low confidence / novelty / relevance)_
  This is promotional: nothing here is evidence that a multi-model team beats a single agent.
- **[Citizen Lab researchers warn AI bias and predictive policing can harm people](https://citizenlab.ca/who-does-ai-listen-to/)** · composite 21.34 · _flagged needs_review (low confidence / novelty / relevance)_
  A general commentary: check AI output before acting on it, especially in high-stakes uses.
- **[FAF registers YAML media types for portable AI project context files](https://github.com/Wolfe-Jam/faf)** · composite 21.2 · _failed independent verification — Not sent to a verifier: a promotional README with no testable finding; low scores, held for review._
  A context-file format with marketing but no evidence; existing AGENTS.md-style files do the same job.
- **[Citizen Lab researchers urge civil society to resist biometric surveillance](https://citizenlab.ca/the-biometric-dragnet/)** · composite 20.81 · _flagged needs_review (low confidence / novelty / relevance)_
  A policy and ethics viewpoint with no technical finding for defenders; read the linked report for substance.
- **[CurvDelta constrains LLM weight updates to low-curvature directions to preserve capabilities](https://arxiv.org/abs/2611.24654)** · composite 20.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Model-internals research on fine-tuning and unlearning; little direct use for harness or agent builders.
- **[MCP Explained site walks through how the Model Context Protocol works](https://mcp-explained.com/)** · composite 20.65 · _flagged needs_review (low confidence / novelty / relevance)_
  A useful primer for newcomers, but the captured text adds nothing new for security or harness builders.
- **[Simon Willison finds code-written images easier to edit than image-model output](https://simonwillison.net/2026/Nov/28/code-driven-ai-illustrations/)** · composite 19.32 · _flagged needs_review (low confidence / novelty / relevance)_
  A model with a coding agent can produce images through any scripted output, so edits are more code, not another round of image generation.
- **[Theo endorses a quick guide on which coding-agent harness to use](https://x.com/theo/status/2119329490568691717)** · composite 19.0 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a biased opinion with no measurements, so treat it as a list of options to try rather than a recommendation.
- **[0xMovez promotes a Google Gemini 4 Neon agent-building course](https://x.com/0xMovez/status/2127050304856195145)** · composite 18.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Promotional post with no technical detail; the course itself is the source to check.
- **[Anthropic's Interpretability team page lists earlier research and no new post](https://www.anthropic.com/research/team/interpretability)** · composite 18.82 · _failed independent verification — Not independently verified; index page with no new finding._
  Index page only; model-internals research is outside the practitioner focus of this pool.
- **[Apple's HyperTransport predicts activation-steering interventions for text-to-image models in one forward pass](https://machinelearning.apple.com/research/hypertransport-amortized-conditioning)** · composite 18.61 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis for agent builders and defenders; keep for the record as an example of amortized activation steering.
- **[Claude Opus 5.5 ports a Three.js scene to plain WebGL](https://simonwillison.net/2026/Nov/9/hn-50421091/)** · composite 18.22 · _flagged needs_review (low confidence / novelty / relevance)_
  One anecdote shows a frontier model can drop a 3D library dependency, and it says little a harness builder can act on.
- **[A tensor-train method solves constrained combinatorial optimization with symmetric tensors](http://arxiv.org/abs/2611.22557v1)** · composite 18.1 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis optimization paper: nothing here for AI security, product security or agent builders.
- **[Theo reposts his week-old take that Gemini 4 Carbon hallucinates](https://x.com/theo/status/2123889748100169862)** · composite 18.1 · _flagged needs_review (low confidence / novelty / relevance)_
  A single influencer reaction is not evidence about Gemini 4 Carbon, so judge it on your own tasks.
- **[A spacecraft pose study finds calibrated confidence fails on real images](https://arxiv.org/abs/2611.20321)** · composite 18.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis vision result: the one portable idea is to check calibration on real data, never only on the simulator.
- **[alphaXiv shares a paper on multi-agent LLM collective intelligence](https://x.com/askalphaxiv/status/2127068842128207954)** · composite 18.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as a pointer to a paper, not evidence: the post gives no method or results.
- **[Datasette stops sending Firefox rel=next link headers that trigger prefetches](https://simonwillison.net/2026/Nov/7/link-rel-next/)** · composite 17.98 · _flagged needs_review (low confidence / novelty / relevance)_
  If your app sends rel=next link headers on costly paginated HTML pages, Firefox may be making your server render pages nobody looks at.
- **[Jimmy Miller explains partial evaluation and ships a JavaScript partial evaluator](https://jimmyhmiller.com/magic-of-partial-evaluation)** · composite 17.65 · _failed independent verification — Lessons hold, but the verifier scored novelty 12 against 30 and relevance 8: a textbook programming-language explainer with no agent-harness content._
  Interesting programming-language background, but off-thesis for security or harness work.
- **[Jack Despain Zhou laments Claude's recognizable voice flattening writing everywhere](https://simonwillison.net/2026/Nov/26/jack-despain-zhou/)** · composite 17.44 · _failed independent verification — Verifier: the claim that the recognizable voice costs the author credibility is only loosely implied by the quote's reference to reputations._
  If you publish agent-drafted text under your name, edit it into your own voice or readers will spot the house style.
- **[Neel Nanda notes UK party Restore Britain calling for a frontier AI pause](https://x.com/NeelNanda5/status/2127462452690587855)** · composite 16.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Policy signal only; nothing here for defenders or harness builders to act on.
- **[Amazon Science applies optimal transport to multirobot motion planning](https://www.amazon.science/blog/lazy-gas-hot-gas-and-a-thousand-robots)** · composite 16.84 · _flagged needs_review (low confidence / novelty / relevance)_
  Robotics routing research that is off-thesis for this site, and its details are unverified here.
- **[Anthropic resolved a two-hour Claude login outage on November 13](https://status.claude.com/incidents/nn11wk485zfn)** · composite 16.75 · _flagged needs_review (low confidence / novelty / relevance)_
  This is a short outage notice with no root cause, useful only as a reminder to plan provider fallbacks for agent workflows.
- **[Daniel Miessler shares a site casting frontier models as fictional characters](https://modelcharacters.ai/)** · composite 16.5 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as entertainment with a few anecdotal model-quirk hints; verify any effort-setting claim yourself before changing your harness.
- **[@_rybaz argues agent solutions alone do not make a good business](https://x.com/_rybaz/status/2117660118682923408)** · composite 16.3 · _flagged needs_review (low confidence / novelty / relevance)_
  Thin opinion post with no technical content; skip unless tracking conference sentiment.
- **[Inference.net advertises spare B200/B300 GPU capacity for hosting open models](https://x.com/MatthewBerman/status/2123594970502414493)** · composite 16.3 · _failed independent verification — Lesson 1 asserts the ad 'hints at looser supply'; the tweet only says a provider has capacity available. The looser-supply reading is speculation not in the source._
  A sales post with no technical content; at most a weak signal that GPU supply for hosting open models is loosening.
- **[0xMovez shares Afterglow, a gallery of animated themes for Claude Code](https://afterglow-themes.vercel.app/)** · composite 16.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Cosmetic theming for a coding agent client; nothing to act on for a security or harness reader.
- **[alphaXiv tally ranks Together AI first in 2026 AI-cloud publications](https://x.com/askalphaxiv/status/2120927603385331926)** · composite 16.0 · _flagged needs_review (low confidence / novelty / relevance)_
  Industry trivia with no method; not actionable for harness builders.
- **[Anonymous free model HungerG appears on OpenCode with 1M context](https://x.com/dingyi/status/2125242795002900519)** · composite 15.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as a rumor: do not send sensitive code to an anonymous model until its operator is known.
- **[@realWeZZard argues Alibaba should build a personal agent on Xianyu marketplace data](https://x.com/realWeZZard/status/2126299648436678930)** · composite 15.7 · _flagged needs_review (low confidence / novelty / relevance)_
  Opinion about a commerce personal agent; nothing here to adopt or test.
- **[A friend of alexpsouthwell switches to T3 Code after agent harness overload](https://x.com/alexpsouthwell/status/2125451159855136908)** · composite 15.0 · _flagged needs_review (low confidence / novelty / relevance)_
  A single glowing anecdote is not a basis for adopting a coding-agent tool.
- **[X user shares a custom instruction said to curb Gemini sycophancy](https://x.com/realWeZZard/status/2124540611495911631)** · composite 15.0 · _flagged needs_review (low confidence / novelty / relevance)_
  An anecdote only: no prompt text or evaluation is captured, so it cannot be reused or trusted as evidence.
- **[Anthropic News Product index page lists 41 product announcements](https://www.anthropic.com/news/product)** · composite 14.94 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page with no analysis; the only signal is that Agent Skills is moving to a neutral foundation with broad cross-vendor adoption.
- **[Anthropic's Economics team page lists its research on AI's effects on work](https://www.anthropic.com/research/team/economics)** · composite 14.65 · _flagged needs_review (low confidence / novelty / relevance)_
  Useful as a pointer to Anthropic's labor-market and usage research; it adds nothing for a security or harness builder by itself.
- **[Post touts an AI pentest harness but links a Windows Bluetooth CVE](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-95996)** · composite 14.4 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat the harness claims as unverified: the saved source is only a Microsoft CVE page, so nothing here shows how the harness works or what it found.
- **[@tunguz says Hilbert space preceding spacetime is the core idea of his PhD thesis](https://x.com/tunguz/status/2126286817729360188)** · composite 14.2 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-thesis physics commentary; nothing for security or practitioner AI work.
- **[Anthropic's Security news page is an index of earlier posts](https://www.anthropic.com/news/security)** · composite 13.95 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing new here; read the linked posts on their own dates.
- **[Theo posts that he loves his iPhone Duo and cannot go back](https://x.com/theo/status/2122856187729424869)** · composite 13.9 · _failed independent verification — Summary calls the author 'a developer'; the three-line post never says so (minor, from author context only)._
  Off-thesis personal gadget opinion; nothing here for security or AI practitioners.
- **[Tunguz posted a one-line jab at local AI enthusiasts](https://x.com/tunguz/status/2118051184779076026)** · composite 13.9 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing here to act on.
- **[datasette-mcp 0.4 fixes compatibility with Datasette 1.0a44](https://simonwillison.net/2026/Nov/27/datasette-mcp/)** · composite 13.78 · _flagged needs_review (low confidence / novelty / relevance)_
  Nothing to act on unless you run datasette-mcp with Datasette 1.0a44 or later.
- **[Daniel Miessler lists his current software, models, cloud and hardware stack](https://danielmiessler.com/blog/current-stack)** · composite 13.62 · _flagged needs_review (low confidence / novelty / relevance)_
  A lifestyle/tool-list post with no analysis; useful only as a snapshot of one practitioner's setup.
- **[Simon Willison has Claude Fable 5.2 build a page of select-box styles](https://simonwillison.net/2026/Nov/22/select-styling/)** · composite 13.33 · _flagged needs_review (low confidence / novelty / relevance)_
  Off-topic for this pool: a small front-end tool note.
- **[Anthropic's partnerships index lists business deals and holds no new security news](https://www.anthropic.com/news/partnerships)** · composite 13.32 · _flagged needs_review (low confidence / novelty / relevance)_
  A listing page of business announcements, with nothing for a security engineer or agent builder to act on.
- **[Bojan Tunguz jokes that people should walk more, like in Japan](https://x.com/tunguz/status/2121277109712601321)** · composite 13.3 · _flagged needs_review (low confidence / novelty / relevance)_
  This post is off-topic, and the X-list source needs a stronger relevance filter.
- **[Anthropic's Policy news page is an index of policy announcements](https://www.anthropic.com/news/policy)** · composite 13.05 · _flagged needs_review (low confidence / novelty / relevance)_
  Treat this as a pointer to follow individual posts, such as the independent-evaluator update, not as a finding.
- **[Anthropic's Models index shows Claude Haiku 5.5 as the newest release](https://www.anthropic.com/news/models)** · composite 12.31 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page picked up by the sitemap harvester; the releases it lists were covered when announced.
- **[Applied Systems acquires insurance automation firm Tailwind](https://www.insurancejournal.com/news/national/2026/11/24/893608.htm)** · composite 11.8 · _failed independent verification — Not independently verified; off-topic business news._
  Business news with no practitioner takeaway.
- **[Amp adds a hands-free car mode for talking to its Puck agent](https://ampcode.com/news/puck-in-the-car)** · composite 11.78 · _ungrounded excerpt — only 0% of quotes verified against the source_
  Product announcement only; little transferable insight for security or agent practice.
- **[Anthropic's Features index lists three stories, newest from September](https://www.anthropic.com/news/features)** · composite 11.71 · _flagged needs_review (low confidence / novelty / relevance)_
  An index page picked up by the sitemap harvester; no finding.

---

<sub>Generated by scripts/generate_review.py on 2026-12-04. 321 item(s) awaiting review.</sub>
