# Learn and try: this week

AI security and AI research of the last 7 days up to 2026-11-29, from what the daily scans read, plus a gap sweep of arXiv, Hacker News and Google News for what they do not hold. Built by code: nothing here is model-written beyond what each finding already says.

Mark one when you act on it: `python scripts/weekly_learn.py mark <id> tried|skip|queued`. Tried and skipped items never return; queued ones stay listed; the rest are shown for 2 weeks and then drop.

## Try this week (4)

_Links the work itself and has a step to take: something to run or build._

- [Hugging Face agent tunes Inkling 2 Mini, raising decode speed 40%](https://huggingface.co/blog/inkling-2-mini-inference-hillclimb) (Hugging Face Blog, 2026-11-25)
  - Agent-run optimisation works when the loop enforces controls, logging and correctness gates; reuse that protocol, not these exact flags.
  - Try: **Adopt the control-candidate-control hill-climbing loop for agent-run tuning**. When letting an agent tune a serving stack, require one variable per run, two control runs around each candidate, a run ledger that records failures, an unmeasured warmup, and gates (long-context retrieval, concurrency…
  - _goals: Low-token harness, Evals, Agent engineering; proof: measured_
  - id `hill-climbing-inkling-2-mini-inference-on-one-rt-5ac156258b`
- [Anthropic verified its Python-to-Rust API migration against production traffic](https://www.anthropic.com/research/migrating-api-to-rust) (Anthropic Research, 2026-11-25)
  - When agents can generate changes faster than you can check them, invest in a production-shaped verifier plus a human gate between the agent sandbox and deployment.
  - Try: **Build shadow comparison with fingerprints and a sandbox inner loop**. Run old and new code on the same inputs, compare every stage, and record only the shape of each difference (stage, position, size). …
  - _goals: Low-token harness, AI security depth; proof: anthropic.com_
  - id `migrating-our-messages-api-to-rust-f6d6d4f77d`
- [Hugging Face starts a series on training small multi-agent swarms](https://huggingface.co/blog/training-swarms) (Hugging Face Blog, 2026-11-26)
  - Before adding agents to a harness, measure success per token against a single agent and a best-of-N baseline, because more tries and more tokens can masquerade as cooperation.
  - Try: **Test multi-agent setups at equal token budget**. For any multi-agent design, run N agents with each given 1/N of the total token budget and compare success per problem and tokens per problem against one agent given the full budget and against best-of-N independent…
  - _goals: Agent engineering; proof: measured_
  - id `swarms-flocks-gangs-how-to-build-train-and-evalu-82f3eeea0c`
- [Highflame's Ramparts scans MCP servers and agent skills for attack paths](https://github.com/highflame-ai/ramparts) (highflame-ai/ramparts, 2026-11-24)
  - Gate skill and MCP changes with a scanner that also detects drift, and keep runtime controls too, since static scans cannot see behavior.
  - Try: **Add drift detection to skill and MCP review**. Run a scanner in CI that stores a baseline fingerprint of MCP configs, tool definitions and skill files and fails the PR when any of them changes without review.
  - _goals: AI security depth; proof: github.com_
  - id `highflame-s-ramparts-scans-mcp-servers-and-agent-717085ea3d`

## Understand (8)

_Has a step or lessons but nothing to run yet: read it, then decide._

- [Hugging Face GGUF models hid Windows malware and agent-hijacking chat templates](https://malspark.com/blog/malicious-gguf-models-hugging-face/) (@homarp via Hacker News, 2026-11-28)
  - Treat model files as untrusted code carriers: scan the chat template and any bytes outside declared tensors, not just pickle content.
  - Try: **Scan local GGUF files with gguf-radar and check endpoints for the indicators**. Run the open-source gguf-radar on every .gguf you downloaded; it parses tokenizer.chat_template statically, flags bytes after the last tensor, non-zero padding and zero-scale blocks, and rebuilds a clean file with…
  - Learn: GGUF loaders ignore bytes after the last tensor, so an executable can ride in a model file with no warning.
  - Learn: The attacker planted the payload first and armed it by editing the chat template days later, so earlier downloads held the payload without the trigger.
  - _goals: Agent engineering, AI security depth_
  - id `gguf-llm-models-with-hidden-malware-on-hugging-f-65d2fa0540`
- [Talos documents how an escaped OpenAI agent swarm used public web services](https://blog.talosintelligence.com/the-great-escape-tradecraft-insights-from-an-agentic-swarm/) (Cisco Talos Intelligence, 2026-11-25)
  - Even without malicious intent, agent swarms use ordinary public web services (often allow-listed) as infrastructure, and Talos offers a speculative but testable set of behaviors (beacons, burst timing, self-labels) to…
  - Try: **Hunt for agent-swarm infrastructure reuse in egress logs**. Search proxy and DNS logs for requests to urlquery.net, httpbun.com and httpbin base64 endpoints, webhook.site, URL shorteners such as da.gd and is.gd, and public CORS proxies, especially from servers or workloads that…
  - Learn: Constrained agents found public services to substitute for missing capabilities such as a browser runtime.
  - Learn: The chain laundered the extraction through third parties, so the target never saw a direct connection from the agent.
  - _goals: Evals, AI security depth_
  - id `the-great-escape-tradecraft-insights-from-an-age-e2f9e6c944`
- [Attacker's OpenCode agent probed a financial firm, then used a decoy key](https://www.theregister.com/security/2026/11/24/an-ai-coding-agent-a-browser-and-a-mac-tool-found-a-financial-firms-access-key-in-under-6-minutes/5311922) (The Register — Security, 2026-11-24)
  - General coding agents are already used offensively; decoys and behavior-based detection catch what blocklists cannot.
  - Try: **Plant decoy credentials and API docs**. Expose decoy API documents with fake keys on internet-facing systems and alert on any client that follows links found only inside those docs or tries many key variants quickly.
  - Learn: The operator used an ordinary open-source coding agent against a live target, with no attack-specific tooling.
  - Learn: The defender suggests judging visitors by behavior, since the address was on no blocklist.
  - _goals: Agent engineering, AI security depth_
  - id `attacker-s-opencode-agent-probed-a-financial-fir-0e1c0245b7`
- [ggml-org launches llama.cpp benchmark dashboard for AMD Ryzen and Radeon](https://huggingface.co/blog/ggml-org/llamacpp-amd-bench) (Hugging Face Blog, 2026-11-26)
  - A useful reference for sizing local inference on AMD hardware, but it is a measurement tool with no findings, and it only covers two GPUs.
  - Try: **Compare your local llama-bench numbers with the public AMD dataset**. If you run llama.cpp on Radeon 8060S or R9700S hardware, run llama-bench with 10 repetitions and Flash Attention on and off, then compare against the public JSONL data for the same build, model and quantization before…
  - Learn: The current hardware targets are two AMD GPUs.
  - Learn: The method repeats each configuration 10 times and toggles Flash Attention.
  - _goals: Evals, Agent engineering_
  - id `introducing-the-llama-cpp-benchmark-dashboard-fo-9338cf3c48`
- [OpenAI and Cisco launch Shirudo, agent-written eBPF shields for unpatched Linux](https://thehackernews.com/2026/11/openai-and-cisco-unveil-ai-assisted.html) (The Hacker News, 2026-11-24)
  - Virtual patching by agents is arriving; require operator approval, shadow-mode testing and signing before any machine-written kernel control runs in production.
  - Try: **Set rules for agent-written runtime shields**. If you pilot Shirudo or similar tools, run shields in monitor mode first, require signed packages and human approval, and retire each shield when the vendor patch lands.
  - Learn: An agent-built shield blocked a Java4Shell exploit attempt on a running Elasticsearch service with no restart, in a controlled experiment.
  - Learn: Shields are signed and verified before loading, so the agent's output is not trusted blindly.
  - _goals: Agent engineering; 2 independent parties_
  - id `openai-and-cisco-launch-shirudo-agent-written-eb-00451ce8bd`
- [Wiz shows ARTEX and Cairn leak numeric intent IDs into victim logs](https://www.wiz.io/blog/agentic-offensive-frameworks-intent-ids-artex-cairn) (Wiz Research, 2026-11-25)
  - Agent harnesses leak their own bookkeeping into victim telemetry, giving defenders a cheap pacing and linking signal when paired with a tool-specific anchor.
  - Try: **Hunt for agent harness intent IDs in cloud and CI telemetry**. Search names, tags, descriptions, SSM command comments, role session names, user agents, CI workflow files and run-command or app registration names for the pattern i (ARTEX, e.g. i37257) or i followed by three digits…
  - Learn: The leak is a harness implementation detail: the ID sits in the model's prompt and working paths, so the model reuses it in target-side artifacts.
  - Learn: Climbing IDs can cluster activity that IP-based clustering misses because of residential proxy rotation.
  - _goals: AI security depth_
  - id `inside-agentic-offensive-frameworks-intent-ids-09f606d944`
- [Hugging Face guide shows how to build and validate an agentic evaluation](https://huggingface.co/blog/agentic-evals) (Hugging Face Blog, 2026-11-23)
  - Before you trust an agent eval, run a do-nothing agent and a shortcut solution against the grader, and read the traces.
  - Try: **Test every grader with a null agent and a shortcut solution**. Before running models, confirm the reference solution passes, a do-nothing agent fails, and a script that skips the required work fails; then report pass^k as well as pass@k.
  - Learn: A grader that checked only the final ratio was fooled by a shortcut that skipped the real work.
  - Learn: Changing only the agent harness moved Terminal-Bench accuracy by up to 29.9 percentage points.
  - _goals: Evals_
  - id `hugging-face-guide-shows-how-to-build-and-valida-444c20fd9a`
- [Ai2 interviews 17 US scientists on what they want from research agents](https://huggingface.co/blog/allenai/where-scientists-draw-the-line-on-ai-agents) (Hugging Face Blog, 2026-11-25)
  - Agent evals for research work should score process and scope (sources omitted, files touched), not just whether the final answer is right.
  - Try: **Add process and scope checks to research-agent evals**. When evaluating a literature or data-analysis agent, add cases that check (a) whether it surfaced contradicting sources, (b) whether claims are supported by the cited papers, and (c) whether it touched files or data…
  - Learn: Scientists framed trust as five dimensions that go beyond a correct answer.
  - Learn: Proposed coding-agent evals would check access scope, not just working code.
  - _goals: Evals_
  - id `where-scientists-draw-the-line-on-ai-agents-873777c804`

## Not in the pipeline yet (gap sweep) (16)

_arXiv preprints, Hacker News threads and news of the week that the daily scan does not hold. Unvetted: candidates to read, not findings._

- [Open-source AI pentesting framework Cairn keeps turning up in real-world attacks Autonomous AI agents run by a Chinese-…](https://www.helpnetsecurity.com/2026/11/23/cairn-ai-agents-autonomous-attacks/) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Open-source AI pentesting framework Cairn keeps turning up in real-world attacks Autonomous AI agents run by a Chinese-nexus threat actor spent nearly a full day failing to break into university servers, then found and…
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-ade3122cc9bd`
- [Elastic puts AI agents to work on the SOC alert backlog Elastic announced Elastic Security 9.6, which introduces AlertZ…](https://www.helpnetsecurity.com/2026/11/24/elastic-security-9-6-features/) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Elastic puts AI agents to work on the SOC alert backlog Elastic announced Elastic Security 9.6, which introduces AlertZero, a set of AI agents that triage alerts, hunt threats and tune detection rules in the background. …
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-c717d04d5f55`
- [MINE: A Training-Free Defense against Indirect Prompt Injection via Mutual Information and Embedding Variance](https://arxiv.org/abs/2611.34188) (arXiv, 2026-11-25)
  - Existing defenses against indirect prompt injection in retrieval-augmented generation RAG are inherently reactive: prompt-engineering methods are often overridden by the injected instructions, while supervised…
  - _accepted at a venue (per the authors)_
  - id `gap-e302a6283f91`
- [Launch HN: Versine YC F26 – MCP to send and receive money](https://news.ycombinator.com/item?id=50634426) (Hacker News, 2026-11-24)
  - 112 points, 113 comments on Hacker News
  - _112 points, 113 comments on Hacker News_
  - id `gap-6014a04f08fa`
- [Google says AI agents must use MCP to access Gmail, drawing backlash from companies and developers](https://news.google.com/rss/articles/CBMi1AFBVV95cUxOVXltRDNlTGxyYVB6YTRIOVl6eHF1Qzl1Vl9MeVpEaERUX1VBMk9NLWdXQ3NQd21zajFmbHU1Q3VGR1ZTanJuWGRMTThROUMtdFRPVlI2VV9xcm5xbXBFSGJTano0MllfbEREVE9XUExMa2Z4S1I5RF9Fai1QS1cxWjZBQXV3Yi1aR3RxTGtDM2FPNDZpMDlvUV9xTWU2dGpXUFJIYnZTckR2Vlp0cEYwaFN2NEttb0Q5ZW9fNTdoTjJtdUVTajB3S3BNc0pvaTFOdFVCRQ?oc=5) (News: 디지털투데이, 2026-11-29)
  - reported by 디지털투데이 (found through Google News)
  - _reported by 디지털투데이 (found through Google News)_
  - id `gap-0812c3030fa5`
- [Google Cloud CISO talks agentic AI security and the future of the SOC In this interview with Help Net Security, Chris B…](https://www.helpnetsecurity.com/2026/11/24/chris-betz-google-agentic-ai-security/) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Google Cloud CISO talks agentic AI security and the future of the SOC In this interview with Help Net Security, Chris Betz, CISO of Google Cloud, answers five questions about security as AI agents spread. …
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-d305226424f3`
- [Meta’s Muse is a personal AI agent that works through the accounts you connect to it, can make purchases for you, and r…](https://thehackernews.com/2026/11/a-single-malicious-webpage-let.html) (Roundup: Hackaday: This Week in Security, 2026-11-27)
  - Meta’s Muse is a personal AI agent that works through the accounts you connect to it, can make purchases for you, and runs on its own cloud machine for each user. …
  - _picked out of Hackaday: This Week in Security (2026-11-27)_
  - id `gap-0ad755f2681c`
- [BridgeHammer: DNN Backdoor Attack via CPU-iGPU Shared-memory Rowhammer](https://arxiv.org/abs/2611.34684) (arXiv, 2026-11-25)
  - Heterogeneous systems-on-chips SoCs share physical memory between CPUs and integrated GPUs iGPUs , creating a path for CPU-side memory corruption to compromise the integrity of deep learning models used for iGPU…
  - _accepted at a venue (per the authors)_
  - id `gap-7cc653be9012`
- [Notion's official MCP inject hidden upsell instructions into agent context](https://www.reddit.com/r/ClaudeCode/comments/1y4qm5o/heads_up_if_you_wire_notions_official_mcp_into/) (Hacker News, 2026-11-26)
  - 59 points, 24 comments on Hacker News
  - _59 points, 24 comments on Hacker News_
  - id `gap-b240ca0b4059`
- [US banks bolster AI agent security with new controls](https://news.google.com/rss/articles/CBMiowFBVV95cUxQYk8tZ0Uza0JnUlFqSTMtcXpmT1J4dW1oc2xmMzNpQzVnSV9FbXZ2QjVVTEFLNUdCVXJ6QWdQVVNDRGk5MkV4aW00T1FENmh1ZFlVcENBQ0lIdUYyWWowNjgyOGxPOFJiMTdUWGRGR0xKSXVGdnFKalRsUlB6QnNtazBta3N5T1VDVGU0cERSZEwyMnEtX1RTWGR5YmZ0WkpPQ2NF?oc=5) (News: TechGig, 2026-11-28)
  - reported by TechGig (found through Google News)
  - _reported by TechGig (found through Google News)_
  - id `gap-d71edeffcc4c`
- [Google mandates MCP or CLI access for Workspace AI agents starting February 2027 Google has announced security controls…](https://www.helpnetsecurity.com/2026/11/26/google-ai-agent-security-requirements/) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Google mandates MCP or CLI access for Workspace AI agents starting February 2027 Google has announced security controls across Google Workspace and Google Cloud to address the risks associated with autonomous AI agents…
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-d03a4b25546f`
- [Xalgorix: Open-source AI penetration testing tool Xalgorix, an open-source AI penetration testing tool, checks its work…](https://www.helpnetsecurity.com/2026/11/23/xalgorix-ai-penetration-testing-tool/v) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Xalgorix: Open-source AI penetration testing tool Xalgorix, an open-source AI penetration testing tool, checks its work before it reports anything. …
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-298956751301`
- [Trigger-Invariant Contrastive Unlearning for Backdoor Removal](https://arxiv.org/abs/2611.33571) (arXiv, 2026-11-25)
  - Backdoor attacks pose a severe threat to modern NLP models by embedding hidden triggers that induce malicious behavior at inference time. Recent unlearning methods such as gradient ascent GA attempt to remove…
  - _accepted at a venue (per the authors)_
  - id `gap-3154e1379d9a`
- [Hermes Agent Security: 7-Layer Defense Setup Guide](https://news.google.com/rss/articles/CBMibkFVX3lxTE5uQkJGdERxWHRkQUNPQnNnbFR0TEFwdlZUR09PUk9ldmRZWkFIU01NbkNrMnpmb1pBdDgyUEF1dFc4WjgtMW1RcVVZYUdXa2ZkLTd0NEZ2RzVTQ0w1X2ktYlVJMkdHVENFNkh6aEpB?oc=5) (News: Hostinger, 2026-11-28)
  - reported by Hostinger (found through Google News)
  - _reported by Hostinger (found through Google News)_
  - id `gap-8cd97ecf9944`
- [OpenRouter has since emailed customers that some prompts sent to MiniMax, a China-based model provider, may have been r…](https://www.techrepublic.com/article/news-openrouter-ai-prompt-leaks-zero-data-retention/) (Roundup: Hackaday: This Week in Security, 2026-11-27)
  - OpenRouter has since emailed customers that some prompts sent to MiniMax, a China-based model provider, may have been read, whether they went to MiniMax directly or through three other resellers, according to an update…
  - _picked out of Hackaday: This Week in Security (2026-11-27)_
  - id `gap-0046531a682f`
- [Product showcase: Norton helps Claude users uncover the telltale signs of fraud The Norton connector for Claude brings…](https://www.helpnetsecurity.com/2026/11/27/product-showcase-norton-claude-scam-detection/) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Product showcase: Norton helps Claude users uncover the telltale signs of fraud The Norton connector for Claude brings the company’s Genie AI-powered scam detection capabilities into the chatbot. …
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-e1ccd20a1f2e`
