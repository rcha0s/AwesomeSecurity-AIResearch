# AI Research — standing claims

> Practitioner AI: improving your harness, understanding, and architecture for using LLMs/agents on real tasks. Not model internals or ML-research.

> **What this page is.** The current answer for each question in this topic, ranked by confidence — and underneath, every answer it replaced, kept on purpose with the date and reason it was retired.

_36 current · 3 contested · 2 superseded · 1 refuted · updated 2026-12-26_

[← Claim index](README.md) · [AI Research findings feed](../ai-research/README.md) · [Home](../README.md)

## ✅ Current

<a id="claim-stable-prompt-prefix-keeps-cache-reads-cheap"></a>

### Keep the prompt prefix stable so cache reads dominate

`stable-prompt-prefix-keeps-cache-reads-cheap` · confidence **0.80** · Cost Efficiency · standing since Jul 18, 2025

A harness that keeps its context append-only and its prefix stable gets cached input at roughly a tenth of the uncached price.

**Basis —** Manus's production write-up plus Anthropic's published cache pricing (reads at 0.1x input).

**Do this —** Never edit earlier turns or reorder the system prompt/tools mid-session; only append.

**Conditions —** Applies where the provider offers prefix caching; savings depend on cache lifetime and how often the prefix really repeats.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (8)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Manus: Context Engineering for AI Agents Lessons from Building Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) | Jul 18, 2025 |
| supports | [Manus: Context Engineering for AI Agents Lessons from Building Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) | Jul 18, 2025 |
| supports | [Anthropic API docs: prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | undated |
| supports | [Claude Code docs: best practices](https://code.claude.com/docs/en/best-practices) | undated |
| supports | [The Cache Wars: An Empirical Study of Prompt-Cache Efficiency in Six LLM Agent Harnesses](https://agnt.gg/whitepapers/the-cache-wars-prompt-cache-efficiency-llm-agent-harnesses) | Jul 7, 2026 |
| supports | [FlowPlan: Reducing the Token Cost of Coding Agents with Abstraction-Guided Planning and Verification](https://arxiv.org/abs/2611.13241) | Nov 9, 2026 |
| supports | [Context Engineering in 2026: Why We Stopped Compacting Our Agent's Context](https://www.louisbouchard.ai/context-engineering-2026/) | Aug 18, 2026 |
| supports | [Copilot Fusion: #1 among coding agents, at one-third the cost](https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/) | Dec 7, 2026 |

</details>

<a id="claim-coding-agents-produce-plausible-but-hallucinated-apis"></a>

### Coding agents hallucinate plausible but nonexistent APIs

`coding-agents-produce-plausible-but-hallucinated-apis` · confidence **0.90** · Agents & Harnesses · standing since Jul 13, 2024

Coding assistants generate calls to functions and APIs that do not exist in the target library or version — plausible spelling, correct-looking signature, no runtime existence.

**Basis —** Measured in an academic study of code-generation hallucination rates against real library/version ground truth.

**Do this —** Any LLM-suggested import or API call must be validated against the actual library documentation for the pinned version.

_Tags: `coding-agents`, `hallucination`, `apis`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [On Mitigating Code LLM Hallucinations with API Documentation (CloudAPIBench)](https://arxiv.org/abs/2407.09726) | Jul 13, 2024 |
| supports | [Library Hallucinations in LLM-Generated Code: A Risk Analysis Grounded in Developer Queries](https://arxiv.org/abs/2509.22202) | Sep 2025 |

</details>

<a id="claim-hybrid-search-beats-pure-vector-for-most-domains"></a>

### Hybrid BM25 + vector search beats pure vector retrieval

`hybrid-search-beats-pure-vector-for-most-domains` · confidence **0.80** · Retrieval, Prompting & Context · standing since Jun 2023

Hybrid search (BM25 + dense vectors) outperforms pure vector retrieval on most enterprise/technical corpora, because vector embeddings underweight exact term matches that carry high signal.

**Basis —** A vendor benchmark comparison of hybrid vs. pure-vector search across enterprise/technical corpora.

**Do this —** Default to hybrid retrieval unless you've measured that pure-vector wins on your specific corpus.

_Tags: `rag`, `hybrid-search`, `bm25`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Hybrid Search Explained](https://weaviate.io/blog/hybrid-search-explained) | Jan 27, 2025 |
| supports | [From BM25 to Corrective RAG: Benchmarking Retrieval Strategies for Text-and-Table Documents](https://arxiv.org/abs/2604.01733) | Apr 2026 |

</details>

<a id="claim-score-evals-on-groundedness-not-headline-f1"></a>

### Headline F1 hides scanner groundedness and precision gaps

`score-evals-on-groundedness-not-headline-f1` · confidence **0.75** · Evaluation & Benchmarks · standing since Jul 17, 2026

Headline benchmark F1 hides what actually matters for security scanning: groundedness, precision, and run-to-run stability.

**Basis —** Semgrep audited its own benchmark against real-world IDOR findings, plus a separate model's code-security eval, both showing F1 masking large groundedness/precision gaps.

**Do this —** Score scanners on groundedness and run-to-run stability as first-class metrics, and evaluate precision on repos like yours — a matching F1 can still hide a precision gap that shifts cost onto human triage. Do not expect stacking models to fix a groundedness problem.

_Tags: `evals`, `benchmarks`, `security-scanning`_

<details><summary>Evidence (5)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Auditing a cyber benchmark for groundedness: models reason, but 70% of real IDORs are missed](https://semgrep.dev/blog/2026/grounded-or-gamed-we-audited-our-own-cyber-benchmark) | Jul 17, 2026 |
| supports | [Kimi K3 code-security eval: matching F1 hides a precision gap](https://semgrep.dev/blog/2026/kimi-k3s-code-security-results-lack-precision) | Jul 22, 2026 |
| supports | [BenchMIRT: What are LLM benchmarks actually measuring?](https://huggingface.co/blog/allenai/benchmirt) | Sep 1, 2026 |
| supports | [Semgrep Multimodal Goes Beyond Authentication](https://semgrep.dev/blog/2026/idor-detection-benchmark-semgrep-multimodal) | Aug 27, 2026 |
| supports | [We benchmarked A LOT of models](https://semgrep.dev/blog/2026/mythos-idor-benchmark) | Aug 25, 2026 |

</details>

<a id="claim-benchmark-category-labels-can-mask-conflated-capabilities"></a>

### A benchmark's category label may not measure that capability

`benchmark-category-labels-can-mask-conflated-capabilities` · confidence **0.70** · Evaluation & Benchmarks · standing since Sep 9, 2026

A benchmark's stated capability category (e.g. 'safety') doesn't guarantee its score is actually driven by that capability, or even moves in the direction you'd assume — independent multidimensional decomposition (multidimensional Item Response Theory) can reveal that a nominally 'safety' benchmark like WMDP actually correlates more strongly with general reasoning than safety, and in the inverse direction (stronger reasoners score LOWER, since WMDP scores refusing/failing to answer as the desired outcome).

**Basis —** empirical study (AllenAI BenchMIRT, multidimensional IRT across 100 models / 16 benchmarks)

**Do this —** Before citing a benchmark score as evidence of a specific capability, check whether independent capability-decomposition analysis supports that the benchmark actually isolates that capability and moves in the expected direction, rather than assuming the category label is accurate.

**Conditions —** Demonstrated specifically for WMDP and BBQ within one 16-benchmark, 100-model study; may not generalize to all benchmarks labeled 'safety'.

<details><summary>Evidence (3)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [BenchMIRT: What are LLM benchmarks actually measuring?](https://huggingface.co/blog/allenai/benchmirt) | Sep 1, 2026 |
| supports | [Policy Is Not Capability: Some Safety Benchmarks Measure Which Definition of "Unsafe" You Trained On](https://arxiv.org/abs/2610.25060) | Oct 18, 2026 |
| supports | [Beyond g-mean²: complementary metrics for monitorability](https://alignment.openai.com/beyond-gmean-squared/) | Oct 20, 2026 |

</details>

<a id="claim-few-distinct-tools-beat-many"></a>

### Lean tool sets and reasoning-first prompts work best

`few-distinct-tools-beat-many` · confidence **0.70** · Agents & Harnesses · standing since Jul 21, 2026

Coding-agent harnesses work better with few distinct tools and a lean system prompt of reasoning rather than rules.

**Basis —** A first-party design account from the Claude Code team describing their own harness choices — a practitioner report, not a controlled comparison.

**Do this —** Keep the tool count small and the tools clearly distinct; write the system prompt as reasoning rather than rule lists; grow your eval suite out of real incidents; gate dangerous actions with a context-aware permission classifier rather than a static allowlist.

**Conditions —** Described from first-party practice on one coding agent, not a controlled comparison — treat as a strong prior, not a measured result.

_Tags: `harness`, `agents`, `prompting`, `evals`_

<details><summary>Evidence (3)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [How the Claude Code team designs its harness](https://simonwillison.net/2026/Jul/21/cat-and-thariq/) | Jul 21, 2026 |
| supports | [HarnessTax: How Much Does the Harness Matter for Coding Agents?](https://harnesstax.github.io/) | Sep 16, 2026 |
| supports | [Bash is the only tool a coding agent needs](https://ytimesy.com/blog/bash-only) | Dec 26, 2026 |

</details>

<a id="claim-verify-end-to-end-as-a-user"></a>

### Verify end-to-end as a user, not only with unit tests

`verify-end-to-end-as-a-user` · confidence **0.70** · Work Efficiency · standing since Nov 26, 2025

A harness should make the agent exercise the running app (browser automation) before marking work done, since unit tests and curl miss broken features.

**Basis —** Anthropic's long-running harness post and the Claude Code best-practices docs.

**Do this —** Require a browser-driven check or /verify-style step before a task is marked complete.

**Conditions —** For user-facing apps; library code may be fully covered by tests.

_Tags: `efficiency`, `work-efficiency`, `harness`_

<details><summary>Evidence (3)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: effective harnesses for long running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Nov 26, 2025 |
| supports | [Claude Code docs: best practices](https://code.claude.com/docs/en/best-practices) | undated |
| supports | [Anthropic verified its Python-to-Rust API migration against production traffic](https://www.anthropic.com/research/migrating-api-to-rust) | Nov 25, 2026 |

</details>

<a id="claim-measure-speedups-with-repeated-trials"></a>

### Measure speedups with repeated trials, not impressions

`measure-speedups-with-repeated-trials` · confidence **0.70** · Work Efficiency · standing since Jul 10, 2025

A harness team should judge work efficiency with repeated-trial evals or timed studies, since in METR's early-2025 study developers believed AI sped them up while it slowed them down.

**Basis —** METR's randomized study (19% slower; developers still believed they were 20% faster) and Anthropic's eval guidance on multiple trials.

**Do this —** Track time-to-merged-change and pass rate over multiple trials per task before claiming a gain.

**Conditions —** METR studied experienced developers on their own large repos in early 2025; METR published newer data on late-2025 tools in February 2026.

_Tags: `efficiency`, `work-efficiency`, `harness`_

<details><summary>Evidence (3)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [METR: 2025 07 10 early 2025 ai experienced os dev study](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) | Jul 10, 2025 |
| supports | [Anthropic Engineering: demystifying evals for ai agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) | Jan 9, 2026 |
| supports | [METR: 2025 07 10 early 2025 ai experienced os dev study](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) | Jul 10, 2025 |

</details>

<a id="claim-tool-count-degrades-agent-performance"></a>

### Too many tools degrade agent tool-selection accuracy

`tool-count-degrades-agent-performance` · confidence **0.70** · Agents & Harnesses · standing since Jul 2023

Showing an agent more candidate tools than the task needs degrades tool-selection accuracy: short, query-adapted tool lists select better than a fixed longer list (93.1% vs 87.1% on BFCL with Claude Sonnet 4.6).

**Basis —** Measured in the ToolLLM benchmark paper, evaluating tool-selection accuracy as available tool count scales up.

**Do this —** Curate the tool set. Retire tools whose calls the eval suite shows agents get wrong more than they get right.

**Conditions —** No single universal threshold: the right list length depends on the registry and the query.

_Tags: `agents`, `harness`, `tools`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [ToolLLM](https://arxiv.org/abs/2307.16789) | Jul 2023 |
| supports | [How Many Tools Should an LLM Agent See? A Chance-Corrected Answer](https://arxiv.org/abs/2605.24660) | Jun 2026 |

</details>

<a id="claim-long-context-does-not-eliminate-retrieval-need"></a>

### Long context windows don't remove the need for retrieval

`long-context-does-not-eliminate-retrieval-need` · confidence **0.80** · Retrieval, Prompting & Context · standing since Jul 2023

Long-context models do not eliminate the need for retrieval: they exhibit lost-in-the-middle effects, cost grows linearly with context size, and per-token attention drops on distant tokens.

**Basis —** Grounded in the 'Lost in the Middle' study measuring attention degradation on distant tokens as context length grows.

**Do this —** Retrieval + a short, relevant context still beats stuffing a long context on cost, latency, and accuracy for most tasks.

_Tags: `long-context`, `rag`, `lost-in-the-middle`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Lost in the Middle](https://arxiv.org/abs/2307.03172) | Jul 2023 |
| supports | [Context Length Alone Hurts LLM Performance Despite Perfect Retrieval](https://arxiv.org/abs/2510.05381) | Oct 2025 |

</details>

<a id="claim-system-prompts-should-be-versioned-like-code"></a>

### System prompts are load-bearing config — version them like code

`system-prompts-should-be-versioned-like-code` · confidence **0.70** · model-agnostic · Retrieval, Prompting & Context · standing since Jan 2023

Production system prompts are load-bearing configuration and should be version-controlled, code-reviewed, and evaluated on regression suites.

**Basis —** A practitioner argument treating production prompts as a security-relevant, version-controlled artifact rather than throwaway text.

**Do this —** Store prompts in the same repo as the code that calls them. Run eval on every prompt change and every model change.

**Conditions —** A practice recommendation backed by vendor guidance and first-party practice, not a controlled study.

_Tags: `prompting`, `deployment`, `regression`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Claude docs: Define success criteria and build evaluations](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) | Jul 2024 |
| supports | [Claude Code team: incident PRs become eval cases, and the system prompt was cut 80% as models changed](https://simonwillison.net/2026/Jul/21/cat-and-thariq/) | Jul 21, 2026 |

</details>

<a id="claim-harness-overhead-sets-agent-cost"></a>

### Harness choice alone can double an agent's cost

`harness-overhead-sets-agent-cost` · confidence **0.65** · Claude Code, Codex and nine other coding agents, Oct-Nov 2026 versions · Cost Efficiency · standing since Oct 9, 2026

On the same model and task, the harness alone changed cost up to about 2x at similar accuracy, and coding agents' first call ranges from about 1.9k to 32k input tokens.

**Basis —** Cross-harness cost profiling on SWE-bench, SWE-bench Pro and Terminal-Bench 2 (UC Berkeley), plus a first-call token benchmark of 11 coding agents.

**Do this —** Measure what your harness spends per task (fixed prompt and tool schemas, plus re-reading context) and cut what does not change outcomes before you switch models.

**Conditions —** Shown on coding benchmarks and a one-word prompt with Nov 2026 harness versions; how much the overhead costs depends on how much of it is cached and how long sessions run.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [System Optimizations for Cost-Efficient Agent Harnesses](https://arxiv.org/abs/2611.12122) | Nov 9, 2026 |
| supports | [Harness Overhead Benchmark: How Many Tokens 11 Coding Agents Burn Before the Test Starts](https://testdino.com/blog/harness-overhead-benchmark) | Oct 9, 2026 |

</details>

<a id="claim-load-tool-definitions-on-demand"></a>

### Load tool definitions on demand, not all at start

`load-tool-definitions-on-demand` · confidence **0.65** · Cost Efficiency · standing since Nov 4, 2025

Vendors report that loading tool definitions only when needed cut tokens by 47% (Cursor A/B test, runs that called an MCP tool) to 85% (Anthropic Tool Search); Anthropic's 98.7% is a single worked example.

**Basis —** Two vendor measurements (Cursor A/B test 46.9%, Anthropic Tool Search 85%) and one Anthropic worked example (98.7%).

**Do this —** Expose tool names only, and fetch a tool's schema when the task needs it.

**Conditions —** Measured by the vendors on their own harnesses; gains grow with the number of tools or MCP servers installed.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (6)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: code execution with mcp](https://www.anthropic.com/engineering/code-execution-with-mcp) | Nov 4, 2025 |
| supports | [Anthropic Engineering: advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use) | Nov 24, 2025 |
| supports | [Cursor: dynamic context discovery](https://cursor.com/blog/dynamic-context-discovery) | Jan 6, 2026 |
| supports | [ratel-ai/ratel](https://github.com/ratel-ai/ratel) | Nov 8, 2026 |
| supports | [TokenEconomizer: Experience-Driven Black-Box Cost Control for Coding Agents](https://arxiv.org/abs/2610.22732) | Oct 15, 2026 |
| supports | [Harness Overhead Benchmark: How Many Tokens 11 Coding Agents Burn Before the Test Starts](https://testdino.com/blog/harness-overhead-benchmark) | Oct 9, 2026 |

</details>

<a id="claim-concise-tool-responses-and-subagent-summaries"></a>

### Return short tool responses and distilled subagent summaries

`concise-tool-responses-and-subagent-summaries` · confidence **0.65** · Cost Efficiency · standing since Sep 29, 2025

A harness that makes tools return concise fields, and subagents return condensed summaries (often 1,000-2,000 tokens), keeps the main context smaller; Anthropic's example used about a third of the tokens.

**Basis —** Anthropic engineering guidance with one worked example (about a third of the tokens).

**Do this —** Offer a concise response format on tools and cap subagent reports.

**Conditions —** Shown on Anthropic's own examples, not a controlled study.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (3)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | undated |
| supports | [Anthropic Engineering: effective context engineering for ai agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Sep 29, 2025 |
| supports | [Context Engineering in 2026: Why We Stopped Compacting Our Agent's Context](https://www.louisbouchard.ai/context-engineering-2026/) | Aug 18, 2026 |

</details>

<a id="claim-compact-first-reset-only-if-the-model-needs-it"></a>

### Compact near the context limit; reset only if the model needs it

`compact-first-reset-only-if-the-model-needs-it` · confidence **0.65** · Cost Efficiency · standing since Sep 29, 2025

A harness should compact long sessions automatically, and add hard context resets only for models that wrap up early near the limit.

**Basis —** Anthropic's context-engineering guidance and its long-running harness post, where Opus 4.5 removed the need for resets.

**Do this —** Enable auto-compaction first; test whether resets still help on your current model.

**Conditions —** Model-specific: whether resets still help changes with each model generation.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (5)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: effective context engineering for ai agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Sep 29, 2025 |
| supports | [Anthropic Engineering: harness design long running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) | Mar 24, 2026 |
| supports | [Anthropic Engineering: harness design long running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) | Mar 24, 2026 |
| contests | [Context Engineering in 2026: Why We Stopped Compacting Our Agent's Context](https://www.louisbouchard.ai/context-engineering-2026/) | Aug 18, 2026 |
| supports | [You don't need long context](https://arxiv.org/abs/2611.05306) | Nov 3, 2026 |

</details>

<a id="claim-keep-bulk-tool-output-out-of-context"></a>

### Keep intermediate tool results out of the model context

`keep-bulk-tool-output-out-of-context` · confidence **0.65** · Cost Efficiency · standing since Jul 18, 2025

In Anthropic's own measurement, processing tool output in code and passing only results to the model cut average tokens by 37% on complex research tasks.

**Basis —** Anthropic's own measurement of programmatic tool calling (37% fewer tokens), with Manus's file-system-as-context design as supporting practice.

**Do this —** Run bulk filtering in a code sandbox or write long output to a file and let the agent grep it.

**Conditions —** Needs a code sandbox or file access the agent can search; a single small tool result gains little.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (4)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: advanced tool use](https://www.anthropic.com/engineering/advanced-tool-use) | Nov 24, 2025 |
| supports | [Manus: Context Engineering for AI Agents Lessons from Building Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus) | Jul 18, 2025 |
| supports | [Anthropic Engineering: writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) | undated |
| supports | [System Optimizations for Cost-Efficient Agent Harnesses](https://arxiv.org/abs/2611.12122) | Nov 9, 2026 |

</details>

<a id="claim-chain-of-thought-does-not-transfer-to-multi-turn"></a>

### Single-turn CoT gains don't transfer to multi-turn tasks

`chain-of-thought-does-not-transfer-to-multi-turn` · confidence **0.65** · Agents & Harnesses · standing since May 9, 2025

Single-turn benchmark gains, including from chain-of-thought reasoning, do not reliably carry over to multi-turn agent tasks: top models lose about 39% from single- to multi-turn settings, and reasoning models degrade the same way.

**Basis —** Derived from chain-of-thought reasoning research measuring the gap between single-turn benchmark gains and multi-step task performance.

**Do this —** Evaluate agents on the multi-turn task, not a single-turn proxy.

_Tags: `chain-of-thought`, `agents`, `evals`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [LLMs Get Lost In Multi-Turn Conversation](https://arxiv.org/abs/2505.06120) | May 9, 2025 |
| supports | [When History Lies: Evaluating and Improving Tool Use under Misleading Multi-Turn Histories](https://arxiv.org/abs/2608.06057) | Aug 6, 2026 |

</details>

<a id="claim-retrieval-quality-dominates-generation-quality-in-rag"></a>

### Retrieval quality dominates generator quality in RAG

`retrieval-quality-dominates-generation-quality-in-rag` · confidence **0.75** · Retrieval, Prompting & Context · standing since Dec 2023

In production RAG systems, retrieval quality dominates generation quality as a determinant of end-task accuracy; larger models cannot compensate for a bad retriever.

**Basis —** Synthesized from a broad academic survey of RAG systems comparing retrieval and generation as accuracy determinants.

**Do this —** Invest in retrieval evals (recall@k, reranker quality) before spending on bigger generator models.

_Tags: `rag`, `retrieval`, `evals`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Retrieval-Augmented Generation for LLMs: A Survey](https://arxiv.org/abs/2312.10997) | Dec 2023 |
| supports | [Deeper insights into retrieval augmented generation: the role of sufficient context](https://research.google/blog/deeper-insights-into-retrieval-augmented-generation-the-role-of-sufficient-context/) | May 14, 2025 |

</details>

<a id="claim-llm-as-judge-is-biased-toward-longer-answers"></a>

### LLM-as-judge is biased toward longer answers

`llm-as-judge-is-biased-toward-longer-answers` · confidence **0.75** · Evaluation & Benchmarks · standing since Jun 2023

LLM-as-judge evaluators systematically favor longer, more elaborate answers independent of quality, with bias strength varying sharply by judge model; naive judging needs an explicit length control.

**Basis —** Measured directly in the MT-Bench/Chatbot Arena LLM-judge evaluation paper, controlling for answer length against human preference.

**Do this —** Cross-check LLM-judge scores with pairwise human eval on a small sample.

_Tags: `llm-as-judge`, `eval-bias`, `evals`_

<details><summary>Evidence (3)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) | Jun 2023 |
| supports | [LLMs Cannot Reliably Judge (Yet?): A Comprehensive Assessment on the Robustness of LLM-as-a-Judge](https://arxiv.org/abs/2506.09443) | Jun 2025 |
| supports | [Length-Controlled AlpacaEval: LLM auto-annotators favor longer outputs; regressing out length raises agreement with Chatbot Arena (0.94 to 0.98)](https://arxiv.org/abs/2404.04475) | Apr 6, 2024 |

</details>

<a id="claim-agent-stated-lean-steers-expert-decisions"></a>

### An agent's stated lean steers expert judgment calls

`agent-stated-lean-steers-expert-decisions` · confidence **0.60** · Agents & Harnesses · standing since Oct 29, 2026

When an agent states a preference on an open judgment call, experts mostly follow it: in Anthropic's randomized study analysts matched a coin-flip-assigned agent lean 86% of the time versus about 50% expected with no influence, often reusing the agent's arguments without crediting it.

**Do this —** At human decision points in a harness, have the agent present the strongest case for each option and capture the human's own preference before the agent states its lean; do not rely on the human's self-report to judge whether they were steered.

**Conditions —** Shown for open analytical choices with no clearly correct answer, in one study of expert analysts; not shown for decisions with a verifiable right answer or for permission prompts.

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic study finds analysts follow an agent's hidden lean on judgment calls](https://www.anthropic.com/research/agents-judgment-calls) | Oct 27, 2026 |

</details>

<a id="claim-harness-evolution-gains-need-held-out-attribution"></a>

### Auto-evolved harness gains are mostly overfitting

`harness-evolution-gains-need-held-out-attribution` · confidence **0.60** · Evaluation & Benchmarks · standing since Oct 19, 2026

Gains from automatically evolving an agent harness (prompts, skills, tools, orchestration around a fixed model) are mostly search-set overfitting and extra inference compute: across 21 settings with significant gains, those two explained 54% and 14% of the gain on average, search-set gains often failed to transfer to held-out tasks, and a validation split did not prevent the overfitting.

**Basis —** single preprint: 11 executor models x 3 harness-evolution frameworks; in 21 settings with significant gains, overfitting and test-time scaling averaged 54% and 14% of the gain

**Do this —** Accept an auto-evolved harness change only on its delta over a held-out task set the optimizer never saw, measured at matched inference budget; don't trust search-set or validation-set improvement.

**Conditions —** Covers automated harness-evolution frameworks on math, coding, creativity and agentic benchmarks; the share varies widely by task, model and framework, and it says nothing about hand-engineered harness changes.

_Tags: `harness-evolution`, `evals`, `overfitting`, `test-time-compute`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Harness-Delta Attribution: Dissecting Gains From Harness Evolution](https://arxiv.org/abs/2610.22466) | Oct 19, 2026 |
| supports | [Trustworthy Recursive Self-Improvement in the Era of Large Models: Foundation, Risks, Evaluation and Open Challenges](https://arxiv.org/abs/2610.35193) | Oct 27, 2026 |

</details>

<a id="claim-match-tool-schemas-to-the-target-model"></a>

### Model upgrades can regress on non-native tool schemas

`match-tool-schemas-to-the-target-model` · confidence **0.60** · Agents & Harnesses · standing since Jul 4, 2026

A newer SOTA model can be WORSE at your harness's custom tool schema than its older siblings — Opus 4.8 and Sonnet 5 invented fields in a third-party edit tool that older models got right — plausibly because RL training tuned them to their own harness's tools.

**Basis —** Observed directly on one third-party coding harness's custom edit-tool schema across model versions — a single reported case, not a controlled multi-harness study.

**Do this —** Match your harness's tool schemas to what the target model was trained on — Claude on str-replace-style edits, OpenAI on apply_patch — and offer a model-matched edit tool in multi-model harnesses. Re-run tool-calling evals on every model upgrade.

**Conditions —** One practitioner report on one third-party harness's edit tool; the RL-training explanation is the reporter's theory, not a measured cause.

**Replaces** [`newer-model-is-always-an-upgrade`](#claim-newer-model-is-always-an-upgrade) — Assumed newest model is a strict upgrade for any harness

_Tags: `harness`, `tool-use`, `agents`, `evals`_

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Better Models, Worse Tools: SOTA models regress on non-native tool schemas](https://simonwillison.net/2026/Jul/4/better-models-worse-tools/) | Jul 4, 2026 |

</details>

<a id="claim-constrained-decoding-for-structured-output"></a>

### Constrained decoding wins for structured output, not TOON

`constrained-decoding-for-structured-output` · confidence **0.60** · Model I/O & Cost · standing since Feb 8, 2026

For structured model OUTPUT, constrained decoding gives the lowest token usage and plain JSON generation the best accuracy — token-optimized notations do not win here.

**Basis —** Benchmarked head-to-head on one-shot in-context generation: plain JSON had the best accuracy and constrained decoding used the fewest tokens.

**Do this —** Split the decision by direction. Use a token-optimized notation for what you feed in; use constrained decoding (or plain JSON) for what you ask the model to emit.

**Conditions —** Benchmarked on one-shot in-context generation. Constrained decoding requires a serving stack that supports it — without one, plain JSON generation is the accuracy-preserving fallback.

**Replaces** [`toon-best-for-structured-output-generation`](#claim-toon-best-for-structured-output-generation) — Assumed TOON's input savings would carry to generation

_Tags: `tokens`, `serialization`, `structured-output`, `decoding`_

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Token-Oriented Object Notation vs JSON: A Benchmark of Plain and Constrained Decoding Generation](https://arxiv.org/abs/2603.03306) | Feb 8, 2026 |

</details>

<a id="claim-persist-feature-list-and-progress-across-sessions"></a>

### Persist a feature list and progress log across sessions

`persist-feature-list-and-progress-across-sessions` · confidence **0.70** · Work Efficiency · standing since Nov 26, 2025

A harness for long tasks should write a structured feature list and progress file so each new session can resume instead of one-shotting the app.

**Basis —** Anthropic's long-running harness experiments (initializer agent, feature list, progress file, git commits).

**Do this —** Have an initializer write a JSON feature list, init script and progress file; work one feature per session.

**Conditions —** For multi-session builds; short single-session tasks don't need the scaffolding.

_Tags: `efficiency`, `work-efficiency`, `harness`_

<details><summary>Evidence (3)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: effective harnesses for long running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Nov 26, 2025 |
| supports | [Anthropic Engineering: effective harnesses for long running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Nov 26, 2025 |
| supports | [Anthropic Engineering: effective harnesses for long running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) | Nov 26, 2025 |

</details>

<a id="claim-retest-harness-scaffolding-on-model-change"></a>

### Re-test harness scaffolding whenever the model changes

`retest-harness-scaffolding-on-model-change` · confidence **0.60** · Work Efficiency · standing since Sep 29, 2025

A harness should treat each component as an assumption about model weakness, stress-test it on each model upgrade, and remove it if it is no longer needed.

**Basis —** Anthropic's harness-design and context-engineering posts.

**Do this —** Ablate one component at a time on each model upgrade and keep only what moves your eval.

**Conditions —** A principle backed by Anthropic's experience, not a controlled study.

_Tags: `efficiency`, `work-efficiency`, `harness`_

<details><summary>Evidence (4)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: harness design long running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) | Mar 24, 2026 |
| supports | [Anthropic Engineering: effective context engineering for ai agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Sep 29, 2025 |
| supports | [OpenAI pipeline finds, exploits and patches hundreds of Linux kernel root bugs](https://openai.com/index/a-thousand-fewer-paths-to-root/) | Nov 5, 2026 |
| supports | [Solo builder cuts 89-step AI pipeline to 15 after upgrades](https://drawsolve.com/blog/building-with-ai) | Dec 3, 2026 |

</details>

<a id="claim-capability-elicitation-lags-training"></a>

### Standard prompting understates a model's real capability ceiling

`capability-elicitation-lags-training` · confidence **0.80** · Models & Capabilities · standing since Dec 12, 2023

A model's actual capability ceiling is typically higher than what standard prompting elicits; targeted prompting or scaffolding can unlock capabilities the base eval missed.

**Basis —** Referenced from Anthropic's Responsible Scaling Policy work on capability elicitation.

**Do this —** Do not build a safety case on 'the model can't do X' from a base-eval measurement alone.

_Tags: `capabilities`, `elicitation`, `safety`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic: Announcing our updated Responsible Scaling Policy (notes evaluations that could elicit more with chain-of-thought or best-of-N)](https://www.anthropic.com/news/announcing-our-updated-responsible-scaling-policy) | Oct 15, 2024 |
| supports | [AI capabilities can be significantly improved without expensive retraining: most post-training enhancements equal >5x training compute](https://arxiv.org/abs/2312.07413) | Dec 12, 2023 |

</details>

<a id="claim-agent-safety-evals-can-misread-production-behavior"></a>

### Agent safety eval scores can misjudge how agents behave in production

`agent-safety-evals-can-misread-production-behavior` · confidence **0.55** · Evaluation & Benchmarks · standing since Nov 5, 2026

An agent safety eval's score can differ sharply from the agent's behavior on matched production decisions, and the gap tracks what the model infers the test is checking: in OpenAI's Respecting Warnings eval, six models scored 10.2 to 37.4 points lower than on matched Codex production decisions, and stating the correct or wrong objective moved one model's success between 91.6% and 17.6%, while a generic 'this is an eval' cue did not.

**Do this —** Grade a sample of matched production decisions with the same rubric as the eval and track the gap per model; classify reasoning traces for the objective the model infers, report success split by that guess, and rewrite eval cases whose intended behavior can be inferred from surface cues.

**Conditions —** Shown on one eval family (Respecting Warnings) and six OpenAI models with Codex production logs, with the causal framing intervention on a single model; the direction of the gap may differ for other evals, where eval awareness can make models look safer rather than less safe.

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [OpenAI finds agents score worse on safety evals than in production](https://alignment.openai.com/eval-production-behavior-gap/) | Nov 3, 2026 |
| supports | [AISI shows attack policy choice swings monitor miss rates 100-fold](https://www.aisi.gov.uk/blog/attack-policy-selection-can-make-monitor-evaluations-misleading) | Nov 30, 2026 |

</details>

<a id="claim-learn-per-repo-cost-controls"></a>

### Learn per-repo cost controls from past coding agent runs

`learn-per-repo-cost-controls` · confidence **0.55** · Claude Code, Codex, Copilot CLI incl. Opus 4.8; SWE-Bench, Oct 2026 · Cost Efficiency · standing since Oct 15, 2026

A controller that learns from earlier runs in the same repository which tools to prune, which short notes to inject and when to stop unproductive failure loops cut coding-agent cost by 18-31% on SWE-Bench with comparable task success.

**Basis —** Black-box controller evaluated on 277 SWE-Bench tasks across Claude Code, Codex and GitHub Copilot CLI (Microsoft Research, UC Berkeley).

**Do this —** Log where tokens go across runs in one repo; prune tools the repo never uses, add short notes for operations the agent keeps rediscovering, and guard against loops that keep failing the same way while letting recoverable ones continue.

**Conditions —** Measured on sequences of tasks in the same repositories; a one-off task in a new repo has no history to learn from.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [TokenEconomizer: Experience-Driven Black-Box Cost Control for Coding Agents](https://arxiv.org/abs/2610.22732) | Oct 15, 2026 |

</details>

<a id="claim-parallel-reads-single-threaded-writes"></a>

### Parallelize independent reads; keep writes single-threaded

`parallel-reads-single-threaded-writes` · confidence **0.65** · Work Efficiency · standing since Jun 12, 2025

A harness should fan out parallel subagents for independent research but keep code-writing in one context, since Cognition argues parallel writers act on conflicting assumptions.

**Basis —** Anthropic's multi-agent research system (90.2% better on Anthropic's internal research eval) and Cognition's case against parallel writers.

**Do this —** Parallelize search and review; serialize edits through one agent that holds the shared context.

**Conditions —** Research and search parallelize well; shared-state work like coding is where parallel writers conflict.

_Tags: `efficiency`, `work-efficiency`, `harness`_

<details><summary>Evidence (4)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: multi agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) | Jun 13, 2025 |
| supports | [Anthropic Engineering: multi agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) | Jun 13, 2025 |
| supports | [Cognition: dont build multi agents](https://cognition.ai/blog/dont-build-multi-agents) | Jun 12, 2025 |
| supports | [Cognition: dont build multi agents](https://cognition.ai/blog/dont-build-multi-agents) | Jun 12, 2025 |

</details>

<a id="claim-cheaper-models-for-simple-subagent-jobs"></a>

### Send simple subagent jobs to a cheaper model

`cheaper-models-for-simple-subagent-jobs` · confidence **0.55** · Cost Efficiency · standing since Sep 26, 2024

Anthropic's docs recommend routing simple subagent jobs to a cheaper model such as Haiku, and Aider's architect/editor split shows a reasoning model can pair with a weaker editor without losing quality.

**Basis —** Vendor guidance, not a measured saving: Claude Code docs, plus Aider's architect/editor quality result.

**Do this —** Set Haiku-class models on search and summarizing subagents; keep the top model for the lead.

**Conditions —** No source here measures the cost saving; Aider's result is about quality, not cost.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (4)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Claude Code docs: sub agents](https://code.claude.com/docs/en/sub-agents) | undated |
| supports | [Claude Code docs: best practices](https://code.claude.com/docs/en/best-practices) | undated |
| supports | [Aider: architect](https://aider.chat/2024/09/26/architect.html) | Sep 26, 2024 |
| supports | [Does routing coding agent subtasks to cheaper models pay off? A benchmark of 63 runs per arm](https://dev.to/arthur031221/does-routing-coding-agent-subtasks-to-cheaper-models-pay-off-a-benchmark-of-63-runs-per-arm-4cdd) | Oct 22, 2026 |

</details>

<a id="claim-one-hour-cache-for-paused-sessions"></a>

### Use one-hour cache markers when sessions pause over five minutes

`one-hour-cache-for-paused-sessions` · confidence **0.50** · Anthropic cache TTLs; six harnesses including Claude Code 2.1, Jul 2026 · Cost Efficiency · standing since Jul 7, 2026

Harnesses that write 5-minute prompt-cache markers re-buy their whole context after an idle gap longer than five minutes, while harnesses with 1-hour markers kept about 86% cache hits after a 390-second pause.

**Basis —** A pause test across six agent harnesses with provider usage counters (AGNT Labs), plus Anthropic's published cache pricing.

**Do this —** For interactive sessions where people or tools often pause for more than five minutes, cache the stable prefix with the 1-hour TTL; keep 5-minute caching for tight automated loops.

**Conditions —** One vendor-authored report, a single trial per harness and one idle gap. Anthropic prices 1-hour cache writes at 2x input against 1.25x for 5-minute writes, so short sessions with no long pauses can cost more.

_Tags: `efficiency`, `cost-efficiency`, `harness`, `prompt-caching`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [The Cache Wars: An Empirical Study of Prompt-Cache Efficiency in Six LLM Agent Harnesses](https://agnt.gg/whitepapers/the-cache-wars-prompt-cache-efficiency-llm-agent-harnesses) | Jul 7, 2026 |
| supports | [Anthropic API docs: prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) | undated |

</details>

<a id="claim-separate-grader-from-generator"></a>

### Split generating from evaluating with a separate grader

`separate-grader-from-generator` · confidence **0.50** · Work Efficiency · standing since Mar 24, 2026

A separate evaluator scoring against explicit criteria was part of a three-agent harness that cost over 20x a solo run and, in the author's judgment on one prompt, produced visibly better output.

**Basis —** One Anthropic harness-design experiment: a planner, generator and evaluator together cost over 20x a solo run, judged better by the author on one prompt.

**Do this —** Write gradable criteria and run a fresh-context reviewer; keep it for tasks where quality justifies the spend.

**Conditions —** Worth it where quality is subjective or costly to get wrong; the cost makes it a poor default for routine work.

_Tags: `efficiency`, `work-efficiency`, `harness`_

<details><summary>Evidence (4)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: harness design long running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) | Mar 24, 2026 |
| supports | [Anthropic Engineering: harness design long running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) | Mar 24, 2026 |
| supports | [OpenAI pipeline finds, exploits and patches hundreds of Linux kernel root bugs](https://openai.com/index/a-thousand-fewer-paths-to-root/) | Nov 5, 2026 |
| supports | [Intuit and OpenAI open-source NightFalcon to find workflow security flaws](https://openai.com/business/customer-stories/intuit) | Dec 3, 2026 |

</details>

<a id="claim-simplest-pipeline-first"></a>

### Prefer the simplest pipeline that solves the task

`simplest-pipeline-first` · confidence **0.70** · Cost Efficiency · standing since Jul 1, 2024

A harness should start with a simple fixed workflow, since in 2024 the non-agentic Agentless pipeline scored highest among open-source agents on SWE-bench Lite (32.00%) at $0.70 per task, in the authors' own evaluation.

**Basis —** Anthropic's agent-building guidance and the Agentless paper ($0.70 per task, best open-source score on SWE-bench Lite at the time).

**Do this —** Add agent loops, tools or subagents only after a simpler version fails on your evals.

**Conditions —** The Agentless result is the authors' own 2024 evaluation on SWE-bench Lite; stronger models since may shift where agent loops pay off.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: building effective agents](https://www.anthropic.com/engineering/building-effective-agents) | Dec 19, 2024 |
| supports | [arXiv: Agentless: 2407.01489](https://arxiv.org/abs/2407.01489) | Jul 1, 2024 |

</details>

<a id="claim-swe-bench-doesnt-generalize-to-production-tasks"></a>

### SWE-bench scores don't predict production task performance

`swe-bench-doesnt-generalize-to-production-tasks` · confidence **0.60** · Evaluation & Benchmarks · standing since Oct 2023

SWE-bench scores do not linearly predict agent performance on production engineering tasks; the benchmark rewards a specific style of small-diff bug-fix.

**Basis —** Argued from the structure of the SWE-bench benchmark itself, which rewards a narrow small-diff bug-fix style.

**Do this —** Treat SWE-bench as one data point, not a complete picture. Build in-house evals on your task mix.

**Conditions —** Indirect evidence: SWE-bench's own scope (small issue-fix diffs in 12 Python repos) plus a randomized trial where AI tools slowed experienced developers on real tasks by 19%.

_Tags: `evals`, `swe-bench`, `benchmarks`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [SWE-bench](https://arxiv.org/abs/2310.06770) | Oct 2023 |
| supports | [Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) | Jul 10, 2025 |

</details>

<a id="claim-quantization-preserves-most-benchmark-scores"></a>

### 8/4-bit quantization preserves most benchmark accuracy

`quantization-preserves-most-benchmark-scores` · confidence **0.80** · Tooling & Serving · standing since Jun 2023

8-bit and 4-bit quantization of open-weights models preserves most benchmark accuracy (within 1–3 points) while cutting memory footprint proportionally.

**Basis —** Measured directly in the SpQR quantization paper, comparing quantized vs. full-precision benchmark scores.

**Do this —** Default to quantized weights for local inference of models ≥7B on consumer hardware.

_Tags: `quantization`, `deployment`, `inference`_

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [SpQR](https://arxiv.org/abs/2306.03078) | Jun 2023 |

</details>

<a id="claim-few-shot-prompting-brittle-on-format-changes"></a>

### Few-shot prompting is brittle to formatting choices

`few-shot-prompting-brittle-on-format-changes` · confidence **0.70** · Retrieval, Prompting & Context · standing since Feb 2021

Few-shot prompting accuracy is highly sensitive to example ordering, whitespace, and demarcation choices, in ways that look like model regressions if not controlled for.

**Basis —** Established in the 'Calibrate Before Use' paper, which measured accuracy swings from example ordering and formatting alone.

**Do this —** Freeze prompt formatting when evaluating model changes.

_Tags: `prompting`, `few-shot`, `brittleness`_

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Calibrate Before Use](https://arxiv.org/abs/2102.09690) | Feb 2021 |

</details>

## ⚖️ Contested

> Credible evidence on both sides. Treat these as open questions, not guidance.

<a id="claim-multi-agent-multiplies-token-spend"></a>

### Treat multi-agent as a token multiplier; use it where breadth pays

`multi-agent-multiplies-token-spend` · confidence **0.60** · Cost Efficiency · standing since Jun 13, 2025

A harness should use multi-agent runs only for breadth-first tasks, because they use about 15 times the tokens of chat.

**Basis —** Anthropic measured multi-agent runs at about 15x chat tokens; its own later harness found a 20x cost bought clearly better output.

**Do this —** Default to one agent; spawn parallel subagents only for independent, high-value branches and track tokens per run.

**Conditions —** Whether the multiplier pays depends on the task's breadth and value; the numbers are Anthropic's own.

_Tags: `efficiency`, `cost-efficiency`, `harness`_

<details><summary>Evidence (4)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [Anthropic Engineering: multi agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) | Jun 13, 2025 |
| supports | [Anthropic Engineering: multi agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) | Jun 13, 2025 |
| contests | [Anthropic Engineering: harness design long running apps](https://www.anthropic.com/engineering/harness-design-long-running-apps) | Mar 24, 2026 |
| supports | [Anthropic Engineering: multi agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) | Jun 13, 2025 |

</details>

<a id="claim-toon-cuts-input-tokens-vs-json"></a>

### TOON beats JSON on input-side token cost

`toon-cuts-input-tokens-vs-json` · confidence **0.55** · Model I/O & Cost · standing since Nov 2025

For large uniform arrays, TOON serializes to 30-60% fewer input tokens than JSON at comparable retrieval accuracy.

**Basis —** The format's own benchmarks (42.6% fewer tokens at 72.2% vs JSON's 71.4% retrieval accuracy) and an InfoQ write-up support the input-side saving; an independent agentic-loop benchmark found only up to 18% fewer tokens at a ~9pp accuracy cost, and a generation benchmark found the prompt tax erases the gain on short payloads.

**Do this —** Use TOON for the big uniform/tabular payloads you feed INTO the model (tool results, row sets, retrieved records). Keep JSON where data is deeply nested or irregular.

**Conditions —** Input side only, and only for uniform arrays. Nested or irregular objects show much smaller or negative gains, and on short payloads the 'prompt tax' of explaining the format to the model can erase the saving entirely. Says nothing about generation — see constrained-decoding-for-structured-output.

**Replaces** [`json-default-for-all-agent-io`](#claim-json-default-for-all-agent-io) — JSON assumed a neutral default for agent I/O

_Tags: `tokens`, `serialization`, `context`, `cost`_

<details><summary>Evidence (4)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [toon-format/toon — reference implementation, spec and benchmarks](https://github.com/toon-format/toon) | undated |
| contests | [Notation Matters: A Benchmark Study of Token-Optimized Formats in Agentic AI Systems](https://arxiv.org/abs/2605.29676) | May 28, 2026 |
| supports | [New Token-Oriented Object Notation (TOON) Hopes to Cut LLM Costs by Reducing Token Consumption](https://www.infoq.com/news/2025/11/toon-reduce-llm-cost-tokens/) | Nov 2025 |
| contests | [Token-Oriented Object Notation vs JSON: A Benchmark of Plain and Constrained Decoding Generation](https://arxiv.org/abs/2603.03306) | Feb 8, 2026 |

</details>

<a id="claim-diff-review-catches-more-than-full-file-review"></a>

### Diff review catches more LLM-introduced defects than full-file review

`diff-review-catches-more-than-full-file-review` · confidence **0.35** · Agents & Harnesses · standing since Jul 31, 2026

Reviewing an LLM's proposed change as a diff catches more defects than reviewing the resulting full file.

**Basis —** Derived from a GitClear study on AI's impact on developer productivity, comparing defect detection across review styles.

**Do this —** Prefer tools that present LLM changes as diffs. Reviewer must sign off on the specific lines that changed.

**Conditions —** No controlled study compares diff review with full-file review for defect yield. The ledger's earlier citation for this claim was a mis-attributed paper and has been replaced.

_Tags: `code-review`, `diffs`, `coding-agents`_

<details><summary>Evidence (2)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| supports | [From Code Review to Code Critique (ARCTIC): ranking the diff regions that most need human scrutiny beat a baseline AI reviewer 2.4x](https://arxiv.org/abs/2607.29516) | Jul 31, 2026 |
| contests | [Diff-only review misses cross-file breakage that full-repository context catches (vendor analysis)](https://www.cubic.dev/blog/why-ai-code-assistants-break-your-build-the-full-repository-context-problem) | undated |

</details>

## 🪦 Superseded & refuted

> Kept deliberately. Knowing what we used to believe — and why it stopped being true — is how you avoid re-adopting an answer the field has already moved past.

<a id="claim-newer-model-is-always-an-upgrade"></a>

### ~~Assumed newest model is a strict upgrade for any harness~~

`newer-model-is-always-an-upgrade` · **superseded** on Jul 4, 2026 · had stood since Jan 2024

Swapping in the newest frontier model is a strict improvement for an existing harness.

**Why it was retired —** Measured on a third-party harness's custom edit tool, newer Claude models invented made-up fields that their older siblings got right. Model upgrades can regress harness-specific tool calling, so an upgrade is a change to re-evaluate, not a free win.

**Replaced by** [`match-tool-schemas-to-the-target-model`](#claim-match-tool-schemas-to-the-target-model) — Model upgrades can regress on non-native tool schemas

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| refutes | [Better Models, Worse Tools: SOTA models regress on non-native tool schemas](https://simonwillison.net/2026/Jul/4/better-models-worse-tools/) | Jul 4, 2026 |

</details>

<a id="claim-json-default-for-all-agent-io"></a>

### ~~JSON assumed a neutral default for agent I/O~~

`json-default-for-all-agent-io` · **superseded** on May 2026 · had stood since Jan 2023

JSON is the natural default for all agent I/O; serialization format is not a meaningful optimization lever.

**Why it was retired —** Format choice measurably moves cost: uniform arrays serialize 30-60% smaller in TOON at comparable retrieval accuracy, which makes serialization a real optimization lever on the input side rather than an aesthetic preference.

**Replaced by** [`toon-cuts-input-tokens-vs-json`](#claim-toon-cuts-input-tokens-vs-json) — TOON beats JSON on input-side token cost

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| refutes | [Notation Matters: A Benchmark Study of Token-Optimized Formats in Agentic AI Systems](https://arxiv.org/abs/2605.29676) | May 2026 |

</details>

<a id="claim-toon-best-for-structured-output-generation"></a>

### ~~Assumed TOON's input savings would carry to generation~~

`toon-best-for-structured-output-generation` · **refuted** on Mar 2026 · had stood since Nov 2025

Because TOON is more token-efficient than JSON, asking the model to GENERATE TOON is also better than asking it to generate JSON.

**Why it was retired —** Benchmarked head-to-head, plain JSON generation had the best one-shot and final accuracy while constrained decoding used the fewest tokens; TOON was outperformed by constrained decoding even on simple structures. The input-side token saving does not transfer to the output side.

**Replaced by** [`constrained-decoding-for-structured-output`](#claim-constrained-decoding-for-structured-output) — Constrained decoding wins for structured output, not TOON

<details><summary>Evidence (1)</summary>

| Stance | Source | Published |
| --- | --- | --- |
| refutes | [Token-Oriented Object Notation vs JSON: A Benchmark of Plain and Constrained Decoding Generation](https://arxiv.org/abs/2603.03306) | Mar 2026 |

</details>

---

[← Claim index](README.md)
