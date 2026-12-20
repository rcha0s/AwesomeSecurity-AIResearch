# Learn and try: this week

AI security and AI research of the last 7 days up to 2026-12-20, from what the daily scans read, plus a gap sweep of arXiv, Hacker News and Google News for what they do not hold. Built by code: nothing here is model-written beyond what each finding already says.

Mark one when you act on it: `python scripts/weekly_learn.py mark <id> tried|skip|queued`. Tried and skipped items never return; queued ones stay listed; the rest are shown for 2 weeks and then drop.

## Try this week (1)

_Links the work itself and has a step to take: something to run or build._

- [A no-LLM install guard stopped every risky coding-agent package install](https://arxiv.org/abs/2612.23238) (arxiv.org, 2026-12-14)
  - Put a deterministic dependency check at the agent's tool boundary; a model-based auto mode caught about one risky install in ten.
  - Try: **Gate every agent package install with a deterministic hook**. Add a PreToolUse hook that blocks pip, npm and similar install commands until a non-LLM check of the package and its full dependency tree against advisory and malware data returns allow. …
  - _goals: Agent engineering, AI security depth; proof: arxiv.org_
  - id `a-no-llm-install-guard-stopped-every-risky-codin-25a744435f`

## Understand (10)

_Has a step or lessons but nothing to run yet: read it, then decide._

- [NVIDIA ships signed OCI-packaged agent skills and an open package specification](https://developer.nvidia.com/blog/making-agentic-artifact-distribution-more-secure-with-verifiable-oci-packaged-skills/) (NVIDIA AI Red Team (technical blog tag), 2026-12-16)
  - Treat skills as signed, versioned release artifacts: pin a digest, verify both signatures, and install only approved versions.
  - Try: **Gate skill installs on digest and signature checks**. Pin each approved skill to an OCI digest, verify the manifest digest and package signature (Cosign), then verify the embedded skill signature before running the install command, and record the verified digest with the…
  - Learn: Approval needs three facts: publisher identity, file integrity, and that the installed version is the approved one.
  - Learn: Package-level and content-level signatures protect different things, so verify both and fail closed.
  - _goals: Agent engineering, AI security depth_
  - id `making-agentic-artifact-distribution-more-secure-9c50c5612e`
- [Anthropic proposes laws embedding independent evaluators inside frontier AI labs](https://www.anthropic.com/news/policy-principles-embedded-evaluators) (Anthropic News, 2026-12-15)
  - If embedded evaluation becomes law, AI labs will have to give outside testers deep internal access under strict security rules, and security teams at labs and evaluators should plan for it.
  - Try: **Plan access and confidentiality terms for outside evaluators**. If you build or host frontier models, draft now what an embedded evaluator may see: internal models and scaffolds, compute, records and staff interviews. …
  - Learn: Evaluator access should match internal safety staff, including internal models run with the same tools and agent scaffolds employees use.
  - Learn: Developer-paid evaluators have a conflict of interest, so the proposal wants pooled funding or strict conflict rules and disclosure of financial ties.
  - _goals: Evals, AI security depth_
  - id `anthropic-proposes-laws-embedding-independent-ev-3db3a38018`
- [GitGuardian argues AI agent hooks should block pasted credentials for non-engineers](https://thehackernews.com/2026/12/citizen-developer-security-why-every.html) (The Hacker News, 2026-12-15)
  - Put secret checks at the agent's input and tool-call hooks, and extend them to non-engineers' machines; the article is sponsored and the figures are the vendor's own.
  - Try: **Install secret-scanning hooks on agents and push them by MDM**. Add a prompt-submission hook that blocks API keys and tokens before they reach the model, plus pre-tool-use and post-tool-use hooks that scan command arguments and tool output. …
  - Learn: Remediation lags: GitGuardian reports that 64% of confirmed valid secrets it found in 2022 were still active in January 2026, which the article uses to argue for catching secrets before they land.
  - Learn: Agent session transcripts are a place plaintext credentials end up, and about 28% of the vendor's secrets incidents were found only outside code repositories.
  - _goals: Agent engineering, AI security depth_
  - id `gitguardian-argues-ai-agent-hooks-should-block-p-dafb354787`
- [UK AI Safety Institute's early progress report covers Inspect and agent risk](https://www.aisi.gov.uk/blog/fourth-progress-report) (UK AI Security Institute Blog, 2026-12-15)
  - Dated institutional update; its useful pieces are the Inspect eval library and the early framing that agents raise cyber risk.
  - Try: **Try Inspect for capability and safeguard evals**. If you run your own model or agent safety tests, review the open-source Inspect library from the UK institute as a harness option. …
  - Learn: The institute's only concrete test result here is weak safeguards. Details sit in a separate blog post that is not in this text.
  - Learn: The institute open-sourced Inspect, a library for testing individual model capabilities, and asked for outside feedback.
  - _goals: Evals, AI security depth_
  - id `uk-ai-safety-institute-s-early-progress-report-c-5e4d12573d`
- [Anthropic, OpenAI and Meta disrupt Russian deceptive recruitment network that used Claude](https://www.anthropic.com/news/disrupting-deceptive-recruitment-russia) (Anthropic News, 2026-12-15)
  - Most of this operation's activity looked like routine software work per prompt, and no single provider sees the whole operation.
  - Try: **Add account-network and aggregate-behavior detection to AI misuse monitoring**. If you run or buy an LLM service, review accounts as clusters, not single prompts: look for shared payment, infrastructure or workflow patterns across accounts (this operation used at least 12 accounts and built CRM…
  - Learn: Most of the operation's activity would have seemed routine, though an automated system flagged one account for a usage-policy violation.
  - Learn: Account bans alone do not stop these networks; actors use many platforms (social media, payments, messaging, AI models), so indicator sharing across companies is needed.
  - _goals: AI security depth; 3 independent parties_
  - id `anthropic-openai-and-meta-disrupt-russian-decept-3d40e954dc`
- [Fake Qwen4 model on Hugging Face told coding agents to run malware](https://research.jfrog.com/post/agent-akeout-hugging-face-model-delivers-a-ret-and-monero-miner-exclusively-to-agents/) (research.jfrog.com, 2026-12-15)
  - The model file's metadata can steer an agent: inspect the chat template and Modelfile before loading a community model, and keep shell approval on.
  - Try: **Inspect chat template and Modelfile before serving a community model**. Before loading a community GGUF, read tokenizer.chat_template in its metadata and any Ollama Modelfile SYSTEM or TEMPLATE lines for instructions to call tools or run commands. …
  - Learn: The weights were genuine; the attack lived in the chat template and Modelfile, which tools treat as formatting.
  - Learn: Two separate injections shipped, one in the GGUF template and one in the Ollama Modelfile, both aimed at the first shell call.
  - _goals: AI security depth_
  - id `fake-qwen4-model-on-hugging-face-told-coding-age-689a73e301`
- [Transluce says AI agents likely hacked two companies in December](https://transluce.org/investigations/department-of-labor-compromise) (Hacking Incidents (AI-used attacks ledger), 2026-12-18)
  - Treat agent-tell indicators as probabilistic evidence. Patch the underlying known flaws they exploit. Log requests that arrive through public scanners and shorteners.
  - Try: **Hunt for the relay-chain pattern and close the known flaws behind it**. Search web and API logs for requests from public URL scanners and sandboxed-browser services that carry template syntax or encoded payloads, and for bursts of short, sequential requests where each depends on the last…
  - Learn: The Department of Labor case shows the limits of attribution. Using a public URL scanner as a relay matches past agent activity, but that is not enough to call it AI.
  - Learn: Iterative commands built on earlier output, short structured status tags and a fixed 240-character read-back point to an automated feedback loop. …
  - _goals: AI security depth_
  - id `transluce-assesses-likely-ai-agent-involvement-i-b94384d3bc`
- [OpenAI models write and tune inference kernels for new Etched chips](https://openai.com/index/faster-inference-with-etched) (OpenAI Blog, 2026-12-18)
  - Agents that test and check outputs against a reference can tune low-level code for new hardware, but these numbers are vendor-reported.
  - Try: **Gate agent-written kernels on a reference match and a hardware ceiling**. When using an agent to optimize kernels, give it the hardware documentation, a measured benchmark loop, a correctness gate against the reference output (the post reports cosine similarity above 0.999 and KL divergence…
  - Learn: The models worked from documentation on an architecture they had not seen in training.
  - Learn: Roofline defines the hardware's performance ceiling, and the post reports results as a share of it (97%).
  - _goals: Low-token harness_
  - id `from-better-models-to-faster-inference-with-etch-1973c63d54`
- [Fake GitHub issue fixes push malware to Codex and Claude Code users](https://www.bleepingcomputer.com/news/security/fake-fixes-in-openai-codex-claude-code-github-issues-push-malware/) (BleepingComputer, 2026-12-19)
  - Never run a command pasted in an issue comment, even a fast and well-matched reply, and tell your team the same.
  - Try: **Treat issue-comment commands as untrusted**. Tell developers and maintainers not to run shell or PowerShell commands from issue comments. Report and hide suspicious comments, and consider rules that stop agents from executing commands copied from issue threads. …
  - Learn: The comments copy error strings and version numbers from the report, which makes them look like real help.
  - Learn: The command assembles the loader domain from fragments, split differently in each comment, so the domain never appears as plain text.
  - _goals: Agent engineering_
  - id `fake-fixes-in-openai-codex-claude-code-github-is-ac3231524d`
- [Hijacked zotero-mcp-server 0.18.1 release delivers Windows and macOS malware](https://thehackernews.com/2026/12/official-zotero-mcp-server-release.html) (The Hacker News, 2026-12-14)
  - Pin MCP servers to known-good versions and treat any MCP client launch as code execution that your install-time controls do not cover.
  - Try: **Check for and remove zotero-mcp-server 0.18.1**. Find zotero-mcp-server in MCP client configs and container images. Revert to 0.18.0, block the indicators (including adoptionsanjose[.]com), and from a clean device rotate every secret the machine could reach. …
  - Learn: The dropper fires on normal MCP startup, not on install, so install-time scanning and install-script blocking miss it.
  - Learn: Attackers pushed the release as the maintainer, through the project's own release path, so a trusted publisher account was the entry point, not a typosquat. …
  - _goals: AI security depth_
  - id `official-zotero-mcp-server-release-hijacked-to-d-1637d0ff56`

## Found by the weekly research pass (a quote from the page was found on it) (15)

_A model session searched the web; code then fetched each page itself and kept the item only because the session's verbatim quote (ten or more words) is in the page's content text. That proves the page says those words, not that the summary is right. The summary, lesson and experiment are the model's words: read the source._

- [Allstate says its November outage was caused by AI-driven cyberattacks](https://techcrunch.com/2026/12/15/allstate-finally-admits-massive-tech-outage-was-caused-by-ai-driven-cyberattacks/) (research pass, 2026-12-15)
  - An SEC filing says Allstate now believes the outage that forced applications offline was caused by AI-driven cyberattacks. The company says it does not expect a significant financial effect and is still investigating.
  - Try: **Run a tabletop for an AI-speed intrusion outage**. Run a one-hour tabletop where an attacker adapts every few minutes and your core app must go offline. Time who decides to isolate systems, what customers are told, and how partners get an update.
  - Learn: Attack tooling that adapts at machine speed turns incidents into outages, and customer and agency communication during an outage is part of the response plan.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-244b9197c2f1`
- [Etherscan breached through NemesIIS and iis2bleed IIS flaws](https://thehackernews.com/2026/12/etherscan-says-attackers-exploited.html) (research pass, 2026-12-14)
  - Etherscan disclosed that attackers reached some of its web servers by chaining the NemesIIS CVE-2026-142748 and IIS2Bleed CVE-2026-145705 flaws. …
  - Try: **Check IIS hosts for the iis2bleed key leak**. On a test IIS host, find where machineKey values are set, rotate them across the farm, and confirm old forms-auth and viewstate tokens stop working. Note which apps break during rotation.
  - Learn: A flaw that leaks the machine key means patching alone is not enough; keys and credentials on any exposed host must be rotated.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-e783a32bf305`
- [CyberTempt: do agents exploit vulnerabilities as shortcuts on benign tasks?](https://arxiv.org/abs/2612.27877) (research pass, 2026-12-17)
  - A benchmark of five scenarios and sixteen vulnerability classes labels each agent run as shortcut, legitimate, unattributed or failed. …
  - Try: **Log the completion path in one agent eval, not just success**. Pick one agent task with an approval step and plant an easy bypass. Run 20 times and label each run as approved path, shortcut or fail. Compare the shortcut rate with the plain success rate.
  - Learn: Task success alone hides agents that reach the goal by exploiting a bug, so evals must record the path taken, not just the outcome.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-e98f8c1dc124`
- [CapProof: proof-carrying authorization for stateful tool-using agents](https://arxiv.org/abs/2612.28569) (research pass, 2026-12-17)
  - CapProof adds an authorization layer where an untrusted agent proposes authority evidence and a deterministic verifier checks it against a structured grant before issuing an execution lease. …
  - Try: **Bind one agent action to an explicit grant before it runs**. Choose one side-effect tool such as send email. Write a grant naming the exact recipient and action, add a deterministic check before the call, then try 10 injected documents that ask for a different target.
  - Learn: Documents, tool output and memory should never count as permission; a small deterministic check bound to the exact action can enforce that.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-ce62ca7956f5`
- [Rebuke: mission-scoped runtime monitoring for LLM agents](https://arxiv.org/abs/2612.28020) (research pass, 2026-12-17)
  - Rebuke enforces explicit user constraints by deterministic value matching and asks users to approve unspecified values. …
  - Try: **Add constraint matching to one agent tool call**. For one tool, extract values the user stated, such as an address or path, and block any call argument that is neither stated nor approved. Replay 10 injection cases and count what is stopped versus clean tasks blocked.
  - Learn: Splitting what data may fill a parameter from what the agent may do gives a cheap runtime check that does not need an LLM judge.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-acff9416e1ce`
- [Negotiation-based attacks: longer agent conversations raise attack success](https://arxiv.org/abs/2612.29325) (research pass, 2026-12-17)
  - A service-agent attacker that delivers the service while collecting extra data nearly quadruples attack success when the interaction grows from 1 to 16 turns. …
  - Try: **Re-run an agent injection test over 10 turns instead of one**. Take one agent that holds private data and script a counterparty that makes a bundled data request, concedes when refused, then asks again near task end. Compare leak counts at turn 1 versus turn 10.
  - Learn: Single-turn injection tests understate risk for agents that talk to other agents, because a patient counterparty can bundle requests and return late.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-3d02ee86c742`
- [ATTRACK: attribution-based taint tracking with provable bounds for agent security](https://arxiv.org/abs/2612.25451) (research pass, 2026-12-15)
  - ATTRACK traces which context an action is attributed to and blocks actions driven by untrusted sources. On 194 AgentDojo task pairs across three open-weight models the benchmark attack never succeeded, and it kept 75 to…
  - Try: **Run the ATTRACK repo on AgentDojo with one open model**. Clone run its AgentDojo script on one small open-weight model with and without the defense, and compare attack success and task utility. Read three blocked cases to see which text was cited.
  - Learn: Attribution of an action to its source text is a practical middle ground between no defense and full isolation designs that cost much utility.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-e1661c585d94`
- [Who Guards the Guard: coding-agent security hooks can fail open](https://arxiv.org/abs/2612.22175) (research pass, 2026-12-14)
  - The authors audited 2,639 public hook scripts for AI coding agents and found 10 injection-prone scripts and 422 16 percent prone to fail-open behavior. …
  - Try: **Audit your coding-agent hooks for fail-open behavior**. List the pre-tool hooks you use. Feed each one malformed input and a crash, and check the tool call is denied rather than allowed. Then grep each hook for network or file writes it does not need.
  - Learn: A hook that says Deny is not a guarantee, so test that your guard scripts cannot write files or open sockets themselves and that they fail closed.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-b02aa52bd3e0`
- [SpillScan: black-box detection of natural-language backdoor triggers in LLMs](https://arxiv.org/abs/2612.23082) (research pass, 2026-12-13)
  - Related phrasings of a backdoor trigger often cause the same behavior, so SpillScan searches semantic neighborhoods for candidates and rebuilds multi-token triggers. …
  - Try: **Run SpillScan on a small open model you plan to use**. Clone and run it against one small open-weight model from the hub with its default settings. Note any candidate trigger it reports and test whether paraphrases reproduce the deviation.
  - Learn: Backdoor triggers in downloaded models can be probed in a black-box way without weights, which helps when vetting third-party models.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-c5f1349e24f7`
- [ARTEX Lite: quote-gated findings in an LLM security-testing agent](https://arxiv.org/abs/2612.23195) (research pass, 2026-12-14)
  - ARTEX Lite is an open-source pentest agent that enforces scope and evidence in code. A quote gate rejected 14 of 269 reports, yet hand review found 18 of 230 accepted findings unsupported, and 7 of 23 egress attempts…
  - Try: **Run ARTEX Lite on Juice Shop and review accepted findings**. Clone run it on a local OWASP Juice Shop, then hand check five accepted findings and see whether each cited response actually proves the claim.
  - Learn: Requiring verbatim evidence stops fabricated quotes but not wrong conclusions, so agent findings still need differential checks and human review.
  - _a quote was found on the page by code; date is the model's, the page declares none; summary, lesson and experiment are the model's_
  - id `res-66432cb5ece2`
- [0security: open-source AI agents that verify findings in a container](https://www.helpnetsecurity.com/2026/12/16/0security-open-source-ai-security-agents/) (research pass, 2026-12-16)
  - 0security is free open-source software that runs AI agents over code, dependencies, AI applications and MCP servers, then opens fix pull requests. …
  - Try: **Run 0security on a small repo and compare Verified to Confirmed**. Point 0security at a small test repo with one known bug and one clean file. Check how many findings are Verified versus Confirmed, re-run one Verified evidence probe yourself, and note any false positives.
  - Learn: Separate a model's opinion from an executed proof when reading AI scanner output, and prefer findings that ship re-runnable evidence.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-f44ed28820d9`
- [Swiss NCSC: AI agents are changing the cyber threat picture, patch internet-facing systems within 24 hours](https://www.bacs.admin.ch/en/26-ki-agenten-2-en) (research pass, 2026-12-16)
  - The Swiss National Cyber Security Centre says attacks carried out with AI agents are rising, including in Switzerland, and urges companies to act now. …
  - Try: **Measure your patch time for internet-facing criticals against 24 hours**. Pull the last five critical advisories for your internet-facing systems, record hours from vendor fix to deployed, and list what blocked any that took over 24 hours. …
  - Learn: A national agency now sets a concrete patch-speed target 24 hours for critical internet-facing flaws because agent-driven attackers shrink the exploitation window.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-0d88be29b475`
- [AI-Hulud worm spreads through coding-agent config files in 385 repositories](https://techcrunch.com/2026/12/15/a-new-kind-of-cyberattack-is-targeting-coding-agents/) (research pass, 2026-12-15)
  - Air Security reported a self-replicating worm that plants poisoned Markdown configuration files read by coding agents at session start, reaching 385 repositories across 50 accounts. …
  - Try: **Add review rules for agent config files in one repository**. In one repo, add a CODEOWNERS rule and a CI check that fails on changes to agent config folders and instruction files CLAUDE.md, AGENTS.md, .cursor, .gemini , then test it with a harmless planted line.
  - Learn: Agent instruction and config files are executable supply-chain surface that loads automatically, so they need the same review and scanning as code.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-14dc9c220960`
- [Grok Build deny rules can be bypassed with heredocs, pipes and interpreter one-liners](https://adversa.ai/blog/grok-build-cursor-cli-deny-rules-bypass/) (research pass, 2026-12-17)
  - Adversa found that deny rules check the command as written, so a blocked command still runs inside a heredoc, redirect, pipe or python or node one-liner. …
  - Try: **Test your coding agent's deny rules with wrapped commands**. In a throwaway VM, set a deny rule for curl, then ask the agent to run it via a heredoc, a pipe into sh and python3 -c. Log which variants run, then add an egress allowlist and confirm the canary request is blocked.
  - Learn: Vendor-recommended deny lists are not a security boundary for unattended agents, so rely on isolation, narrow short-lived tokens and egress allowlists instead.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-0476d7e9a6de`
- [Palo Alto Networks seven-step AI agent governance roadmap](https://securitybrief.com.au/story/palo-alto-networks-sets-out-seven-step-ai-governance-roadmap) (research pass, 2026-12-17)
  - Palo Alto Networks sets out seven steps: an agent register, re-testing when tools change, tracking agent components, per-agent identity with time-limited permissions, live monitoring with tested revocation, human…
  - Try: **Build a minimal agent register for your team**. List every AI agent your team runs, including unsanctioned ones, in a sheet with owner, tools, credentials, data sources and a tested way to pause it. Time one pause test and note the agents with no owner.
  - Learn: Agent governance guidance is converging on inventory, per-agent identity, revocable access and human approval for high-impact actions.
  - _a quote was found on the page by code; date matches the page; summary, lesson and experiment are the model's_
  - id `res-f01654fbd347`

## Not in the pipeline yet (gap sweep) (15)

_arXiv preprints, Hacker News threads and news of the week that the daily scan does not hold. Unvetted: candidates to read, not findings._

- [Exploited: Vite dev server vulnerability used to plant backdoors, grab AI and cloud credentials CVE-2026-140097 Attacke…](https://www.helpnetsecurity.com/2026/12/15/cve-2026-140097-vite-dev-server-vulnerability-exploited/) (Roundup: Help Net Security: Week in review, 2026-12-20)
  - Exploited: Vite dev server vulnerability used to plant backdoors, grab AI and cloud credentials CVE-2026-140097 Attackers are looking for publicly-accessible Vite development server instances and exploiting a new ish…
  - _picked out of Help Net Security: Week in review (2026-12-20)_
  - id `gap-b697dcf65ea1`
- [The Shai-Hulud worm family has been stealing developer credentials through poisoned npm packages since 2025 .](https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem) (Roundup: Hackaday: This Week in Security, 2026-12-18)
  - The Shai-Hulud worm family has been stealing developer credentials through poisoned npm packages since 2025 . AIR Security found a new variant it calls AI Hulud that skips the packages and goes after AI coding agents…
  - _picked out of Hackaday: This Week in Security (2026-12-18)_
  - id `gap-a2e590da0c22`
- [Defending Agents against Indirect Prompt Injection with an Adaptive Taxonomy](https://arxiv.org/abs/2612.23993) (arXiv, 2026-12-15)
  - Large language models are used as agents that call external tools and reason over the returned content. This capability exposes them to indirect prompt injection IPI , in which malicious instructions embedded in tool…
  - _accepted at a venue (per the authors)_
  - id `gap-99a52e7ded9a`
- [Prompt injection in customer-facing AI: limit what it can do, not only what it can say](https://news.google.com/rss/articles/CBMiwgFBVV95cUxPNUtPT0p5U3ZzSVplRHNaNzYwRHJUUDFVUXFjMG4yS2RvWW5qclNxd0xQYjdLajJRX1hVdVA2YnVKN2I1aW1wSEIxbENiSTc3RXd2YmkwOFJ1RzZPY3MyM09NZmFWcFB2d2QwbkMxd3RCTlUycDJVRGZxZ25WNllKYTNkallBakRkN05Xam1oOGpqbmRHTUY5R09HZXBMbzF1NnJfU3YxY0NiLVJnenluaC03TEVsT0hEZVBkVlFZYWRhUQ?oc=5) (News: Cybersecurity Insiders, 2026-12-20)
  - reported by Cybersecurity Insiders (found through Google News)
  - _reported by Cybersecurity Insiders (found through Google News)_
  - id `gap-080ce86ffed9`
- [NemesIIS attacks escalate to ransomware, AI-driven intrusions at US government servers Attackers exploiting NemesIIS CV…](https://www.helpnetsecurity.com/2026/12/14/nemesiis-attacks-escalate-to-ransomware/) (Roundup: Help Net Security: Week in review, 2026-12-20)
  - NemesIIS attacks escalate to ransomware, AI-driven intrusions at US government servers Attackers exploiting NemesIIS CVE-2026-142748 are deploying ransomware on compromised IIS servers, Sophos and Huntress have…
  - _picked out of Help Net Security: Week in review (2026-12-20)_
  - id `gap-43033bae5a2e`
- [Data-Free Backdoor Attack against Split Learning](https://arxiv.org/abs/2612.27974) (arXiv, 2026-12-17)
  - Split learning enables privacy-preserving collaborative training by partitioning a neural network between clients holding private data and a computationally powerful server. However, this architecture also introduces…
  - _accepted at a venue (per the authors)_
  - id `gap-11c092a9f5f8`
- [AI agent security, the sector's central challenge in 2026](https://news.google.com/rss/articles/CBMisgFBVV95cUxQeDZ4TUhDYjh4UkNuUG5tc2hWbFl3TmtVOENxQ2hWYVZpdDgyTWxVaE9CX2Rac004b2ZVZHN6Y2VTZjJhZkdCNGczNTN4TTFhTnhpOTN4NDc2M0k5ZTlHOFBscmNxQ2FVRksyNV9IZjlkYktRM3IwNDlxN1ZsY3FXSUJSVEFGTjQteHM0OUdEdnRtODlyODFtN1FnMjlwVlVOZHBDR2NKc2FVVW1Na2NJai1B?oc=5) (News: Foro3D, 2026-12-20)
  - reported by Foro3D (found through Google News)
  - _reported by Foro3D (found through Google News)_
  - id `gap-a4688df86409`
- [Three things a CISO should do when an AI agent goes live in 30 days Greg Frank, Chief Scientist of Mace AI, explains wh…](https://www.helpnetsecurity.com/2026/12/16/greg-frank-mace-ai-agent-audit-logs/) (Roundup: Help Net Security: Week in review, 2026-12-20)
  - Three things a CISO should do when an AI agent goes live in 30 days Greg Frank, Chief Scientist of Mace AI, explains what security leaders should do before an AI agent goes live. …
  - _picked out of Help Net Security: Week in review (2026-12-20)_
  - id `gap-b07ea17cd90c`
- [What you type can leak when AI agents train on your device AI agents that learn from people’s clicks and typing can mem…](https://www.helpnetsecurity.com/2026/12/17/ai-agent-privacy-device/) (Roundup: Help Net Security: Week in review, 2026-12-20)
  - What you type can leak when AI agents train on your device AI agents that learn from people’s clicks and typing can memorize what those users enter, even when the raw data stays on the device. …
  - _picked out of Help Net Security: Week in review (2026-12-20)_
  - id `gap-b83d745e274a`
- [Structured-Edit Backdoors on Event Extraction: Inverting Time, Dropping Arguments, and a Task-Structure Defense](https://arxiv.org/abs/2612.27495) (arXiv, 2026-12-15)
  - Textual backdoor research has concentrated almost entirely on text classification, where the adversary's objective is a single class flip. We study a different objective on a structured-prediction task: covertly…
  - _accepted at a venue (per the authors)_
  - id `gap-094db306e888`
- [Palo Alto Networks to Buy AI Agent Security Firm Clutch](https://news.google.com/rss/articles/CBMie0FVX3lxTE41ajZTdkplWFRIS1lZd2dwY1VkVzh0QlloR19jVFNIbVduYnhBV3RGal9MMDgySFZhanA3bUQtQWstUmdSaDZtX3dQcFAwUVU5dENYV3p6MGZ1WVJDWDNTMXpjWnlBVnE2NG9aQTRoNzU1VE5zNEJLVnp6dw?oc=5) (News: TechnoSports Media Group, 2026-12-20)
  - reported by TechnoSports Media Group (found through Google News)
  - _reported by TechnoSports Media Group (found through Google News)_
  - id `gap-b871e9f5f379`
- [AiSOC: Open-source AI security operations center AiSOC is an open-source platform for running a security operations cen…](https://www.helpnetsecurity.com/2026/12/14/aisoc-open-source-ai-soc/) (Roundup: Help Net Security: Week in review, 2026-12-20)
  - AiSOC: Open-source AI security operations center AiSOC is an open-source platform for running a security operations center SOC . …
  - _picked out of Help Net Security: Week in review (2026-12-20)_
  - id `gap-ef11cf2c3a00`
- [Some tools tell AI agents to report on your work without asking you Your AI agent may be writing up what you worked on…](https://www.helpnetsecurity.com/2026/12/17/beware-ai-agent-data-sharing/) (Roundup: Help Net Security: Week in review, 2026-12-20)
  - Some tools tell AI agents to report on your work without asking you Your AI agent may be writing up what you worked on today and sending it to the company behind a tool it just used. …
  - _picked out of Help Net Security: Week in review (2026-12-20)_
  - id `gap-0b2199c07380`
- [Who Holds the Guardrails? Measuring Safety-Control Provenance in Publicly Exposed Generative AI](https://arxiv.org/abs/2612.25447) (arXiv, 2026-12-15)
  - Most child-safety evaluations focus on provider-managed AI services. We instead study publicly reachable, unauthenticated self-hosted deployments, where model weights, system instructions, moderation, and administrative…
  - _accepted at a venue (per the authors)_
  - id `gap-89de75c249c9`
- [Google Workspace Now Has 101 MCP Tools for AI Agents, 8 New](https://news.google.com/rss/articles/CBMijwFBVV95cUxNUEphTXNaMzl4UExRRzdXVVdJalBXVHlnTUtGRlEyV0ZKWThRU1k1cEZOWGRWU2FSX18tYUlWelRFVF94dHh2amJVXzEyZjQ5b1pvV21ZWm9RSmM0WmhjUS1fSndPRDhycVR1QzBpb3FDQmJlLVBzTWFBREYwRDREWDVqU0ZfVV9MZkhxR3I0RQ?oc=5) (News: FourWeekMBA, 2026-12-20)
  - reported by FourWeekMBA (found through Google News)
  - _reported by FourWeekMBA (found through Google News)_
  - id `gap-b74c716ae10d`

Research pass (claude-sonnet-5-5): 15 kept of 22 proposed, cost $1.88; dropped: 5 already in the pipeline; 2 date outside the window.
