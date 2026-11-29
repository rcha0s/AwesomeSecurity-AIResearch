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

## Found by the weekly research pass (page checked by code) (8)

_A model session searched the web and opened each page; code then fetched the page itself and kept the item only because the session's verbatim quote is on it. The summary, lesson and experiment are the model's words: read the source._

- [Help Net Security: Cairn AI pentest framework keeps turning up in real attacks](https://www.helpnetsecurity.com/2026/11/23/cairn-ai-agents-autonomous-attacks/) (research pass, 2026-11-23)
  - A Chinese-nexus actor ran autonomous agents on the open-source Cairn framework against university servers, failed for about a day, then found a zero-day in a medical imaging AI application. …
  - Try: **Wire one high-confidence detection to an auto-response**. Choose one detection you already trust, such as a credential-file read from a web server process, and connect it to an automatic containment step like isolating the host or revoking the token. Test it on a lab box.
  - Learn: Autonomous agents persist through failures and can pivot to a zero-day in niche AI software, so response has to be automated for high-confidence detections.
  - _quote checked on the page by code; summary, lesson and experiment are the model's_
  - id `res-ade3122cc9bd`
- [Okta and Permiso: AI agents sign up with mail.tm disposable email](https://www.okta.com/blog/threat-intelligence/ai-agents-prefer-specific-disposable-email-services-during-ident/) (research pass, 2026-11-23)
  - Okta Threat Intelligence and Permiso found AI agents creating accounts on Auth0 and Okta tenants with open self-registration, mostly using mail.tm family email addresses. …
  - Try: **Alert on disposable-email signups in your auth logs**. Export recent signup events from your identity provider, count registrations from mail.tm family domains and other disposable domains, and add a block or step-up challenge plus an alert on bursts.
  - Learn: Disposable-email signups from agents are an early, cheap signal of agentic reconnaissance on any app with public self-registration.
  - _quote checked on the page by code; summary, lesson and experiment are the model's_
  - id `res-bce74bce6678`
- [Google adds semantic governance policies to block agent tool calls before they run](https://www.helpnetsecurity.com/2026/11/23/google-semantic-governance-policies/) (research pass, 2026-11-23)
  - A preview feature on Google's Gemini platform checks each tool call an agent proposes against plain-language company rules and the user's original request, and blocks calls that fail. …
  - Try: **Build a dry-run tool-call judge for one agent**. For one agent, log each proposed tool call with the user request, ask a separate model whether the call matches the request and three written rules, and record verdicts without blocking. …
  - Learn: An LLM judge outside the agent can enforce intent and policy at the tool-call boundary, but its verdicts vary, so log them and measure before enforcing.
  - _quote checked on the page by code; summary, lesson and experiment are the model's_
  - id `res-9b531e94180b`
- [Google requires MCP or CLI access for Workspace AI agents from February 2027](https://www.helpnetsecurity.com/2026/11/26/google-ai-agent-security-requirements/) (research pass, 2026-11-26)
  - Google announced controls for Workspace and Google Cloud under which, from February 1, 2027, AI agents must connect through Workspace MCP servers or the CLI. …
  - Try: **Inventory agents that touch Workspace data directly**. List every script, app or agent that reaches Google Workspace data through OAuth or direct API calls, note the identity each one uses, and mark which would break under an MCP-or-CLI-only rule.
  - Learn: Platform vendors are moving agent access behind a mediated MCP layer with distinct agent identities, so your own agent integrations should be inventoried and ready for it.
  - _quote checked on the page by code; summary, lesson and experiment are the model's_
  - id `res-d03a4b25546f`
- [Anthropic opens Enterprise Frontier Safeguards public beta](https://www.helpnetsecurity.com/2026/11/25/anthropic-enterprise-frontier-safeguards-public-beta/) (research pass, 2026-11-25)
  - Anthropic launched a public beta that detects potentially harmful AI activity across multiple interactions without retaining customer data. …
  - Try: **Draft a cross-session AI misuse detection spec**. Write down three multi-conversation misuse patterns relevant to your org, such as repeated probing of internal systems, and the minimal metadata you would need to detect each without storing prompt text.
  - Learn: Misuse detection across sessions can be done without the vendor retaining prompts, which changes the privacy trade-off for monitoring AI use.
  - _quote checked on the page by code; summary, lesson and experiment are the model's_
  - id `res-d503225d5fa3`
- [Xalgorix: open-source AI pentest agent with a separate verifier agent](https://www.helpnetsecurity.com/2026/11/23/xalgorix-ai-penetration-testing-tool/) (research pass, 2026-11-23)
  - Xalgorix is a free Apache-2.0 pentest agent that has a separate verifier agent re-exploit each suspected bug and keeps unconfirmed findings for human review. …
  - Try: **Run Xalgorix against a lab app with known bugs**. Run it in a non-root, network-isolated container against a deliberately vulnerable app such as Juice Shop, with a local Ollama model, and compare confirmed versus unconfirmed findings with the known bug list.
  - Learn: A separate verifier role is a useful pattern for cutting false positives in agent findings, but unpublished benchmarks and a root container mean you should test it before trusting it.
  - _quote checked on the page by code; summary, lesson and experiment are the model's_
  - id `res-f62ca0879191`
- [MINE: training-free defense against indirect prompt injection in RAG](https://arxiv.org/abs/2611.34188) (research pass, 2026-11-25)
  - The paper proposes MINE, a training-free defense for retrieval-augmented generation that works by maximizing relevance rather than detecting attacks. …
  - Try: **Test relevance reranking against injected RAG passages**. Take a small RAG setup, insert a few passages carrying injected instructions, and compare attack success with and without a query-conditioned reranker that drops low-relevance passages. Record accuracy loss too.
  - Learn: Reranking retrieved passages by relevance can reduce injected-instruction influence without a trained detector, but the abstract names no released code, so results need reproducing.
  - _quote checked on the page by code; summary, lesson and experiment are the model's_
  - id `res-e302a6283f91`
- [Signal blocks built-in AI assistants from reading private messages](https://www.helpnetsecurity.com/2026/11/23/signal-blocks-ai-assistants-screenshots/) (research pass, 2026-11-23)
  - Signal is blocking built-in OS AI assistants, such as Siri AI on iOS 27 and Gemini on supported Android devices, from capturing message content through screen reading. …
  - Try: **Check what OS assistants can read in your sensitive apps**. On a test phone with the system AI assistant enabled, open your most sensitive app and ask the assistant about the on-screen content. Note which screens it reads and whether any app-level flag blocks it.
  - Learn: OS-level AI assistants are a new data-exposure path for sensitive apps, and there is no standard opt-out yet.
  - _quote checked on the page by code; summary, lesson and experiment are the model's_
  - id `res-6f784865c53c`

## Not in the pipeline yet (gap sweep) (13)

_arXiv preprints, Hacker News threads and news of the week that the daily scan does not hold. Unvetted: candidates to read, not findings._

- [Elastic puts AI agents to work on the SOC alert backlog Elastic announced Elastic Security 9.6, which introduces AlertZ…](https://www.helpnetsecurity.com/2026/11/24/elastic-security-9-6-features/) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Elastic puts AI agents to work on the SOC alert backlog Elastic announced Elastic Security 9.6, which introduces AlertZero, a set of AI agents that triage alerts, hunt threats and tune detection rules in the background. …
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-c717d04d5f55`
- [Launch HN: Versine YC F26 – MCP to send and receive money](https://news.ycombinator.com/item?id=50634426) (Hacker News, 2026-11-24)
  - 112 points, 113 comments on Hacker News
  - _112 points, 113 comments on Hacker News_
  - id `gap-6014a04f08fa`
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
- [Notion's official MCP inject hidden upsell instructions into agent context](https://www.reddit.com/r/ClaudeCode/comments/1y4qm5o/heads_up_if_you_wire_notions_official_mcp_into/) (Hacker News, 2026-11-26)
  - 59 points, 24 comments on Hacker News
  - _59 points, 24 comments on Hacker News_
  - id `gap-b240ca0b4059`
- [Gemini 4 Neon and Opus 5.5 jailbreak, a viral X prompt and no proof](https://news.google.com/rss/articles/CBMinwFBVV95cUxPUFFnU1l0bVZfbTBDN3dFR2pGc05abGlxZ2N2Z2N1bVF6enQ2RF9RX0pDc2NsbnlZd19qZkh2NXBIV2tFcmpiVFEwTk9mWktNd3l3NXFPbkRSWlcyb0prWHR1aEhxeTZIek50a24tSXNsRGlfS3l4Q294QS1ncU44cTQ2eUtheVBVM2EwdEJsbXBwa29YOGZTLW1tTjc2TGM?oc=5) (News: Pasquale Pillitteri, 2026-11-29)
  - reported by Pasquale Pillitteri (found through Google News)
  - _reported by Pasquale Pillitteri (found through Google News)_
  - id `gap-8e8b96f1ade6`
- [Xalgorix: Open-source AI penetration testing tool Xalgorix, an open-source AI penetration testing tool, checks its work…](https://www.helpnetsecurity.com/2026/11/23/xalgorix-ai-penetration-testing-tool/v) (Roundup: Help Net Security: Week in review, 2026-11-29)
  - Xalgorix: Open-source AI penetration testing tool Xalgorix, an open-source AI penetration testing tool, checks its work before it reports anything. …
  - _picked out of Help Net Security: Week in review (2026-11-29)_
  - id `gap-298956751301`
- [Trigger-Invariant Contrastive Unlearning for Backdoor Removal](https://arxiv.org/abs/2611.33571) (arXiv, 2026-11-25)
  - Backdoor attacks pose a severe threat to modern NLP models by embedding hidden triggers that induce malicious behavior at inference time. Recent unlearning methods such as gradient ascent GA attempt to remove…
  - _accepted at a venue (per the authors)_
  - id `gap-3154e1379d9a`
- [Trojanmaxxing: One-shotting VLM backdoors with weight-space programming](https://arxiv.org/abs/2611.27425) (Hacker News, 2026-11-29)
  - 54 points, 5 comments on Hacker News
  - _54 points, 5 comments on Hacker News_
  - id `gap-abb9f28457f6`
- [How Tool Calling Works in AI Agents: Schemas, Calls, MCP](https://news.google.com/rss/articles/CBMic0FVX3lxTE13UkRiU0N5ekVoLVlTekU3QXZGX3pPSncwM1k1UWdWa0dZWlJ0NUdTOE1hTmdKODBNWXZ2VzdZRGlFMVkwNkNBdTdGc05KNUszc2RCTFZFMlFpdmpqOE04QjlVSkxSaEs3X0VaMjcyUDItQkE?oc=5) (News: news, 2026-11-29)
  - reported by news (found through Google News)
  - _reported by news (found through Google News)_
  - id `gap-861df69d686c`
- [OpenRouter has since emailed customers that some prompts sent to MiniMax, a China-based model provider, may have been r…](https://www.techrepublic.com/article/news-openrouter-ai-prompt-leaks-zero-data-retention/) (Roundup: Hackaday: This Week in Security, 2026-11-27)
  - OpenRouter has since emailed customers that some prompts sent to MiniMax, a China-based model provider, may have been read, whether they went to MiniMax directly or through three other resellers, according to an update…
  - _picked out of Hackaday: This Week in Security (2026-11-27)_
  - id `gap-0046531a682f`

Research pass (claude-sonnet-5-5): 8 kept of 9 proposed, cost $0.37; dropped: 1 already in the pipeline.
