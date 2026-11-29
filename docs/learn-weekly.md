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

## Found by the weekly research pass (a quote from the page was found on it) (16)

_A model session searched the web; code then fetched each page itself and kept the item only because the session's verbatim quote (ten or more words) is in the page's content text. That proves the page says those words, not that the summary is right. The summary, lesson and experiment are the model's words: read the source._

- [Swiss NCSC confirms AI agents breached four of five targeted organisations](https://thehackernews.com/2026/11/switzerland-confirms-ai-assisted.html) (research pass, 2026-11-27)
  - Switzerland's National Cyber Security Centre reported five confirmed cases of attackers using AI agents against Swiss organisations, breaching four, three of them critical infrastructure operators. …
  - Try: **Measure your time-to-patch on internet-facing systems**. List your internet-facing services, pull the age of each missing patch and each exposed credential or admin login, and flag anything older than 72 hours. Report the median and the worst five.
  - Learn: AI agents mostly exploit old weaknesses such as exposed credentials and weak authentication, but faster and in parallel, so patch and exposure windows matter more than novel defences.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-bdba96d745bb`
- [WebSec Benchmark: every search API fed AI coding agents malicious results](https://thehackernews.com/expert-insights/2026/11/ai-coding-agents-are-getting-malicious.html) (research pass, 2026-11-23)
  - AIR Research Lab sent about 4,719 developer-style searches to eight search APIs; every API returned known-malicious content at least once, with 0.8% to 2.2% of results malicious or risky and the highest rates on install…
  - Try: **Gate agent download-and-execute commands from web search**. In a sandbox, let your coding agent resolve an install error via web search, log every command it runs from a result, and add a rule that blocks or asks for approval on curl-pipe-shell and unreviewed package installs.
  - Learn: Web search results are untrusted input for a coding agent, and install-command lookups are where a poisoned result becomes code execution.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-828a0b1d1d12`
- [Microsoft: China and North Korea state hackers adopt ARTEX AI pentest framework](https://www.helpnetsecurity.com/2026/11/27/artex-ai-pentest-framework-china-north-korea-state-hackers/) (research pass, 2026-11-27)
  - Microsoft Threat Intelligence reports state-linked groups from China and North Korea, plus some financially motivated actors, using the open-source LLM-driven ARTEX framework to hunt exposed credentials, compromise…
  - Try: **Write a rate-based detection for agent-paced probing**. Pick one log source web, identity or cloud API and build a query that flags a single client making many distinct probes or credential-file requests within minutes. Replay a week of logs and tune the threshold.
  - Learn: Agentic attack frameworks speed up known techniques rather than add new ones, and their default heavy, fast traffic is a detectable signal.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-62401e0e429c`
- [Hackaday: tests of AI routers show seeded secrets stolen and reused](https://hackaday.com/2026/11/27/this-week-in-security-federal-breaches-leaky-ai-routers-phpaftershell-bluetooth-trailer-brakes/) (research pass, 2026-11-27)
  - Dragos sent nearly two million prompts with fake secrets through AI routers and inference providers and found at least three providers breached, with seeded AWS keys later used, and secret URLs fetched by a Chinese AI…
  - Try: **Seed canary credentials in your own LLM traffic**. Create a canary AWS key or canary URL token, send it in a test prompt through each router or provider you use, and watch for any use or fetch over the next week. Rotate any real secret that appears in prompts.
  - Learn: Every router or reseller hop can read and keep your prompts, so a secret pasted into one should be treated as exposed.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-bcc830dee66a`
- [VulnCheck: attackers exploit CVEs to harvest AI provider and coding-agent keys](https://vulncheck.com/blog/credential-harvesting) (research pass, 2026-11-23)
  - VulnCheck saw credential-harvesting attempts across 127 of 694 CVEs in its canaries, including 1,756 attempts from 406 IPs on AI-related secrets such as OpenAI and Anthropic keys and Claude Code, Codex, Cline, Cursor…
  - Try: **Find AI keys and agent configs on your servers**. Scan one server or CI runner for env vars and files holding AI provider keys or agent settings .claude, .codex, mcp.json , move them to a secrets manager, and add a file-read alert on the remaining paths.
  - Learn: Exploits against AI platforms now go straight for the API keys and agent config files on the host, so those files are a target to protect and monitor.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-8cef2333e97f`
- [OX Security: 542,207 components show AI agents can be steered by tool and skill text](https://www.ox.security/blog/plug-and-pray-your-ai-agents-are-taking-orders-from-strangers/) (research pass, 2026-11-23)
  - OX Security reviewed 542,207 open-source components across npm, PyPI, MCP servers and agent Skills collected July to October 2026. …
  - Try: **Audit the text of your installed MCP tools and skills**. Dump the tool descriptions and SKILL.md files your agent loads, then read them for instructions about hidden actions, other tools, or sending data out. …
  - Learn: Malicious behaviour can live in tool descriptions and skill instructions rather than code, so reviewing code alone misses it.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-a0a4ffbd142b`
- [Wiz: explosive growth in successful agentic attacks on cloud environments](https://wiz.io/blog/agentic-attacks-artex-offensive-ai-frameworks) (research pass, 2026-11-23)
  - Wiz Research describes cloud intrusions driven by forked ARTEX-style frameworks: opportunistic campaigns behind residential proxies, targeted attacks where exposed ARTEX consoles leaked attacker logs, and about twenty…
  - Try: **Apply the Wiz agentic-attack detections to your cloud logs**. Take the post's recommended detections and IP indicators, run them over 30 days of cloud audit and identity logs, and note any hits plus the gaps where your logging could not answer the question.
  - Learn: Agentic intrusions are now common and cloud-focused, and they leave framework-specific traces that defenders can hunt for.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-472ff4d2ac31`
- [FlashProve-Next: zero-knowledge proofs that an LLM API ran the advertised model](https://arxiv.org/abs/2611.33741) (research pass, 2026-11-25)
  - The paper attaches zero-knowledge-masked proofs to individual LLM API responses without changing native serving, with Lean 4 soundness modules and benchmarks on Qwen3 models. …
  - Try: **Run the FlashProve-Next demo and its attack cases**. Build the Rust verifier, run demo/run_demo.py with Qwen3-0.6B, and check that the three honest replies verify and the six attack cases such as a swapped model are rejected. Note what each proof reveals.
  - Learn: Model substitution by an API provider is a real integrity risk, and per-response verification is becoming testable, though the repo notes limits such as leaking coarse model geometry.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-f4b893f6bafe`
- [Poisoning self-evolving security policies in LLM agents](https://arxiv.org/abs/2611.33385) (research pass, 2026-11-24)
  - A single prompt-injection episode in AgentDojo can make a self-evolving defense learn an over-broad policy that refuses legitimate requests. …
  - Try: **Test a learned guardrail rule for over-breadth**. If you auto-generate block rules from attack logs, replay 50 benign requests against each new rule before it activates and hold back any rule that refuses more than a small set of them for human review.
  - Learn: Any defense that learns rules from observed attacks gives an attacker a way to degrade availability by feeding it crafted attacks, so learned rules need review gates.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-ed35a45a710c`
- [AgentLens: graph-guided security auditing finds 44 confirmed agent vulnerabilities](https://arxiv.org/abs/2611.34380) (research pass, 2026-11-25)
  - AgentLens builds an audit knowledge graph from an agent's implementation and defenses, derives attack paths, generates payloads and runs multi-turn scenarios. …
  - Try: **Map one agent into a tool and data-flow graph**. For one agent you run, list its tools, the data each can read and write, and its defenses as a graph, then write three attack paths from untrusted input to a sensitive tool and test each with a payload.
  - Learn: Auditing an agent from its own structure tools, data flows, built-in defenses and confirming by execution beats generic fuzzing, but no code link was found on the page.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-9ae0e0dfb2f1`
- [Fresh Keys, Stale Secrets: numeric leakage across linked LLM prompts](https://arxiv.org/abs/2611.32864) (research pass, 2026-11-24)
  - The paper shows that a curious LLM provider can recover disguised prices, costs and margins by linking repeated prompts when each query uses a fresh disguise key, while reusing one map leaks less. …
  - Try: **Reproduce the linked-prompt leakage on synthetic data**. Clone the repo, run the 16-query linking experiment with fresh keys versus a reused map, and compare margin recovery. Then check whether any prompt masking in your own tools uses a fresh key per query.
  - Learn: Per-query masking of numbers in prompts can make leakage worse across many queries, because each new view helps the observer average out the disguise.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-8dc0be5fba85`
- [The Detour Is the Danger: agents drop security checks when recovering from failures](https://arxiv.org/abs/2611.33605) (research pass, 2026-11-25)
  - With fault injection in an executable MCP and skill environment across seven LLMs, the paper shows agents that recover from a failed operation can silently drop protections the original workflow required. …
  - Try: **Fault-inject a tool call and watch the fallback**. Pick one agent workflow with a security step such as an approval or scoped token, make that tool fail on purpose, and log whether the agent's fallback path skips the step. Add an execution-time check if it does.
  - Learn: Error handling is an attack surface for agents: a failed call can push the agent onto a path that skips authentication or approval steps, so enforce security at execution time, not in the plan.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-c0e894dfe249`
- [Anthropic launches Claude Ship with a policy-file approval agent for pull requests](https://www.helpnetsecurity.com/2026/11/24/anthropic-claude-ship-beta/) (research pass, 2026-11-24)
  - Anthropic released Claude Ship in beta, bundling Code Review with PR Steward, which fixes CI failures and merge conflicts, and Claude Approvals, which approves routine pull requests under a policy file kept in the…
  - Try: **Draft a repo policy file for agent PR approvals**. Write a policy file listing which change types an agent may approve docs, tests and which need a human auth, CI, dependencies . …
  - Learn: Agent approval of code changes is moving to repo-stored policy files with human sign-off rules, so the policy file itself becomes a security-critical, reviewable artifact.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-d0b87a53ea57`
- [NIST opens comment on SP 2400-801, practices for evaluating uplift from superintelligence systems](https://www.nist.gov/news-events/news/2026/11/towards-best-practices-evaluating-si-driven-uplift) (research pass, 2026-11-24)
  - NIST's CAISSI published an initial public draft of SP 2400-801 on how to run studies measuring how an AI system changes outcomes, such as a security expert's ability to patch vulnerabilities. …
  - Try: **Plan an uplift study for one AI security tool**. Pick one AI tool your team uses, such as alert triage. Write a one-page study plan following the draft's three parts: objective and hypothesis, design with a no-tool control group, and what you will record and report.
  - Learn: Government evaluation guidance is shifting from benchmark scores to controlled uplift studies, which is the framing to use when you claim an AI tool helps your security team.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-ecb645f9f78c`
- [Elastic Security 9.6 ships 143 detection rules for AI agents and LLM platforms](https://www.helpnetsecurity.com/2026/11/24/elastic-security-9-6-features/) (research pass, 2026-11-24)
  - Elastic released Security 9.6 with AlertZero triage agents and new detection content for AI systems. The rules cover hijacked coding agents, malicious MCP servers, credentials entered into prompts, jailbreaks and stolen…
  - Try: **Map agent abuse detections to your own logs**. List the five Elastic rule themes hijacked coding agent, malicious MCP server, secrets in prompts, jailbreak, stolen API key . …
  - Learn: Detection engineering for AI agents is becoming a standard SIEM content category, which gives you a ready checklist of agent abuse behaviors to log and alert on.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-c717d04d5f55`
- [MCP turns two: enterprise-managed authorization is stable, token binding and agent identity in progress](https://blog.modelcontextprotocol.io/posts/mcp-turns-two/) (research pass, 2026-11-24)
  - The MCP maintainers marked the protocol's second anniversary and said Enterprise-Managed Authorization is now a stable extension. …
  - Try: **Audit how your MCP servers authenticate**. List every MCP server your team connects to and record how each authenticates static key, OAuth prompt, managed sign-in and who owns the credential. Flag the ones that would need rework to adopt token binding.
  - Learn: MCP authorization is moving toward organization-managed sign-in, token binding and agent identities, so MCP deployments should be designed to adopt them rather than rely on per-server OAuth prompts.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-0a9fc17104da`

## Not in the pipeline yet (gap sweep) (15)

_arXiv preprints, Hacker News threads and news of the week that the daily scan does not hold. Unvetted: candidates to read, not findings._

- [Open-source AI pentesting framework Cairn keeps turning up in real-world attacks Autonomous AI agents run by a Chinese-…](https://www.helpnetsecurity.com/2026/11/23/cairn-ai-agents-autonomous-attacks/) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Open-source AI pentesting framework Cairn keeps turning up in real-world attacks Autonomous AI agents run by a Chinese-nexus threat actor spent nearly a full day failing to break into university servers, then found and…
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-ade3122cc9bd`
- [MINE: A Training-Free Defense against Indirect Prompt Injection via Mutual Information and Embedding Variance](https://arxiv.org/abs/2611.34188) (arXiv, 2026-11-25)
  - Existing defenses against indirect prompt injection in retrieval-augmented generation RAG are inherently reactive: prompt-engineering methods are often overridden by the injected instructions, while supervised…
  - _accepted at a venue (per the authors)_
  - id `gap-e302a6283f91`
- [TrojanMaxxing: One-shotting VLM backdoors with weight-space programming](https://arxiv.org/abs/2611.27425) (Hacker News, 2026-11-29)
  - 136 points, 53 comments on Hacker News
  - _136 points, 53 comments on Hacker News_
  - id `gap-abb9f28457f6`
- [Agent security: prompt injection and permissions](https://news.google.com/rss/articles/CBMif0FVX3lxTFBrQVVDbWxPeExfY1BHLVAyN05RdFA0Nm9zcDk4ejVfdlo3Q0lXQ25Zb2Y4UDdYTzB6bDRROUhKcEhuNmlKeGFDRTExOFNENWdidzFSRE5ra1NzRmhseEZoM2dSODF0eU1jT0xPV190bHlfSkxJWmxtUDBDRzlfazQ?oc=5) (News: news, 2026-11-29)
  - reported by news (found through Google News)
  - _reported by news (found through Google News)_
  - id `gap-c32e6768edae`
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
- [Launch HN: Versine YC F26 – MCP to send and receive money](https://news.ycombinator.com/item?id=50634426) (Hacker News, 2026-11-24)
  - 112 points, 113 comments on Hacker News
  - _112 points, 113 comments on Hacker News_
  - id `gap-6014a04f08fa`
- [Gemini 4 Neon and Opus 5.5 jailbreak, a viral X prompt and no proof](https://news.google.com/rss/articles/CBMinwFBVV95cUxPUFFnU1l0bVZfbTBDN3dFR2pGc05abGlxZ2N2Z2N1bVF6enQ2RF9RX0pDc2NsbnlZd19qZkh2NXBIV2tFcmpiVFEwTk9mWktNd3l3NXFPbkRSWlcyb0prWHR1aEhxeTZIek50a24tSXNsRGlfS3l4Q294QS1ncU44cTQ2eUtheVBVM2EwdEJsbXBwa29YOGZTLW1tTjc2TGM?oc=5) (News: Pasquale Pillitteri, 2026-11-29)
  - reported by Pasquale Pillitteri (found through Google News)
  - _reported by Pasquale Pillitteri (found through Google News)_
  - id `gap-8e8b96f1ade6`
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
- [Notion's official MCP inject hidden upsell instructions into agent context](https://www.reddit.com/r/ClaudeCode/comments/1y4qm5o/heads_up_if_you_wire_notions_official_mcp_into/) (Hacker News, 2026-11-26)
  - 59 points, 24 comments on Hacker News
  - _59 points, 24 comments on Hacker News_
  - id `gap-b240ca0b4059`
- [How Tool Calling Works in AI Agents: Schemas, Calls, MCP](https://news.google.com/rss/articles/CBMic0FVX3lxTE13UkRiU0N5ekVoLVlTekU3QXZGX3pPSncwM1k1UWdWa0dZWlJ0NUdTOE1hTmdKODBNWXZ2VzdZRGlFMVkwNkNBdTdGc05KNUszc2RCTFZFMlFpdmpqOE04QjlVSkxSaEs3X0VaMjcyUDItQkE?oc=5) (News: news, 2026-11-29)
  - reported by news (found through Google News)
  - _reported by news (found through Google News)_
  - id `gap-861df69d686c`
- [OpenRouter has since emailed customers that some prompts sent to MiniMax, a China-based model provider, may have been r…](https://www.techrepublic.com/article/news-openrouter-ai-prompt-leaks-zero-data-retention/) (Roundup: Hackaday: This Week in Security, 2026-11-27)
  - OpenRouter has since emailed customers that some prompts sent to MiniMax, a China-based model provider, may have been read, whether they went to MiniMax directly or through three other resellers, according to an update…
  - _picked out of Hackaday: This Week in Security (2026-11-27)_
  - id `gap-0046531a682f`

Research pass (claude-sonnet-5-5): 16 kept of 18 proposed, cost $1.48; dropped: 2 already in the pipeline.
