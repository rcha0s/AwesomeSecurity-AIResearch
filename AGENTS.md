# AGENTS.md — operating manual for firstmate & coding agents

This repo is a **firstmate**-managed project. Ongoing development runs as `ship`
(→ PR) and `scout` (→ report) tasks in **direct-PR mode**: every change lands on a
branch and a PR you review/merge on GitHub. Nothing is merged unseen.

## What this project is

An auto-updating analyzer that scans RSS, research sitemaps, GitHub, GHSA, HN and
peer-reviewed venues (plus ad-hoc LinkedIn/X/article adds) for
**AI and security** material, extracts the most *teachable* lessons, scores them by
newness / novelty / relevance, derives an actionable leverage per finding, and grows
three source-cited public knowledge directories — **`ai-security/`**, **`product-security/`**,
**`ai-research/`** — plus a rolling **`NEWSLETTER.md`** and **`TRENDS.md`**.

## Repo layout

```
config.yaml               # scoring weights, decay half-life, thresholds, freshness window
data/ai-security.json     # AI Security pool (source of truth)
data/product-security.json# Product Security pool (source of truth)
data/ai-research.json     # AI Research (practitioner) pool (source of truth)
data/claims.json          # CLAIM LEDGER — durable standing answers + supersession edges
data/news_stories.json    # STORY LEDGER — one row per story + every covering source; never pruned
data/taxonomy.yaml        # THE vocabulary: 3 topics x fixed domain IDs (ais.* ps.* air.*)
data/streams.yaml         # research streams across the taxonomy (Harness Engineering); scripts/streams.py loads it
data/resources.json       # standing resources (leaderboards, tools): curated, never aged out; reviewed PRs only (scripts/streams.py)
data/taxonomy_migration.json # one-time label -> ID table (every pre-migration label)
data/taxonomy_proposals.json # verified new-domain proposals (taxonomy_proposals.py)
data/archive.json         # aged-out findings (preserved, not shown)
data/sources.json         # ranked source registry (add via add_source.py; reviewed PRs only)
data/hot_incidents.json   # Hot incidents section: curated summaries held to the hot bar (scripts/hot_incidents.py)
data/source_stats.json    # per-source hit-rate counts written by scans (overlaid on the registry)
data/candidates.json      # transient ingest staging (gitignored)
data/_raw/                # transient fetched article text (gitignored)
data/_practitioner_signal.json # Reddit self posts (title, permalink, score, comments, sub, created), gitignored
data/arguments.json       # "what practitioners are arguing" rows (committed; written only by arguments.py merge)
data/_arguments_out.json  # the scan session's staged arguments (gitignored)
scripts/arguments.py      # signal view + merge/validate of the arguments; rows age out after 14 days
scripts/common.py         # shared helpers, TOPICS, schema, scoring, Jina fetch
scripts/sources_registry.py # source registry + hybrid ranking
scripts/aggregate.py · ingest_github.py · ingest_youtube.py · add.py  # ingest → candidates
scripts/ingest_youtube.py # registered YouTube channels (yt-dlp): `youtube_per_channel` / `youtube_max_per_run`, in-window videos only
scripts/ingest_json_feeds.py # CISA KEV (exploited in the wild) + HF Daily Papers + hackingincidents.ai incidents.json (keyless JSON, no RSS; each incident stages its primary article, max 8 per run)
scripts/ingest_curator_links.py # stories tl;dr sec's recent issues link to (article = citation)
scripts/ingest_x_list.py  # X list, last 24h, local runner only (read-only via Interceptor)
scripts/ingest_reddit.py  # subreddit lane, official API (app-only OAuth): link posts stage their article; self posts -> data/_practitioner_signal.json
scripts/paper_gate.py     # paper admission gate: venue acceptance | HF Daily Papers | trusted-curator link
scripts/add_source.py     # register a source (x/blog/newsletter/github/youtube); `deactivate <id> --reason`
scripts/select_batch.py   # scan pre: cut staged candidates to this run's batch (rest -> data/_scan_backlog.json)
scripts/backfill.sh       # backfill a past window in chunks via a one-shot launchd job (issue #52)
scripts/merge_analysis.py # validate + domain-ID gate + dedup + route + ground + rerank
scripts/taxonomy.py       # the only taxonomy loader (`taxonomy.py list` = analyzer's domain list)
scripts/migrate_taxonomy.py # free-text domain -> ID (idempotent; rerank runs it too)
scripts/taxonomy_proposals.py # record verified proposals; recurring -> `taxonomy` issue
scripts/verify_citations.py # ground each lesson excerpt vs its source (hallucinated quote → review)
scripts/readability.py    # deterministic readability check of each brief (title..action; never excerpts)
scripts/rewrite_guard.py  # restores any rewritten brief field whose facts changed (vs data/_analysis_draft.json)
scripts/retitle.py        # cut existing titles to 12 words, no list: list | check FILE | apply FILE (Moved stubs)
scripts/rerank.py         # decay + composite + sort + prune stale → archive
scripts/generate_site.py  # README.md + the 3 topic trees + per-entry pages
scripts/generate_stream.py # docs/streams/<id>.md + <id>.json (JSON Feed 1.1) per stream in data/streams.yaml
scripts/story_ledger.py   # story ledger: shortlist, judge verdicts (same/update/new), ledgering
scripts/replay_stories.py # replay a window of pool history through the story matcher (ISC-21)
scripts/claims.py         # claim model: validation, supersession edges, ordering, lineage
scripts/add_claim.py      # the ONLY sanctioned writer for data/claims.json (CLI)
scripts/generate_claims.py# claims/ — standing answers on top, retired ones underneath
scripts/generate_html.py  # docs/index.html — THE SITE (filterable, self-contained, no Jekyll)
scripts/templates/site.html # the site template (__DATA__ placeholder; a code asset, not data)
scripts/trends.py         # data/trends.json + TRENDS.md (emerging themes)
scripts/focus.py          # which focus area (config.yaml `focus:`) an item matches (pure)
scripts/weekly_digest.py  # docs/digest.md: the last 7 days of focus items (Mac wrapper, weekly)
scripts/generate_newsletter.py # NEWSLETTER.md (rolling, 3 topic sections)
scripts/generate_review.py# REVIEW.md (non-vetted queue: needs_review or below composite floor)
scripts/eval_integrity.py · eval_recall.py · eval_golden.py · eval_history.py · eval_readability.py  # Phase 3 evals (see Evals)
scripts/run_golden_local.sh # weekly golden-set analyzer run; scan_containment.sh = the shared session lockdown
data/evals/               # golden.json (answer key), recall-<week>.json, golden-<date>.json, history.json
scripts/importance.py     # newsworthiness signal — ranks the REVIEW.md queue (editorial track)
scripts/newsworthy.py     # pre-analysis big-story signal for batch selection: markers + same-story corroboration
scripts/hot_incidents.py  # the hot bar, data/hot_incidents.json validation, README/site/feed rendering
scripts/hot_watch.py      # hourly between-scan watch (.github/workflows/hot-watch.yml): opens a hot-incident issue
scripts/promote_editorial.py # applies the editorial agent's promotions (integrity floor enforced)
scripts/merge_guard.py    # auto-merge security boundary: is this PR content-only? (pure)
scripts/automerge.py      # drives .github/workflows/automerge.yml (REST gh api only)
scripts/scan_keeper.py    # the scan-keeper loop's rules: wait / reopen / merge / fix / report (see Scan keeper)
scripts/merge_gate.py     # checks a scan PR must pass to auto-merge; the Phase 3 eval hook
scripts/content_checks.py # http(s)-only URLs, render equality, claim history (used by the gate)
.claude/skills/           # /research-scan /add-resource /add-source /editorial-review — the LLM stages
docs/                     # GENERATED site served by GitHub Pages (branch main, folder /docs)
README.md · NEWSLETTER.md · TRENDS.md · REVIEW.md · ai-security/ product-security/ ai-research/ claims/  # GENERATED
# Curated view = VETTED findings (novelty gate) PLUS a separate "Trending & In the News"
# section from the editorial track; everything else waits in REVIEW.md.
```

## Domains are IDs

Every entry's `domain` is an ID from `data/taxonomy.yaml` that belongs to its topic
(`ais.prompt-injection` on an `ai-security` entry). `merge_analysis.py` holds anything
else for review; rerank normalizes old free-text labels through the alias map. Claim
work follows the domain's `claim_eligible` flag (it replaced the 13 interests.yaml
clusters). Add or rename a domain only in the YAML, and never reuse or change an ID:
retire it into `aliases`. A recurring verified `proposed_domain` opens a `taxonomy` issue.
Ingestors emit `guess_domain` as an ID too: the `sources.yaml` keyword router still makes
every ingest decision and topic guess (its class is kept as `guess_label`); the ID is
picked from the taxonomy's keyword hints within that topic.

## How far back a scan looks

- Scan windows: daily scans use a 7-day window (`ingest_days`) for stories and claims; only backfill runs reach 31 days. Claims are still checked against prior work to catch refutations. (Rohan, 2026-10)

Older stories were covered by earlier scans. Each scan weighs its findings
against the whole ledger, so a new result that supports, contests or refutes an
old claim is still caught. `add.py` keeps `max_age_days`. A feed or sitemap date can be a republish or a
site rebuild, so the page's own `Published Time` decides wherever the text is
fetched: `ingest_sitemap.py` drops a page it can't fetch (tried twice) instead
of dating it by `<lastmod>`, `fetch_raw.py` refuses a page older than the
window with `STALE` and writes no text, and `merge_analysis.py` refuses a new
entry whose saved page is older than `max_age_days`.

## What ages out

Findings age out after `max_age_days` into `data/archive.json`. Claims and
news never do: news stories (editorial promotions and news-gated items) stay in
their pools, and rerank pulls any archived news back. Keeping is not showing:
the front page's "Trending & In the News" lane shows only the last
`news_front_page_days` (7), newest first, at most `news_front_page_max` (30).
Every kept story is on the site's News tab, grouped by month. Every row carries a `kind`:
`story`, or `advisory` (one vendor product's patch or bug notice with limited reach).
The analyzer sets it on a brief or finding when it reads the article (`kind`, optional
`kind_reason`; `merge_analysis.clean_kind` drops a malformed value). A row it has not labelled
is judged by `briefing.classify_story`, which only calls an unvetted, single-source news brief
an advisory when its headline is a patch notice, a bulletin, a CISA KEV addition or a CVE write-up (a flaw being exploited is not enough: mass exploitation is often the story; a
Patch Tuesday roundup is one however widely covered), and never a curator's pick, an editorial
promotion or a vetted finding. Advisories stay in the pools and on the News tab's "Advisories
(N)" filter (the tab opens on "Stories"); Biggest this week, Top stories and the front page's
news lane leave them out. Biggest ranks coverage, then exploited, then newest; Top stories
coverage (capped at 3), then composite, then newest. Retired claims
fold into a collapsed section under the live ones.

A story that matches a focus area (below) and comes from a high-tier feed is kept
like news too, whatever the feed's track (`common._focus_news`): rerank restores it
from the archive and never prunes it. GitHub and HN items are excluded; their volume
would swamp the lane. Grounding still applies. OWASP ACS (2026-09-01) sat archived,
held for novelty, until this.

The Learn tab never ages out either. It lists every vetted finding that passes the What to
learn filters (`config.yaml learning:` proof, `min_pointers`, a goal), from the pools and
the archive, newest first with no cap and no window: `briefing.learning_all` shares its
filters with the Briefing lane (`learning_picks`), which keeps its `max` and `days` and links
to the tab. The page draws 20 rows at a time, so the list can grow without limit.

## Your focus (config.yaml `focus:`)

Rohan's focus areas (MCP security, prompt injection, AI supply chain, AI-assisted
security review, guardrails, red teaming, AI regulation for insurers) are named once,
as taxonomy domain IDs and/or keyword phrases. `focus.py` matches a story or claim to an
area by domain ID or by whole-word keywords in its title/takeaway/summary/statement.
The Briefing opens with a "Your focus" lane (`briefing.focus_stories`,
`focus_claim_changes`): matching stories of the last 7 days, most areas matched first,
then newest; `lane_min` earlier ones fill in on a thin week. Biggest, top stories,
claim changes and Efficiency leave out what the lane took, so nothing shows twice;
generic CVEs and efficiency items still show below it. The README teaser leads with the
same lane. Add an area or keyword in `config.yaml` only; add a domain in the taxonomy
YAML (never reuse or rename an ID).

`scripts/weekly_digest.py` writes `docs/digest.md` (title, one-line takeaway, link per
item, plus claim changes) from the same rules, no top-up. `run_scan_local.sh` runs it on
`focus.digest_weekday` (0 = Monday ... 6 = Sunday; env `DIGEST_WEEKDAY` overrides, `any`
runs it daily) before `post`, so the scan PR carries it. After the PR opens, and only
when env `DIGEST_NOTIFY_URL` is set, the wrapper POSTs `{"message": ...}` to it with
curl (10 second limit, failure ignored, URL never logged). No URL is stored in the repo.
launchd passes no environment, so when the variable is unset the wrapper reads it from
`~/.config/awesomesec/env`: the first `DIGEST_NOTIFY_URL=value` line (optional matching
quotes, `http(s)://` values only), parsed as text and never sourced; no other key is read.

## Priority labs (config.yaml `limits.priority_labs`)

Rohan, 2026-12-26: "prioritize anthropic and openai research articles. never miss them" and
"frontier labs are the next in priority". `first` is Anthropic and OpenAI; `next` is the
other frontier labs. `common.lab_tier` and `common.lab_research` are the one rule, judged on
the article's own URL, and every step uses them. A first-tier post is research when it sits
under `research_paths`, its feed files it under `sections` (OpenAI's own categories), or its
title or excerpt names one of `terms`; the looser `unsorted_terms` ("research") count unless the
feed files it under `business_sections` (Product, Startup, ...). Customer stories, team and category pages (`skip`) and undated pages never
count. For first-tier research:

- **Ingest:** staged even when no router keyword matches (`aggregate.lab_label`). A site with
  no sitemap is read from its static index page (`ingest_sitemap.fetch_index`:
  alignment.anthropic.com).
- **Read:** `common.fetch_readable` gets page text from the r.jina.ai reader and raises when the
  site refused the reader, so a bot-check page is never saved as an article. OpenAI began
  refusing it on 2026-12-26, so a host in `limits.direct_read_hosts` is then read directly with
  our own User-Agent (`common.fetch_direct`). List a host only if its robots.txt allows it;
  never work around a site that refuses our own request too.
- **Batch:** back in after any prefilter drop but the same URL, never set aside as a copy of
  another outlet's story (the outlet still leads that story), and dealt first in the lab lane
  with no per-source cap and whatever the deny list says. A leftover always gets a news brief,
  ahead of every other brief. Once the story ledger covers its URL (a scan judged it), it
  waits in the backlog (`select_batch.lab_split`). The next tier is dealt after it.
- **Shown:** in the news lane whatever its feed's `track` or scores, once its quotes ground
  and it is not refuted. The next tier, and a first-tier post that is not research, needs
  relevance `next_min_relevance`. A fresh vetted finding stays a finding.
- **Checked:** `harness_watch.py` reads the first-tier labs' own listings every 3 hours and
  opens a "Missed lab post" issue for research published `miss_after_days` to
  `miss_window_days` ago that the pools, archive and story ledger do not hold. Close it by
  adding the post (/add-resource). What it cannot see: a post on neither lab's registered
  listings.

## What to learn (config.yaml `learning:`)

The Briefing's second lane, right after Your focus, shows at most `max` (3)
vetted findings from the last `days` (14) that pass three filters in
`briefing.learning_picks`: proof (the finding or a covering source links the work itself on a
`proof_hosts` host, such as a repo but not its issues, or a page under a `host/path` entry
(`anthropic.com/research`, `microsoft.com/en-us/research`: below the section's index), or its
takeaway or summary states a measured comparison), `min_pointers` (1; it was 2, which passed
none of the 10 candidates on 2026-11-14, and a second publisher is usually an echo of one
vendor post, so more parties now rank a row first instead of gating it) independent parties (an X post by its author, a
repo by its owner and folded into that owner's own site, a github.io or substack blog by its
subdomain; the curator pick or X list post that brought it in is not a second voice), and a match to one of `goals` (domain IDs or whole-word keywords, as in focus). Each
card shows the finding's own `actionable` step as "Try this." and why it is there. News
briefs, held and unverified entries never show, nothing is topped up, and Biggest, top
stories and Efficiency leave its picks out. The README teaser shows the same picks. Tune it in `config.yaml` only.

## The weekly learn-and-try list (`learning.weekly`, ISA F13)

The lane above is a hard filter for three items. `scripts/weekly_learn.py` is the wider weekly
sweep (Rohan, 2026-11-29: "everything that has happened this week in AI security/research
that should be added into learnings ... to learn about or upskill/experiment on"). Once a
week the Mac wrapper (`run_scan_local.sh`, beside the digest, soft-fail) writes
`docs/learn-weekly.md` and the state `data/learning_weekly.json`, so the scan PR carries
them. It is **code only: no model call and no spend**. Every title, link, step and lesson
is a pool row's own field or a public API's own answer, so it cannot invent a source. Its
only network use is the gap sweep below.

- **Pool:** verified rows of the last `days` (7) in `ai-security` and `ai-research` (or any
  topic when a `learning.goals` entry matches), one per story, no patch notices (`kind`
  `advisory`), news briefs included.
- **Tiers:** *Try* links the work itself (a `proof_hosts` link or a measured result) and has a
  step; *Understand* has a step or lessons but nothing to run; *Watch* is a brief with
  neither. Ranked by goals matched, proof, independent parties, then composite. At most
  `max` (12), and never more than half Watch.
- **It iterates through the state file.** `python scripts/weekly_learn.py mark <id> tried|skip|queued
  [--note ...]`: tried and skipped never come back, queued ones sit in their own
  Queued section (kept after the row ages out), and an unmarked item is shown for
  `carry_weeks` (2) weeks and then drops, so next week's list is new items. Marks are
  committed like any data change (a PR), which is the friction a later version could remove.
- `--due` is true on `weekday` (6 = Sunday; env `LEARN_WEEKDAY` overrides, `any` runs daily),
  and on the Monday to Wednesday after it when no list was written for 9 days or more, so a
  Sunday whose scan was skipped or failed is made up that week. Bounded on purpose: the
  runner sees state only after a scan PR merges, so an unbounded catch-up would open a
  second PR every day while one waits for a human. An empty or unreadable state is never due
  off the weekday. `--dry-run` prints the list and writes nothing.
- **The gap sweep (`scripts/learn_gap.py`)** is the part that goes past what the daily scan
  ingested ("everything that happened this week"). It pulls three dated, keyless public
  searches for the last `days`, one query per `gap_terms` term: arXiv (cs.CR, cs.AI, cs.LG,
  cs.CL), Hacker News (Algolia, at least `gap_hn_min_points` points) and Google News RSS
  (vendor advisories, news and newsletter posts on sites no registered feed covers). It keeps
  what names a term in the title (arXiv: or two terms in the abstract; news: and an AI word,
  so phone "jailbreaks" drop out), and drops every URL or arXiv id the pools, the archive or
  the story ledger hold, and any news title that is near-identical to a held title (a Google
  News link is a redirect, so the URL cannot be matched). What is left is shown under "Not in
  the pipeline yet": unvetted candidates to read, at most `gap_max` (16), best-first within
  each kind of source and round-robin across them, so one chatty source cannot fill the lane.
  A hard time cap (`gap_time_cap_s`, 150) stops new requests, so a hung source cannot stall
  the scan. About 35 requests a week, about a minute. A failed source is a one-line note,
  never an error; `learning.weekly.gap_sweep: false` turns the sweep off and `gap_news: false`
  the news source. Generic web search was tried first and could not enumerate a week's items
  at all (2026-11-29).
- **Weekly roundups (`gap_roundups`)** are the fourth source and the one that closed most of
  the measured gap below. A person who reads the week's AI-security news has already picked
  out the items; the sweep reads the newest `gap_roundup_max_posts` (2) posts of each
  configured roundup feed inside the window (Hackaday "This Week in Security", Help Net
  Security "Week in review"), takes every paragraph that links out and names both an AI word
  and a security word, and lists it with the publisher's own link, so the URL dedupe against
  the pools works (unlike a Google News redirect). Add a roundup as `{name, feed, title_re}`
  (`own_links: true` when it links its own articles); a feed needs a category or main feed
  that carries the post (Hackaday's tag feed lagged a week; Help Net's main feed holds only
  about three days, so by a Monday catch-up run last Sunday's review may be gone, and the
  sweep names any roundup with no post in the window). Safety: a post is fetched only when
  its URL is https on the feed's own site (and after redirects), feedparser is given bytes,
  the page is parsed with a linear HTML parser, Google and social links are skipped, and a
  URL with control, bidi or backslash characters or over 400 characters is refused. Two of 17 live items were already
  held and were dropped by URL. Limits: it reads only the roundups listed; a roundup whose
  page is not `<p>` paragraphs gives nothing (SecurityWeek's "In Other News" gave one junk
  blurb and was left out); a post that no listed roundup, arXiv, Hacker News or Google News
  surfaces is still missed.
- **Measured coverage gap (2026-11-29), so it is not retried blindly.** One extended model
  web search for the week of Nov 23-29 named seven items; the pipeline already held one (the
  malicious `agent-framework` PyPI versions, Nov 17, outside the 7-day window) and the first
  three sources found none of the rest: a Meta agent that exfiltrated memories through a
  malicious page (a Hackaday roundup item, from NebuSec), a Claude Desktop Dispatch extension
  flaw, Ox Security's MCP "Plug and Pray" study, a Roo Code allowlist-bypass CVE, Lakera's
  memory-injection research. Eight more Google News queries with a looser "AI word plus
  security word" title filter added two items and a pile of webinars and listicles, and none
  of the five, so that change was dropped. The Hackaday roundup alone held the Meta agent item
  and three other AI-security stories that no source had found, which is why roundups were
  added. Still not found by any source: the Dispatch flaw, "Plug and Pray", the Roo Code CVE
  and Lakera (they were in no roundup this week). Closing that needed a weekly model pass,
  which Rohan approved on 2026-11-29 (next bullet).
- **The weekly research pass** (`learning.weekly.research`; `scripts/run_weekly_research.sh`,
  `.claude/skills/weekly-research/SKILL.md`, `scripts/learn_research.py`). On the list's day,
  before the list is built, contained Sonnet sessions search the web for the week's
  AI-security and AI-research items, open each page, and stage items in
  `data/_scan_research_out.json` with a verbatim `quote` from the page. **The session's output
  is a claim, never a fact.** Code re-fetches every page itself and keeps an item only if:
  its URL is https on a public host (no localhost, private or metadata address, re-checked at
  every redirect hop), its date is in the window, the pools, archive and ledger do not already
  hold it (URL or near-identical title), and **its quote is in the page's visible text**
  (typography ignored). A quote that is not on the page means the model did not read it or
  invented it: the item is dropped and counted. Survivors (text made inert for markdown) go to
  `data/learning_research.json` with the pass's measured cost and are listed under "Found by
  the weekly research pass"; a research item wins over a gap or roundup item for the same page.
  The summary, lesson and experiment are the model's words and the list says so.
- **Its lockdown is its own** (`scan_containment.sh`, `contained_research_claude`), not a
  loosened copy of the scan's: WebSearch, WebFetch, Read and Write, and exactly one writable
  file, allowed as `Edit(data/_scan_research_out.json)` (Claude Code scopes every file write
  under Edit rules: an `Edit(**)` deny, or a `Write(<path>)` allow alone, left the first three
  real runs unable to write). No shell, no Glob or Grep, no agents, no MCP, no reads outside
  the repo, of `~/.ssh`, `~/.claude`, `~/.config`, `.env*`, `.claude/**`, `data/_*` or `.git`.
  It reads attacker-controlled pages, so the design assumes a page can fully steer it: the
  worst it can do is write a wrong claim into one file that code then checks, and issue web
  fetches (a channel to the outside; what it can read in a scheduled run is a fresh worktree
  of public repo files). **The daily scan session cannot write `data/learning_*.json`** (a
  deny in `SETTINGS`), and `learn_research.trusted_item` re-validates every state record on
  read (inert text, https URL, date, id), so a forged record renders nothing live.
- **Bounds, from the PR #226 audit.** Money: `max_usd` ($3), `max_turns` (40), and one pass
  per list cycle (Sunday through its Monday-Wednesday catch-up; `learn_research.py cycle`),
  tracked outside the worktree in `~/.local/share/awesomesec-runner/research-cycle*`. The done
  marker is written only after a clean session was merged, and its verified items are saved
  beside it, so an analysis-empty same-day retry restores them instead of starting a second
  session or losing them. A pass that did not finish may retry, at most twice per cycle. The
  state file is written atomically (a merge killed by its alarm cannot leave a truncated
  file). Time: a wall alarm (1200 s) that kills claude itself (the runner
  `exec`s it; as a child of the alarmed shell it survived as an orphan), 240 s alarms on the
  code steps after it, a 64 KB cap on the stage file, a 30 s deadline per fetched page, and
  `learn_gap.plain` bounded (input cut to 4,000 characters, patterns run per token, a token over
  200 characters dropped: it was quadratic on "a." runs and cubic on "@" runs, enough to hang
  the scan before `post`). Not on the scan's budget ledger (like the golden run); each run's
  cost is recorded beside its items. Soft: a failure exits 0 and the list builds without
  research items. `learning.weekly.research.enabled: false` turns it off.
- **What the check proves, and what it does not.** Code keeps an item only if a quote of ten or
  more words is in the page's content text as whole words (not in nav, footer, aside, template
  or hidden elements) and the page's own publish date, when it declares one, is within three
  days of the model's. That proves the page says those words. It does not prove the title,
  summary, lesson or experiment are right (the model's words), or that the host is
  trustworthy (no credibility floor), and a page that declares no date keeps the model's, shown
  as "the page declares none". The heading says exactly that.
- **Three focused passes, not one** (Rohan, 2026-11-29, "3 focused passes"). A recall check
  of the first list against the 8 in-window items hand-checked as missing from the pipeline
  (OX Plug and Pray, VulnCheck credential harvesting, PolinRider, Swiss NCSC, WebSec
  benchmark, Google semantic governance, Formalize or Lose It, THN malicious coding agents)
  found 1 of 8 (about 12%; a small, hand-picked benchmark): one session sees only 14 to 30
  pages. So `learning.weekly.research.passes` (defaults in `weekly_learn.DEFAULTS`:
  incidents, research, standards, at most 4, each `{name, focus}`) runs one session per pass,
  each with its own brief in the prompt and its own caps (`max_usd` $1.50, 40 turns, 900 s).
  Cost $0.30 to $0.60 a pass, about $1.50 a week (measured $1.48 for the first run), at most
  $4.50 an attempt. The first pass starts the cycle's record and later ones are merged with
  `--accumulate` (same code checks; an item an earlier pass kept is a duplicate), but only when
  a record exists from this run or a restore. **Progress is per pass**, kept outside the
  worktree: a pass is done when its session ended cleanly and its items merged, and the record
  is saved after every successful merge. A retry (the same day's analysis-empty rerun or a
  catch-up day, at most two attempts a cycle) restores the record, skips finished passes and
  runs the rest; the cycle is done when every pass is. `total_s` (2,700 s) stops new passes
  from starting, so `post` is never pushed past a known limit. Later passes cannot see earlier
  passes' items (the session cannot read data staging files), so they may re-propose them;
  code drops the duplicates. Recall is still a sample: re-measure against any hand-checked
  list before trusting a number.
- Not built: a model pass over the pipeline's own Try items to write a longer experiment.

## Findings vs claims (two different questions)

The pools answer **"what was published lately"** — a rolling feed that ages out after
`max_age_days`. The **claim ledger** (`data/claims.json`) answers **"what should I do
right now, and what did that replace"**. It is durable: claims never age out.

- A claim has a `status`: `current` · `contested` · `superseded` · `refuted`.
- A claim has a `title` of at most 12 words, distinct from its `statement`: the card shows
  the title with the statement clamped to two lines under it (`claims.py` refuses one
  without; `add_claim.py new` needs `--title`, `add_claim.py titles FILE` sets several).
- Supersession is an **edge written on both ends** — the retired claim gets
  `superseded_by` + `superseded_on` + `supersession_reason`; the winner gets `supersedes`.
  `scripts/add_claim.py supersede` writes both, so they can never drift apart.
- `claims.py` enforces the invariants: unique kebab ids, edges resolve, edges are
  reciprocal, the graph is acyclic, retired claims must name a successor AND a reason,
  live claims cannot already be superseded, every claim needs at least one evidence URL.
- Live claims show best first (`claims.rank_score`): current before contested, then confidence less
  an age penalty (`config.yaml claims:`, 0.1 per year the claim's newest evidence trails the ledger's
  newest, capped at 0.3). A claim's `applies_to` says what its truth depends on: `agnostic` (holds
  whichever model runs underneath, no penalty, badge "model-agnostic") or `model-era` (shown on
  particular models, with an optional `model_note`). Absent means not classified yet and ranks as
  `model-era`. Set it with `add_claim.py new --applies-to` or `add_claim.py applies FILE`. The site's
  default claims sort ("Best first"), the README and the claims/ pages all use the same score.
- **Never hand-edit `data/claims.json`** — use `scripts/add_claim.py` (it re-validates the
  whole ledger before saving). Never delete or rewrite a retired claim's history; the
  record of what we used to believe is the product, not clutter.
- Renderer contract: live claims on top ordered `current` → `contested` by confidence;
  retired ones pushed to the bottom, most recently retired first, each struck through
  with its reason and a link to the claim that replaced it.

## How to run

The pools are the source of truth; the LLM analysis lives in the two skills.

```bash
# Ingest
python scripts/aggregate.py
python scripts/add.py "<url>"          # ad-hoc; --text/--file fallback for LinkedIn

# Analysis is done by the /research-scan or /add-resource skill, which writes
# data/analysis_out.json, then:
python scripts/merge_analysis.py
python scripts/add_claim.py validate    # ledger integrity (edges resolve, no cycles)
python scripts/generate_site.py
python scripts/generate_claims.py
python scripts/generate_html.py

# Other ingestors (no cookies; `gh` must be authed for GitHub/GHSA):
python scripts/ingest_github.py --max 5
python scripts/ingest_ghsa.py --max 25    # reviewed supply-chain advisories (gh)
python scripts/ingest_hn.py --max 6       # Hacker News velocity signal
python scripts/ingest_conferences.py --max 20  # peer-reviewed venues via arXiv
python scripts/ingest_json_feeds.py       # CISA KEV + Hugging Face Daily Papers + hackingincidents.ai ledger
python scripts/ingest_curator_links.py    # tl;dr sec issue links (--dry-run [--misses R])
SCAN_RUNNER=local python scripts/ingest_x_list.py --dry-run  # X list, local Mac only
python scripts/ingest_reddit.py           # r/netsec etc. via the Reddit API (--dry-run); skipped without credentials
python scripts/ingest_youtube.py          # recent videos of registered channels (yt-dlp; capped)
```

### Reddit (practitioner signal, official API)

`ingest_reddit.py` reads the subreddits in `config.yaml reddit.subreddits` (netsec,
cybersecurity, AI_Agents, LLMDevs, devsecops) through Reddit's official API with
app-only OAuth: a client-credentials token from `www.reddit.com/api/v1/access_token`
(HTTP basic auth), then `oauth.reddit.com/r/{sub}/new` and `/top?t=day` as JSON, one
request per sub per sort, with the User-Agent `awesomesec-research/1.0`. Credentials are
the env vars `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` only; create them as a
"script" app at reddit.com/prefs/apps (redirect URI `http://localhost`). Unset, the lane
logs "skipped: no Reddit API credentials" and exits 0. On the Mac,
`run_scan_local.sh` reads them from the Keychain just before `run_scan.sh pre` and gives
them to that one command only (the model session's `env` unsets them). Store them once:
`security add-generic-password -s awesomesec-reddit -a client_id -w '<client id>'` and
`security add-generic-password -s awesomesec-reddit -a client_secret -w '<client secret>'`. The token stays in memory, goes
only in the Authorization header, and is never logged or put in a URL. The keyless
scraping routes (`.json`, `.rss`, the shreddit partial) are not used: Reddit blocks them
on purpose, and a user login or a browser is out of scope (ISA ISC-A7). A 401, 403, 429
or network error is logged and the exit code stays 0: a scan never fails because of
Reddit.

A thread alone never becomes a finding. Posts newer than `reddit.lookback_hours` (48)
with at least `reddit.min_score` that pass the curator ingestor's on-thesis filter
(taxonomy keyword hint in the title or a self post's `selftext`, no excluded term, not on
the news deny-list) go
one of two ways:

- A link post whose `url` is not a Reddit host stages that article as the
  candidate's `source_url` (`source_id` `reddit:<sub>`, `discovered_via: "reddit"`),
  with the thread as `reddit_url`, `reddit_score` and `reddit_comments`;
  `merge_analysis.stamp_curator` copies them onto the pool entry. At most
  `reddit.max_per_run` (6) are staged, best engagement (score + 2 x comments) first,
  and anything the pools, archive or story ledger hold is skipped.
- A self post (`is_self`) is not staged. It is upserted into the gitignored
  `data/_practitioner_signal.json` (rows older than `reddit.signal_days` drop out) for
  the "what practitioners are arguing" section (ISC-61). Crossposts, galleries and
  links to Reddit itself are neither.

`merge_analysis.py` holds any entry whose citations are all Reddit URLs
(`common.reddit_only`, judged after `stamp_brief`): `needs_review` plus `citation_hold`.
It is also a hard floor in code: such an entry is never curated, never editorially
promoted (`editorial_eligible`), and never in the news lane (`is_news_curated`,
`is_news_story`, so no brief or promotion shows it), and `merge_gate.py` refuses a scan PR
whose rendered page shows a row citing only Reddit ("reddit-only citation on a shown
entry"; it only adds a refusal). A backfill run skips the
lane (Reddit cannot be windowed). `www.reddit.com` and `oauth.reddit.com` are in `allowlist.FIXED_HOSTS`.

### What practitioners are arguing (ISC-61)

The Briefing shows "What practitioners are arguing" after the focus lane and Biggest this
week. The raw signal never reaches the site (`data/_practitioner_signal.json` is
gitignored), so the daily scan session synthesizes it (research-scan step 7b). `pre`
runs `arguments.py freeze` before the session starts, writing the code-owned
`data/_scan_arguments_signal.json` (Edit-denied with the other `data/_scan*` files) from
the Reddit signal file plus the staged candidates (Reddit links, X list posts). The
session reads `python scripts/arguments.py signal`, which shows only that frozen file
(it also cannot Edit `data/_practitioner_signal.json`; pool entries are not signal at
all), and writes at most
`arguments.max_new_per_run` (5) arguments to `data/_arguments_out.json`, and
`arguments.py merge` validates them into the committed `data/arguments.json`:

- The model supplies a one-sentence position, an optional one-sentence counterpoint (each
  at most `text_max_chars`, 280) and 2 to 6 URLs. Every URL must be a Reddit thread or
  X post permalink (ASCII-only match, so lookalike letters fail) AND appear in the frozen
  signal, or the argument is dropped. Text containing a URL scheme, `www.` or a bare
  domain (`.com`, `.io`, `.xyz`, ...) is refused, by `arguments.py` and again by the gate. The stored
  URL, its label (`r/sub`, `@handle`) and all engagement numbers come from the signal, never
  from the model. The session cannot Edit `data/arguments.json`.
- Engagement weight: a Reddit thread counts score + 2 x comments. The X list lane captures
  no like or reply counts, so an X post counts `arguments.x_author_weight` (25) per
  distinct author, count-based rather than engagement-based. A row's weight is the sum; the
  section ranks by it and shows at most `max_rows` (5); the file keeps `store_max` (10).
- A row leaves the file and the page `row_days` (14) days after the day it was written.
  A new row that shares a thread with an old one replaces it.
- `content_checks.arguments_problems` (run by `merge_gate.py` on the file and on the
  rendered payload's `arguments`) refuses a scan PR whose rows break the schema, whose
  source is not a Reddit or X permalink, whose label disagrees with its URL, or whose weight
  is not the formula's. It cannot see the gitignored signal; the "link appeared in the
  signal" rule is `arguments.py`'s. `merge_guard.py` is unchanged: `data/arguments.json` is
  an ordinary content file. The page renders every value through `esc()`/`txt()`/`safeUrl()`/`num()`,
  and an empty section renders nothing.

### Curator links (tl;dr sec)

tl;dr sec links the week's best security research, much of it on small blogs with
no feed of their own; those were most of the recall eval's misses. Its RSS feed is
gone (`tldrsec.com/feed` redirects to a 404; its registry row is deactivated with
`add_source.py deactivate`), so `ingest_curator_links.py` reads the public issue pages
listed in `tldrsec.com/sitemap.xml` (the recall eval's source too; the `/t/Newsletter`
archive page skipped an issue when probed). It takes the newest
`curator_links.max_issues` (2) issues **by issue number** and dates each by the page's
own publish date (its JSON-LD `datePublished`, else `article:published_time`), never by
sitemap lastmod: that is an edit date (#126, from 2022, carried 2026-05-28; most issues
share one 2025-04 bulk touch). Of those, issues published in the last
`curator_links.lookback_days` (14) go through `eval_recall`'s issue parser, which stages each lead story link that is on-thesis (taxonomy hints, excluded
terms, news deny-list), not on a paywalled host (`curator_links.paywall_hosts`: never
staged, so never fetched), not a sponsor placement, and not already in the pools, the
archive or the story ledger. The citation is the article, with tracking params
stripped; the candidate carries `source_id: curator:tldrsec`, `curated_by: tldrsec`
and `curator_issue`, which `merge_analysis.py` copies onto the pool entry. Follow-on
paragraphs (supporting links under a headline) are not staged. A staged link's
credibility is `curator_links.source_rank` (70): the linked blog is usually unknown to
the registry, so the curator's pick lifts it above the neutral 50 and the 45
`min_credibility` bar, but below tl;dr sec's own 80.

### X list (local runner only)

`ingest_x_list.py` stages the last 24 hours of Rohan's X list
(`x_list.list_url` in `config.yaml`). `run_scan.sh` adds it to the ingestors only when
`SCAN_RUNNER=local`, and the script itself exits 0 with a "skipped" line under `CI` or
`GITHUB_ACTIONS`, when `SCAN_RUNNER` is not `local`, and when Interceptor or its test
profile is unavailable, so a closed Chrome never fails a scan.

- **Read-only, in its own tab.** It drives the Interceptor CLI (arg arrays, never a
  shell string) in the `interceptor-test` profile and the `x-list` tab group, and pins
  every call after `open` to its own tab id with `--tab`. The only verbs it can run are
  `open`, `read`, `links`, `scroll down`, `tab close`, `query` and `html` (posts only), enforced in `build_command`
  and tested; it never clicks, types, evals, posts, likes, follows or replies. The
  profile is signed into Rohan's main X account, so the lane stays read-only.
- **24-hour lookback, hard** (`x_list.lookback_hours`). A post is dated by its status id
  (a snowflake, so exact); a repost carries the original post's time. Older or undated
  posts are dropped. Replies and off-thesis posts (the taxonomy keyword hints and
  excluded terms `eval_recall.on_thesis` uses, then the news deny-list) are dropped, and
  so is anything already in the pools, archive or story ledger.
- **Citation.** If the post links an article (a non-X host; a `t.co` link is expanded by
  reading its redirect, not following it), the article is `source_url` and the post is
  `tweet_url`. With no article, the post text is staged as `raw_path` (the `add.py --text`
  mechanism) and the post URL is `source_url`, so the analysis session never fetches
  x.com. Candidates carry `discovered_via: x-list`, `source_id: x:list` and the author.
- **Batch.** `x` is its own ingestor class in `select_batch.py` with a floor of one
  slot (`batch_class_min`); `x_list.source_rank` (60) sets its credibility.
- **Coverage.** A background tab does not load more of the list on `scroll down`, so one
  read sees only 5 to 10 posts. `ingest_x_list.py --collect` reads the list and upserts the
  posts by status id into the gitignored `data/_x_list_seen.json` (rows older than 48h
  dropped); the scan-time run merges that store with a fresh read before the 24h filter,
  and falls back to the store alone when the fresh read is skipped. The optional launchd
  job `scripts/install_launchd.sh --xlist` (`--uninstall-xlist` removes it) runs
  `--collect` every 3 hours from the runner clone, with the same local-only refusals,
  never activating the tab, logging `[x-list]` lines to `data/_scan.log`.
- **How a post is read (2026-12-26).** X leaves the posts out of a background tab's page
  text, so when the text holds none the lane finds the post elements with `query` and
  reads each with `html` (the selector and the ref shape are pinned in `build_command`).
  A page that opens and yields no post logs `X list: WARNING ...`, and in a scan the same
  line goes into the PR body (`data/_scan_lane_outcomes.md`): from 2026-12-22 the lane had
  read 0 posts for four days without saying so.
- **Hardening.** `open` is limited to an `https://x.com/i/lists/<id>` URL with only
  `--text-only`, `--full`, `--json` and `--timeout <int>` (`--activate` is refused). The tab
  id is read from `open --json` (`data.tabId`) or the first output line only, never the
  page text. Interceptor must be 0.16 or newer. `fetch_raw.py` never fetches x.com,
  twitter.com or t.co, so a staged post keeps the text already in its `raw_path`.

### X roster: who else to read, kept by code (Rohan, 2026-12-28)

Rohan: "researchers that are providing such value on a regular cadence, I want you to add
those to our lists so that we are not missing them." `data/x_roster.json` is that list:
researchers, labs and vendor research teams the lane reads whether or not they are on
Rohan's X list. It is a file here; **nothing is ever written to X**, so his own list and
account are untouched. The 3-hourly `--collect` job does two things with it, in its own
`x-search` tab group (Interceptor's `open` reuses a group's tab, so two readers must never
share one):

- **Reads it.** Two searches a run, eight accounts each (`from:a OR from:b`), so every account
  is read several times inside the 24h window. The posts go into the same store as the
  list's and pass the same filters, batch cut, grounding and curation bar. **Joining buys no
  trust**, because two posts with five likes are enough to join: a post by an account code
  added is staged as `x-roster` at the neutral rank 50, never counts as an independent outlet
  and joins no story group (`newsworthy.analyze`), gets no news brief for a marker, and has no
  weight in "What practitioners are arguing". Only `seed` and `hand` rows are trusted, so an
  account that left the file, or a file nobody can read, earns none either. A seeded or hand-added account, or one also seen on the list,
  counts like a list post.
- **Grows it.** Two published pages a run, least recently asked first: "who posted this?"
  (`url:"..."`). An author counts only when their own post's link resolves to that page. An
  account that shared `promote_min_findings` (2) different pages this site published within
  `evidence_days` (60) joins at the next scan (`update_roster`, at most `max_adds_per_run`),
  and the scan PR carries the change. An account code added leaves after `quiet_days` (90)
  without a share; one added by hand stays. News outlets' pages (`news_hosts`) do not count.

**Why not trending posts by likes.** Measured 2026-12-28: twelve topic searches with a like
floor returned mostly growth accounts, while asking who shared ten published pages found
sharers for five of them, among them the authors (METR, JFrog, SafeDep's founder,
Anthropic's Samuel Marks). Also measured: 86 posts staged from the X list so far, none shown.
Most are chatter that scored low; the roster is meant to change what comes in, so check that
number again after a month. Evidence lives in the gitignored `data/_x_authors.json` beside the
seen store. The scan session cannot Edit the roster (`scan_containment.sh`). To add
an account by hand, edit the file in a PR (`by: "hand"`); to remove one for good, also put its
handle in the file's `removed` list, or its old shares bring it back. A failed search, a broken
share record or a broken roster file is logged and never costs the list's posts; a backfill
skips the roster update. Limits: a page nobody posts by its
URL (most arXiv papers) finds nobody, and X shows one screen per search.

### Conference ingestion

The approved venues (USENIX Security, NDSS, IEEE S&P, IEEE SaTML, ACM AISec, ACM CCS, plus
security-gated NeurIPS/ICML/ISSTA) publish no usable feed, and some proceedings
are paywalled — which we never fetch. Authors record acceptance in the arXiv
`comments` field, so `ingest_conferences.py` searches that (`co:"<venue>"`) via
the free keyless arXiv API and always lands on a free full text. Two gates:

- **Acceptance, not submission** — `"Submitted to NeurIPS"` is an unreviewed
  preprint wearing a venue's name and is filtered out. This is the peer-review
  signal raw arXiv `cs.CR` cannot provide.
- **On-thesis only** — broad ML/SE venues (`broad_venues` in `sources.yaml`)
  must additionally match a `security_terms` keyword, so venue acceptance alone
  can't drag the whole ML firehose into scope.

### Paper admission gate

A paper (arXiv/OpenReview/IACR preprint) enters the queue only with a quality signal,
checked deterministically by `scripts/paper_gate.py`: accepted at a registered venue,
listed on Hugging Face Daily Papers, or linked by a trusted curator (tl;dr sec, Simon
Willison, Project Zero). tl;dr sec's links come from its issue pages:
`ingest_curator_links.py` runs first in `run_scan.sh` and records the arXiv ids they
link to in `data/_curator_arxiv.json` (gitignored), which `aggregate.py` adds to the
gate's curator signal. An id vouches only while its issue is inside the same
`curator_links.lookback_days` window (14 days). The raw arXiv cs.AI/cs.LG feeds were removed; cs.CR stays but
only yields papers that pass the gate. If a signal source is unreachable the gate fails
closed (papers dropped, never admitted).

Black Hat and DEF CON are **not** covered — they aren't on arXiv and still need
an archive scraper. `research_index` sources (Anthropic) are registered but
likewise unharvested.

## Research streams (data/streams.yaml)

A stream is a reading list for one engineering question that cuts across the
taxonomy. The first is **Harness Engineering**: cost efficiency, work efficiency,
speed and latency, reliability, context and memory, tools and interfaces,
orchestration, evaluating harnesses, and harness design. A stream adds no pool and
no analysis: a finding keeps its one `domain`, and `scripts/streams.py` decides
which sub-category it falls in (first match wins: a `domains` rule always matches,
a `from` rule needs one of its `keywords` as whole words in the finding's text).

`scripts/generate_stream.py` (a renderer, run after `generate_review` in
`run_scan.sh` and `update.yml`) writes `docs/streams/<id>.md` and
`docs/streams/<id>.json`. The JSON is a JSON Feed 1.1 document served at
`<site>/streams/<id>.json`, so a harness can poll it: each item's `_stream`
extension carries `subcategory`, `tier`, `domain`, `takeaway`, `action` and
`related_claims`, and the top level carries the standing claims. A stream reads
the pools and the archive for `library_days` (120), past the site's 31-day
pruning. Tier `vetted` is the curated bar judged as if fresh; tier `watch` is a
finding held only on score (novelty or composite) with relevance at least
`watch_min_relevance`, whose quotes were checked and grounded (grounding 1.0)
and whose source clears `min_credibility`. Refuted, ungrounded, unchecked,
domain-held and readability-held findings never enter. The cost and work efficiency domains are sub-categories of
Harness Engineering; the Efficiency section of the Briefing still reads them
directly.

To add a sub-category, edit `data/streams.yaml` (an unknown domain ID fails the
load), run `python scripts/generate_stream.py` and `pytest tests/test_streams.py`.

**Standing resources (`data/resources.json`).** A curated list of references that never age
out (a leaderboard, a tool, a dataset, a dictionary), unlike a finding (31 days in the pools,
120 in a stream). Each row has `id`, `title`, `url` (https), `kind`, `stream`, `summary`,
`method` (how it measures), `caveats`, `maintainer`, `added`, `checked` (the date its facts were
read) and `sources` (the primary pages the facts come from); `streams.validate_resources` holds
the rules (`python scripts/streams.py check`, run in CI). It shows as "Standing resources" at the
top of the site's Harness section, at the top of `docs/streams/<id>.md` and in the JSON Feed as
`_stream.resources`. **Only a reviewed PR may write it**: it is in `merge_guard.DENIED_FILES`
(a scan PR that touches it, even to delete it, never auto-merges), `Edit(data/resources.json)`
is denied in the scan and weekly-research sessions (`scan_containment.sh`), and
`eval_integrity.resources_problems` refuses a page whose `resources` differ from the file, so a
scan PR cannot smuggle a row in through `docs/index.html`. **Not checked by the gate:** the
`docs/streams/<id>.md` and `<id>.json` copies (a scan PR may rewrite them, as it already can
for the rest of those files); a follow-up check of `_stream.resources` against
`streams.resource_rows(id)` is the fix. Add a row only after reading the resource's own pages,
and put the caveats in it.

### Harness watch (between scans, no model, no spend)

`scripts/harness_watch.py` runs from `.github/workflows/harness-watch.yml` every 3 hours and
opens one `harness-radar` issue per new harness-engineering item (key = hash of the URL, so a
post never opens two). Four sources, all in `config.yaml limits.harness_watch_*`: the
registered feeds in `harness_watch_sources` (a hand-picked allowlist, no source-rank floor:
rank decays with hit rate and would mute them); Hacker News stories of the last 3 days with
`harness_watch_hn_min_points` points whose own title names every word of a
`harness_watch_hn_terms` term and that link out; and repos created in the last
`harness_watch_repo_days` days by a `harness_watch_orgs` organization with
`harness_watch_repo_min_stars` stars, not forks, naming a `harness_watch_repo_terms` word
(`openai/mcpfs` came this way: no feed carried it). The HN and repo candidates are tagged
`radar` by the module's own fetchers only (`main` strips the key from feed copies), and a
repo link is built from the validated org login and name. The fourth is new Hugging Face
Spaces from the keyless Hub API (`https://huggingface.co/api/spaces`, newest first, one search per
`harness_watch_space_terms` phrase and one listing per org; the blog feed is the only Hugging Face
feed, and `harness-hub/harness-leaderboard` was found by hand). A Space is kept when it was created
in the last `harness_watch_space_days` days, is not private, gated or disabled, and its id, card title
or short description names a term with `harness_watch_space_min_likes` likes, or it is by a
`harness_watch_space_orgs` org (any new Space) or a `harness_watch_space_lab_orgs` org (it must
name a term; no likes needed); its link is built from the validated `author/name` id, never a
response URL field, and it is tagged `radar` like the others. Scans do not read Spaces, so its
issue says to add a good one by hand (`/add-resource` or `data/resources.json`); a standing
resource counts as held and never alerts. At most `harness_watch_space_max` (1) a run, since five
likes are cheap to get and the daily cap is shared. Caps: `harness_watch_max` a run,
`harness_watch_daily_max` in 24 hours. To add a source, put its feed's registry id in the
list (a new medium-tier feed sinks below the rank floor otherwise), or an org login.
Tests fake `gh` from what it prints (raw `@json` lines, not quoted ones: 2026-12-08 hotfix).

### Every watch issue gets an outcome (Rohan, 2026-12-28)

The two watches opened issues and nothing read or closed them: 38 were open, the oldest from
2026-11-20, and 23 of those were already on the site. Now code settles each one:

- **The scan reads them.** `run_scan.sh pre` calls `harness_watch.py --stage` after the
  ingestors: each open `harness-radar` issue's link becomes a candidate tagged `watch_issue`
  (or tags the copy an ingestor already staged), and `select_batch.watch_lane` gives the
  oldest `batch_watch_max` (3) their own slots after the lab lane, never the slots
  `batch_class_min` guarantees. A dated post older than the scan window is not staged (the scan
  could not read it); a repo or Space is, for 14 days. After the batch cut it calls
  `hot_watch.py --stage`, which adds each open `hot-incident` issue nobody has written up to
  `data/_scan_hot.json` as flag `issue-<n>`, so the session's hot step (6b) can write it. A
  backfill skips both, and a GitHub failure never fails the scan.
- **The watches close them.** Every `--alert` run (harness every 3 hours, hot hourly) first
  closes what is settled, with the reason as a comment: *completed* when the pools, archive or
  story ledger hold the link (the comment says when it is held in REVIEW.md), or when
  `data/hot_incidents.json` covers the incident (a shared CVE, source page or name); *not
  planned* after `limits.watch_issue_days` (6) when no scan kept it. A "Missed lab post" never
  closes by age, only when the pipeline holds it. A shared source page settles a hot issue only
  when the two sides do not name different CVEs. At most 30 closes a run.
  `--resolve --dry-run --repo owner/name` lists what would close.
- **Only the Actions bot's issues.** The repo is public, so `hot_watch.bot_issues` checks the
  author as well as the label: a person's issue is never read, staged or closed by this.
- **Bot PRs close themselves too** (`scripts/close_bot_pr.sh`). `update.yml` closes the
  render-refresh PR when main has no drift left, and `source-scout.yml` opens its PR only when
  a publisher is proposed and closes it when none is. #157 stayed open for two months because
  `trends.py` ran after `generate_html.py`, so every scan published the previous day's trends
  and the refresh came back daily: **run `trends` before `generate_html`** in every renderer
  list (a test holds the three lists to it). The share image `docs/og.png` is drawn by the scan
  (after the renderers, advisory: it can never fail a paid run), not by `update.yml`: with #157
  unmerged the public card said October 23 until December 28. A rebuilt scan PR carries main's
  card until the next scan. The refresh PR still opens when something is merged after midnight
  UTC (the date stamps differ) or a merge changes what a page draws; the run after the next scan
  finds no drift and closes it.
- Not covered: nothing accepts a scout proposal on its own. Registering a source also makes its
  host acceptable as claim evidence, so that stays a reviewed `add_source.py` PR.

## Daily automation (unattended scan -> PR)

One entrypoint, two runners (the Mac's is the one in use; the cloud routine is paused). Both run the `/daily-scan` skill
(`.claude/skills/daily-scan/SKILL.md`), which wraps `scripts/run_scan.sh`:
`pre` (budget guard, then every ingestor, then the batch cut) → LLM analysis →
`post` (story cap, render, spend record, PR on `claude/scan-<date>-<runner>`). A
failed run opens or comments on the `scan-failure` issue (`scripts/scan_alert.sh`), and
the next scan that opens its PR comments on it and closes it (`scripts/scan_recovered.sh`),
so "open" means "failing now". The guard also skips a day whose scan PR is already open
or merged for the runner: the `done` ledger row is written after the PR opens, and when
that write failed the next tick ran a paid catch-up that force-pushed over the open PR.

- **Batch:** the session's budget is sized for `limits.max_stories_per_run` stories,
  so `scripts/select_batch.py` leaves only `max_stories_per_run + batch_margin`
  candidates in `data/candidates.json`. Prefilter drops stay out; slots are dealt
  round-robin across ingestor classes (KEV, HN, GHSA, RSS, ...) by newness + source
  credibility, with a small `batch_routed_bonus` and at most `batch_per_source`
  slots per source (`batch_class_slots` lets plain RSS deal 2 a round). First,
  a big-story lane (`scripts/newsworthy.py`) of up to `batch_story_max` slots
  takes stories that 2+ independent publishers staged this run with a severity or
  AI-incident marker (rce, critical, exploited, compromise, agent hijack, ...).
  Publishers are registrable domains (all GitHub ingestors are one, HN another,
  neither counts as independent), and one copy must come from a source ranked
  `batch_story_min_rank` or more. A copy naming only other CVEs never joins a
  story. Each story gets one slot, tagged `batch_priority: story`; its other copies
  wait in the backlog (`batch_same_story_as`), and stories the ledger already
  holds never qualify. Markers and corroboration also add `batch_marker_bonus`
  and `batch_corroboration_bonus` to the deal's score. A story that clears the
  hot bar (`scripts/hot_incidents.py`: critical, 3+ independent outlets, and at
  least two of exploited/KEV, 4+ outlets, very common software from config
  `hot_incidents.ubiquitous` named in a headline) is dealt first and takes one of up to
  `batch_hot_max` slots on top of `batch_story_max`, tagged `batch_hot`; the
  session writes its summary into `data/hot_incidents.json` (skill step 6b). Each flag
  in `data/_scan_hot.json` lists `read` pages (its own URL and covering copies, https,
  at most 6); `fetch_raw.py --snapshot` adds exactly those to the scan lock's URL list
  as `hot-<flag>-<n>`, so the session can read the 3+ outlets `add` requires (before
  2026-12-02 it could not, and no hot incident was written from 2026-11-20).
  Routine advisories never qualify. Then
  a must-not-miss lane of up to `batch_priority_max` slots takes new CISA KEV
  entries and the GHSA advisories the keep rule below allows, tagged
  `batch_priority`; the session analyzes those first. Then a standards lane of up to
  `batch_std_max` slots (at most `batch_std_per_source` per feed) takes recent releases from
  OWASP GenAI, NIST, CoSAI, the MCP spec and NAIC, tagged `batch_priority: standard`: an
  article on a `batch_std_hosts` host that names a `batch_std_terms` word, or any post
  from a `batch_std_sources` feed (the MCP spec's releases). A new standard carries no
  severity marker, so OWASP's Agent Control Standard sank below the cut. NIST hosts need an
  AI or cyber term and a publication term (`batch_std_strict_hosts`), since NIST also posts
  time standards and lab news. A standards post the prefilter dropped only as a catch-all
  without a marker is let back in like a lab post. Then a lab lane of up to
  `batch_lab_max` slots (at most `batch_lab_per_source` per feed) takes recent posts
  from the major AI labs (`batch_lab_hosts`: OpenAI, Anthropic, Google/DeepMind,
  Meta, Microsoft, ...) that name one of `batch_lab_terms` (security and safety
  words), tagged `batch_priority: lab`. Lab posts carry no severity marker, so they
  used to sink below the cut. A relevant lab post the prefilter dropped only as a
  catch-all without a marker is let back in; excluded-term and duplicate drops stand.
  Anthropic and OpenAI research leads this lane under its own rules (see Priority labs), then
  the other frontier labs. Then an efficiency lane of up to
  `batch_eff_max` slots (at most `batch_eff_per_source` per feed) takes recent candidates whose
  title or excerpt name one of `batch_eff_terms` (token usage, prompt caching, subagents,
  parallel agents, harness, coding agent, claude code, agent sdk, ...; 6 slots, 2 per feed since
  2026-12-07), tagged `batch_priority: efficiency`. A leftover from a lab host, or from an independent (not GitHub or HN) source at the story floor
  (`batch_story_min_rank`), gets a news brief with reason `efficiency` (`select_batch.eff_relevant`). The
  site's Harness section (Briefing 5, Learn 15; `generate_html.harness_rows`) lists the Harness
  Engineering stream's last 30 days, vetted and grounded "worth a look" rows alike; the gate
  (`eval_integrity.harness_problems`) ties each row to its pool entry and its stream tier. It
  runs after the must-not-miss, standards and lab lanes and never takes a candidate they took. These
  practitioner posts (the `air.cost-efficiency` and `air.work-efficiency` domains) carry no
  severity marker, so they used to sink below the cut. Next, `batch_class_min`
  guarantees named classes a floor: `curator: 1` puts one tl;dr sec curator link
  in every batch (two at most, by the per-source cap). Reddit links (`reddit:<sub>`
  source ids) are their own class in the round-robin, with no floor: the lane stages
  at most `reddit.max_per_run` (6), and `batch_per_source` caps each sub. The rest go to
  `data/_scan_backlog.json` for diagnosis
  (Edit- and Read-denied to the Mac session; a convention only in the cloud);
  tomorrow's ingest re-stages any that are still fresh.
- **GitHub advisories (Rohan, 2026-10-28):** an advisory is not a story until it
  blows up on the internet, so `select_batch.ghsa_keep_reason` drops every GHSA
  candidate before it can take a deal, lane or news slot unless it is AI-related
  (the prefilter routed it to an `ais.*` domain, or a package is in
  `ghsa.ai_packages` in `config.yaml`) or it is CRITICAL in a package in
  `ghsa.well_known_packages` (litellm, django, pillow, ...). The head of a
  big-story group with 2+ independent publishers still gets in through the story
  lane. Dropped advisories wait in the backlog as `ghsa:not-kept`. Existing
  pool entries follow the same rule; the rest moved to `data/archive.json`.
- **News tier:** the batch above is the DEEP tier (full analysis, at most
  `max_stories_per_run`). Every leftover candidate that is relevant news (the head
  of a big-story group the lane had no slot for, a KEV or a kept GHSA the
  must-not-miss lane had no slot for, or a severity / AI-incident marker from a
  non-GitHub/HN source ranked `batch_story_min_rank`+, or a lab-lane post the lane
  had no slot for, a standards-lane post the lane had no slot for (`standard`), published in the last
  `batch_story_days`, not deny-listed, not a story the ledger holds) joins
  `data/candidates.json` tagged `batch_tier: "news"`, at most `max_news_per_run`
  and `batch_news_per_source` per source. Each gets a short news brief
  (research-scan step 3c: title, one-sentence takeaway, 1-2 sentence summary,
  domain, primary URL, ONE verbatim excerpt). `select_batch.py` records the tiers
  in the code-owned `data/_scan_tiers.json`; `merge_analysis.py` accepts a brief
  only for a news-tier candidate named there, stamps `news_brief`, attaches the
  story group's other copies as covering sources, and grounds the excerpt: a brief
  publishes (news lane only, never as a vetted finding) only when its quote is
  confirmed against the fetched text; unverifiable or ungrounded briefs wait in
  REVIEW.md. `post` caps briefs at `max_news_per_run` apart from the story cap.
  A brief's citation and source text come from the tier record and the run's own
  fetch (a brief whose `source_url` isn't its candidate's is rejected). Retention:
  a held or ungrounded brief ages out at `max_age_days` like a finding; a grounded
  one is kept like news for `brief_news_days` (60), then moves to the archive (still
  on the Archive tab). The Mac session's cap prices briefs at the pessimistic
  `budget.session_news_ratio`, and a session stopped by `--max-budget-usd` or
  `--max-turns` still gets `post` on what it merged (ledger outcome `session-capped`).
- **No analysis = failed run:** `post` refuses a run where `merge_analysis.py`
  merged nothing (its code-owned `data/_merge_outcomes.json`) and applied no
  `same`/`update` verdict (`data/_story_outcomes.md`), raises `analysis-empty`,
  and opens no PR. The story count excludes entries rerank restored from main's
  archive. The Mac wrapper logs the session's final message, scrubbed, to
  `data/_scan.log` (grep `session result`), and retries once the same day when the
  failure was analysis-empty and cost under `budget.retry_max_usd`.

- **Mac (the runner, since 2026-10-25):** `scripts/install_launchd.sh [HOUR MINUTE]` installs a launchd job
  that runs `scripts/run_scan_local.sh` from its own clone in
  `~/.local/share/awesomesec-runner` (macOS won't let launchd jobs read
  `~/Desktop`), pulled to main before each run. The wrapper runs every guarding phase
  itself in its own worktree (`~/.local/share/awesomesec-worktree`, reset each run), and
  the model session only analyzes. It is idle on days a scan already finished;
  `--uninstall` removes it. The Mac must be awake at the scheduled time.
- **Self-healing (2026-11-07):** every failure is reported the day it happens, and the
  ones code can fix are fixed without an agent. The launchd job also ticks hourly; a
  tick acts only after the scheduled time and while the local date equals the UTC
  budget date (09:30 to 16:00 Pacific), and asks the guard silently before touching
  the worktree.
  A day whose local run never finished (killed, crashed, failed in post) gets **one
  catch-up run**, which reserves at most what `budget.catchup_monthly_usd` ($50 a
  month) has left, with its session capped at `session_cap_fraction` of that. The
  analysis-empty retry and backfill runs keep their own rules and stay out of the pool.
  A killed catch-up is charged to the pool the way the month charges it (a typical run,
  `dead_run_charge: typical`), not its whole reservation: at full ceilings the killed
  retries of 2026-11-17 emptied the $50 pool in one day. No catch-up follows an
  analysis-empty run that cost `retry_max_usd` or more: that cap means a dear empty run
  is not paid for twice. A scan killed mid-run (SIGTERM,
  SIGINT, SIGHUP) raises the `scan-failure` alert (`local-killed`), and
  `install_launchd.sh` refuses to reload the job while a scan runs (`FORCE=1` kills it).
  `.github/workflows/watchdog.yml` runs at 00:30 UTC on GitHub, so it reports even when
  the Mac is asleep: no daily `done` row for today (`no-finished-scan`) or a scan PR open
  past 8 hours (`stuck-pr-<n>`), each as a comment on the open `scan-failure` issue. It
  reads and alerts only. Auto-merge skips a PR that conflicts with main (#167). Fixes are
  deterministic code; anything code can't fix comes to Rohan as that issue.
- **Two scans a day (2026-12-08):** with `budget.daily_runs: 2` the Mac finishes a second
  daily scan ("slot 2") on the same UTC day, so the Briefing, Learn and Harness sections
  update twice. It needs the job installed with `SLOT2=HH:MM scripts/install_launchd.sh
  [HOUR MINUTE]`, which adds a second start and passes `SCAN_SLOT2_NOT_BEFORE` to the
  wrapper; without it no tick asks. From that time a tick whose first-scan guard says skip
  asks `SCAN_SLOT=2 run_scan.sh check`, and `budget.py check --slot 2` admits it only when
  slot 1 has a `done` row, slot 2 has none, slot 1's PR is merged (`claude/scan-<day>-local`
  or its `-rebuilt-<sha8>` copy; run_scan.sh asks GitHub, and an unreadable answer is "not
  merged"), and the local date is still the UTC budget day (16:00 Pacific ends it; the
  installer refuses a later `SLOT2`). A tick whose second scan is refused writes one
  `tick: second scan not started: <why>` line to the scan log and raises no alert, and the
  watchdog (any daily `done` row) never reports a day whose second scan did not run. Slot
  2's reservation carries `slot: 2`, so each slot
  keeps its own day rules: one cheap analysis-empty retry or one catch-up inside the shared
  `catchup_monthly_usd` pool, and slot 2's first run never draws the pool. It pushes
  `claude/scan-<the day it reserved>-local-2`, so a run that posts after the UTC day turns
  keeps its day. It skips the weekly digest, learn list and research pass. The monthly cap,
  the history gate (rows match the ledger by run id) and the watchdog are unchanged; the
  eval gate's `gate_runs` window now spans about half as many days. Not covered: a slot 1
  that changed nothing opens no PR, so slot 2 never runs that day; a slot 1 whose `done`
  append failed never unlocks slot 2; a quiet slot 2 with nothing new fails analysis-empty,
  alerts and takes the Opus retry like any empty run.
- Run location: scans run locally on the always-on Mac. The cloud routine was dropped after setup failed 10-22 through 10-25; don't route scans to it. (Rohan, 2026-10)
- **Cloud (paused 2026-10-25):** a Claude Code routine with prompt `/daily-scan`
  never got a working setup script (pip failed in the VM), so it is disabled and
  the Mac runs every scan. The code path stays: to bring it back, re-enable the
  routine with Custom network access (hosts from `python scripts/allowlist.py`
  plus the default package list) and setup script `pip install -r requirements.txt`.
- **Spend guard:** `scripts/budget.py` keeps a ledger on the `budget-ledger` branch.
  Routines draw subscription usage first and can't read their balance, so `pre`
  checks the month's spend against `budget.monthly_cap_usd`, then **reserves** the
  run's ceiling (story units, `max_stories_per_run` + `news_cost_ratio` ×
  `max_news_per_run`, × the worst per-unit cost of the last
  `calibration_runs` measured runs × `ceiling_headroom`, or
  `uncalibrated_run_usd` for a first local run) before any LLM work, so a failed
  run is still charged. Local runs replace the reservation with the measured
  `total_cost_usd`, recorded by the wrapper before `post` so the PR body and the
  history row show it; cloud runs are charged the ceiling. A local run that
  reserved, never wrote an `actual` or `done` row and was followed by a later run
  (killed mid-ingest: 11-06 and 11-11) is a dead run: with
  `budget.dead_run_charge: typical` it is charged the median of the last
  `calibration_runs` measured runs, never more than its ceiling and never zero
  (`budget.charged_runs`); `effective_runs`, which the history gate reads, stays raw. One finished scan per UTC
  day: a failed cloud run doesn't block the Mac fallback, but a runner never
  retries its own failed day unattended, except the Mac's one retry after a cheap
  analysis-empty failure (the retry's own reservation blocks any further one). The
  settings come from `origin/main`, and ledger rows are appended to a fresh copy of
  the remote branch, never read from the working tree the model shares. The cap
  is $400/month since 2026-10-23 (`null` makes every run skip).
- **Spend visibility:** every ledger write also rewrites `SPEND.md` on the
  `budget-ledger` branch (month total vs cap, one row per run, measured or
  reserved). Each scan PR body carries the month's total, and
  `scripts/run_scan.sh status` prints the report locally.
- **Containment:** the local `claude -p` session reads only inside the repo,
  edits only `data/`, runs only the named scripts, and fetches only a staged
  candidate's own URL (`scripts/fetch_raw.py`). Alerts carry no log text, and the
  PR body passes `scripts/scrub.py` (secret patterns + secret env values).
  The cloud routine can't be scoped per tool: routines have no permission-mode
  picker and run shell commands without approval (routines.md). Its limits are
  the environment's: Custom network allowlist, no connectors, a GitHub proxy
  scoped to this repo, no readable secrets in the VM, and PRs that still need a
  human merge (in auto-merge's `merge` mode, content-only PRs excepted; see below).
- **GitHub in cloud sessions:** `gh pr` / `gh issue` are GraphQL and get a 403 there;
  the scripts use `gh api` (REST) only.
- Requirement for every runner: headless Claude runs with
  `--permission-mode acceptEdits` + an explicit `--allowedTools` list, never
  `--dangerously-skip-permissions`. If a tool prompt stalls an unattended run,
  widen the allowlist rather than skipping permissions.
- The curation gate still holds weak/ungrounded findings in `REVIEW.md`; only
  genuinely novel, grounded, verified items land in the curated view.
- **The curation bar is re-judged, not frozen at merge.** `merge_analysis.py` sets
  `needs_review` once; `rerank.py` (`release_bar_holds`, `still_held`) now re-judges every
  held entry under the current `curation:` settings and releases it only when every
  reason merge would hold it is clear (confidence, novelty and relevance bar, scored, not
  a news brief, not Reddit-only, no domain, readability or citation hold, publishable
  grounding, credibility, not refuted). It never adds a hold, so tuning
  `curation.min_novelty` or `min_relevance` is retroactive. 2026-11-14: `min_novelty`
  60 -> 55 and `min_relevance` 55 -> 60, chosen on the golden answers (every keep
  survives, no drop is admitted) after 147 grounded, actionable findings sat held in 14
  days with none reaching 60. Check it against `eval_golden.py` whenever the key grows.
  Loosening is retroactive; tightening is not (rerank never adds a hold). A bare
  `needs_review: true` set by hand with no `*_hold` marker is released on the next rerank
  once none of those reasons applies: to keep an entry held, give it a marker field, not
  just the flag.
- After the novelty gate, a **separate editorial pass** (the `editorial-review`
  skill + `promote_editorial.py`) reads the held `REVIEW.md` queue and promotes
  the trending/newsworthy/teachable ones into a "Trending & In the News" section.
  It never overrides the novelty reviewer and never surfaces an ungrounded or
  verifier-refuted item — `promote_editorial.py` re-checks eligibility. Its
  staging file `data/editorial_out.json` is gitignored like `analysis_out.json`.
  **Promotions are sticky:** a run only adds them. One leaves only by an explicit
  demotion with a reason (`{"id", "demote": true, "reason"}`) or when its
  integrity fails (refuted or ungrounded). Every promotion and removal goes into
  the code-owned `data/_editorial_outcomes.md`, which `post` puts in the PR body.
  `verified: false` means either a factual refutation or a scoring disagreement, so the
  verifier step also sets `verify_reason` (`factual` or `scoring`). Editorial eligibility
  is unchanged: any `verified: false` stays out. Focus news (below) keeps a
  `verified: false` entry only when `verify_reason` is `scoring`, and never an
  ungrounded one. OWASP ACS carries `scoring`.

### Backfill (issue #52): a past window, same pipeline

A backfill chunk is a local scan with `SCAN_BACKFILL_FROM`/`SCAN_BACKFILL_TO` set:
same lockdown, skill, story ledger, evals and PR gate; only ingest changes. Each
ingestor pulls items published inside the window where its source can say so
(`common.ingest_window`): KEV by `dateAdded`, GHSA by the REST `published` filter (the
newest `per_run` of each day plus the window's critical ones), arXiv venues by
`submittedDate`, HN by `created_at_i` on both sides, HF Daily Papers for each window
day, tl;dr sec issues whose own publish date is in the window, RSS items the feed
still carries, sitemap pages whose own date is in the window, GitHub repos *created*
in it. Staging and batch newness judge freshness at the window's end
(`common.freshness_now`), so nothing is stale on arrival. Rerank keeps scoring on the
wall clock (the live ranking is untouched) and, in a backfill, does not prune the
entries this run merged (`rerank.kept_for`: not on origin/main). The next normal
rerank archives backfilled findings past `max_age_days`, still vetted, and keeps
news, as for any old story.

- **Guard:** `budget.py check_backfill` replaces the day rules. A chunk must sit
  inside the campaign `config.yaml backfill:` approves on main, span at most
  `max_chunk_days`, not overlap a finished chunk, and fit `max_runs` (every started
  run counts) and `max_usd` (charged so far plus this run's ceiling), then the month's
  cap. Local runner only, no same-day retry. Its ledger rows carry `backfill:
  "FROM..TO"`, so they never finish or try the day: the daily cloud/Mac run is
  unaffected. The PR goes on `claude/scan-<date>-backfill-<FROM>-<TO>`.
- **Run it:** `scripts/backfill.sh start 2026-09-09 2026-10-18 8` (after
  `install_launchd.sh` made the runner clone). It pulls the clone to main, prints the
  chunks and the guard's verdict for the first, and boots a one-shot launchd job
  (`com.rcha0s.awesomesecurity.backfill`: RunAtLoad, no schedule, no KeepAlive, plist
  outside `~/Library/LaunchAgents`). The job runs each chunk once, in its own worktree
  (`~/.local/share/awesomesec-backfill-worktree`), and waits up to 48h for that
  chunk's PR to be merged or closed before the next, so chunks dedupe against each
  other and never conflict. A guard skip passes to the next chunk; a failure stops it.
- **Watch / stop:** `scripts/backfill.sh status` (job state, the last `[backfill]`
  lines of `<runner>/data/_scan.log`, SPEND.md with the campaign total);
  `scripts/backfill.sh stop` unloads the job. Starting again resumes: finished
  chunks are refused by the guard.

### Auto-merge (Phase 4): content merges itself, the pipeline never does

`.github/workflows/automerge.yml` runs every 30 minutes (and on manual dispatch
from main) with main's code and main's config only. It looks at every open PR
on a `claude/scan-*` branch.

- **What can auto-merge:** a PR whose every changed path, including both sides
  of a rename and every deletion, is content: `data/`, `docs/`, the topic trees
  (`ai-security/`, `product-security/`, `ai-research/`, `claims/`) or the
  generated `README.md`, `NEWSLETTER.md`, `TRENDS.md`, `REVIEW.md`. Inside those
  directories only `.json`, `.md` and `.png` regular files count, plus exactly
  `docs/index.html`, `docs/feed.xml` (the Atom feed) and `docs/.nojekyll`: no
  other HTML or XML, because HTML runs script on the site's origin and XML
  can carry XSLT processing instructions or the xhtml namespace, which do too.
- **It must also pass `scripts/merge_gate.py`**, run inside the workflow on main
  merged with the PR head: pytest, the claim ledger, the analysis eval, any eval
  listed under `automerge.evals`, and these content checks
  (`scripts/content_checks.py`):
  - every `url` / `*_url` field in `data/*.json` is an `http(s)://` URL;
  - (both files are compared as raw bytes, so a CRLF or CR copy fails)
  - `docs/feed.xml` is byte-equal to main's `generate_html.render_feed()` applied
    to the payload and stamp the PR's `docs/index.html` carries, so the feed is
    main's code plus the page's data and nothing hand-written. A PR that deletes
    it is refused while main has one;
  - `docs/index.html` is byte-equal to main's `generate_html.render()` applied to
    the payload and stamp the page carries, so the page is main's template plus
    data, never hand-written HTML. The payload itself is still PR-shaped, so
    the template treats every payload value as hostile: text through
    `esc()`/`txt()`, links through `safeUrl()`, numbers through `num()`, and
    `generate_html` coerces trend numbers, dropping rows that fail;
  - every claim on main still exists, and **a scan PR may add new claims and
    append evidence to existing ones (bumping `last_reviewed`), nothing more.**
    Any other change to an existing claim, live or retired (status,
    statement, title, guidance, supersession fields, confidence, scope, a
    rewritten evidence item), is refused with "claim change needs human
    review": the PR stays open for a human to merge. Superseding a claim is
    therefore always a human merge. A new claim is durable "do this now"
    advice written by the session after it read pages anyone can publish, so
    every one of its evidence URLs must match a strict http(s) pattern (no
    userinfo, backslash, whitespace or trailing dot, so the gate and a browser
    read the same host) on the host of an active `rss`, `research_index`,
    `newsletter` or `conference` feed on main's source registry, and none of
    its rendered text (title, statement, guidance, scope, basis, evidence
    titles and notes, tags) may carry a URL, a bare domain, an install
    command, an interpreter flag or a pipe to a shell
    (`content_checks.new_claim_problems`, `registered_hosts`). Hosts anyone
    can publish on or that redirect (github.com, x.com, youtube.com,
    medium.com, arxiv.org, huggingface.co, feedburner, socket.dev, ...;
    `OPEN_HOSTS`) never count. The gate checks the URL, not where it lands,
    so a redirect on an approved host is still open. Nothing the session
    writes is consulted: not `source_id` (the analyzer carries it in its own
    output), not `verified`, not the pool rows. A failing claim gets the same
    "needs human review" refusal. Replayed over the 11 scans of 2026-10-28 to
    11-12, this sends 3 scans (5 of 9 new claims, mostly arXiv and GitHub
    citations) to a human. It raises the bar and ties a claim to a reviewed
    host; it does not tie the claim's text to its evidence, so an injected
    page can still ask the session to cite a real registered post beside
    advice of its own, which only a human read catches. Evidence appended to
    an existing claim is not checked this way;
  - every entry promoted on main (pools + archive) stays promoted, in every
    copy, unless main's copy had already failed integrity (refuted or
    ungrounded). `verified` and `grounding_score` are session-writable, so
    integrity that fails inside the PR doesn't count. Any other removal (an
    explicit demotion, an in-PR integrity flip, a vanished entry) is refused
    with "editorial demotion needs human review";
  - `data/hot_incidents.json` holds only valid rows (`hot_incidents.validate`: the
    bar, sources, dates, no duplicate id), is a list of objects under `incidents`, and
    cannot be deleted while main has it (`merge_gate.hot_incident_check`). It checks
    shape and the bar, not the rows against main's;
  - a hung `gh` or `git` call in the workflow fails after `GH_TIMEOUT` (120 s) or
    `GIT_TIMEOUT` (300 s) as a transient error: a merge call that errors that way is
    checked against the PR's real state, and the keeper retries it once on the same main.
- **What never auto-merges, whatever the branch name or author:** anything
  else. That covers `scripts/`, `.github/`, `.claude/`, `tests/`, `evals/`,
  `config.yaml`, `requirements*.txt`, `*.toml`, `*.cfg`, `ISA.md`, `AGENTS.md`,
  `CLAUDE.md`, any dotfile, the source registry (`data/sources.json`,
  `data/source_proposals.json`: what scans fetch changes only through reviewed
  add-source PRs), the curated standing resources list (`data/resources.json`),
  the pipeline tuning under `data/` (`cluster_keywords.yaml`,
  `interests.yaml`, `source_blocklist.json`, any `.yaml`), staging files
  (`data/_*`, `candidates.json`, `analysis_out.json`, `editorial_out.json`),
  symlinks, submodules, executables and type changes. So does a PR from a fork,
  one not based on main, a draft, one labelled `automerge:hold`, and one whose
  head moved after it was tested: the merge call pins `sha=<tested head>`.
- **Source stats:** scans used to rewrite `data/sources.json` with hit-rate
  counts. Those now go to `data/source_stats.json` (allowed), which
  `sources_registry.load_sources()` lays over the registry, recomputing rank.
- **The boundary** is `scripts/merge_guard.py`, a pure module with exhaustive
  tests (`tests/test_merge_guard.py`). When it was built, a hand-run mutation
  pass (each rule loosened in turn) was killed by those tests; that pass is not
  in CI. Widening the allowlist is a security change: review it as one.
- **Shadow mode:** `automerge.mode` in `config.yaml` shipped as `shadow` and is `merge` since 2026-10-31. In shadow the
  workflow evaluates every scan PR and reports its verdict in the job summary and
  one PR comment per head and verdict ("would merge", "refused" + reasons), and
  merges nothing. Anything other than exactly `merge` reads as shadow.
- **Merge mode needs owner-side settings the workflow cannot provide:** branch
  protection that restricts pushes to main to the owner only, `enforce_admins`
  on, a merge credential scoped to a main-only Environment, and scan identities
  (cloud routine, Mac runner) that can neither push workflow files nor merge.
  Without them a hijacked scan can go around this gate entirely. See ISA.md.
- **Flipping it:** set `automerge.mode: merge` in a normal reviewed PR to main,
  after the settings above are in place. That's Rohan's decision, recorded in
  ISA.md, once ISC-26's eval gate holds. To stop it again, set it back to
  `shadow`, or label one PR `automerge:hold`.
- **Phase 3 hook:** add an eval under `automerge.evals` in `config.yaml`. A
  listed script that doesn't exist yet is skipped until `required: true`; from
  then on a missing script fails the gate.
- In `merge` mode it also clears what main's protection needs: a branch that is
  behind main gets `update-branch` (the new head is judged on the next run), and
  a judged head missing the `pytest` check gets `tests.yml` dispatched, only
  after re-confirming the head hasn't moved. After merging it dispatches
  `update.yml` and requests a Pages build, because merges made with
  `GITHUB_TOKEN` start neither on their own.
- **A scan PR that conflicts with main is rebuilt by code (2026-11-07).** Two scan
  PRs from different days both rewrite every generated file, so the later one
  conflicts once the first merges (#165). In `merge` mode with
  `automerge.rebuild_conflicts: true`, `select` hands the oldest such guard-passing
  PR to the read-only `rebuild` job, which merges main into its head and resolves it
  with `scripts/rebuild_pr.py`. Every `data/*.json` the PR changed is merged three
  ways, record by record:
  - the PR's new records are added;
  - a field both sides changed keeps main's value;
  - `source_stats.json` counts add;
  - a record one side deleted and the other changed is kept as changed;
  - a PR entry for a source_url main also added is dropped.

  Then the claim ledger is re-validated and main's renderers redraw the site (no
  rerank). An unresolved path or a conflict marker refuses the rebuild. The result is
  one commit whose only parent is main. It leaves as a git bundle for the `publish`
  job, which re-checks it with the guard's path rules, pushes it to a new
  `claude/scan-<...>-rebuilt-<main>` branch, opens it as a replacement PR, and closes
  the old PR (its branch is kept). The next run judges the new PR like any other.
  A failed rebuild is recorded on the PR; `select` then rebuilds the next
  conflicting PR, and retries this one once main moves.
- **A head whose tests already failed is skipped until it changes.** A held claim
  change fails `merge_gate.py` the same way every run, and testing it first would
  starve every newer scan PR. `select` skips a head this workflow has already
  refused with "in-workflow tests or integrity checks failed" and tests the next.
  Guard refusals (`automerge:hold`, draft) never skip: lifting the hold is enough.
  A skipped head gets a new head when main moves (it conflicts and is rebuilt); the
  watchdog reports it as stuck after 8 hours.
- **Which step failed decides what happens.** The test job reports the outcome of its two
  PR-specific steps (merge the head into main; the merge gate). A failed gate or merge
  records the refusal, with a link to the job log, and `select` skips that head. A gate
  that was cancelled (the job's 30-minute timeout) is the head's too: a head that hangs the
  gate must not be re-run for ever. A failure anywhere else (checkout, setup-python, the
  fetch of the PR head, pip) is the runner's: it records nothing, so the head is tested
  again next run instead of being skipped for good on one network blip. Empty outcomes
  fail closed to the old reading (the head failed); whether GitHub fills job outputs on a
  failed job was not checked live.
- **A merge GitHub refuses stops the retries until main moves.** A guard-passing, tested
  head whose merge or unblock call GitHub refused with a 4xx (`merge FAILED`,
  `unblock request FAILED`; a 5xx, rate limit or network error is retried and recorded
  nowhere) is
  commented with "merge or unblock refused on main <sha>"; `select` skips it while main is
  that commit, like a failed rebuild, and tries it again after the next merge. Before, the
  oldest such PR was re-picked every 30 minutes and no newer one was ever tested. A head
  waiting on a dispatched `pytest` check is not skipped: that check turning green is what
  merges it.

### Scan keeper (Rohan, 2026-12-06): the loop that unsticks a scan PR

Six watchdog issues in a week (#231, #232, #236-#238, #249) were each closed by hand after a
scan PR sat open. `.claude/skills/scan-keeper/SKILL.md` is one tick of a loop (run it with
`/loop`, once the day's scan PR exists) and `scripts/scan_keeper.py` holds every rule, tested
in `tests/test_scan_keeper.py`. It reuses `automerge.py`'s own guard, gate comments and
merge call, and decides one action per open scan PR: **wait**, **reopen**, **merge**,
**fix**, **report**.

- **The real stall is a missing `pull_request` test run, so reopen is the main action.**
  Main's protection needs the `pytest` check, and a run started by `workflow_dispatch` (what
  automerge uses to unblock a head) does not satisfy it, so GitHub refuses the merge of a
  head the gate passed (`merge FAILED`). Closing and reopening the PR as its owner fires a
  `pull_request` run (#170, #229). The keeper counts only `pull_request`-triggered runs of
  `tests.yml` that actually started the `pytest` job: the bot's run on a PR it opened ends
  `failure` with no jobs at all (#170, #229), which is a missing run, not a test failure. A
  head without a real run is reopened, once per head, with the rules re-checked; the close
  and the reopen are retried, and a PR that stays closed is reported loudly (`LEFT CLOSED`).
  After that run is green, a head the gate
  passed is merged.
- **It never merges a head the gate refused.** Pytest green is not the gate: the gate holds
  the checks that exist to force a human look (claim changes, editorial demotions,
  readability holds, history). Merge happens only for a head the gate *passed* and GitHub
  then refused to merge on the current main (the gate's own comment must name this main),
  pinned to that head and re-checked first, while `automerge.mode` is `merge` and the
  checkout is `origin/main` with `scripts/` and `config.yaml` unmodified (the kill switch:
  `shadow` or `automerge:hold` stops it). The attempt is recorded against that main, so a
  merge GitHub refuses again is reported on the next plan instead of retried every tick. A gate
  refusal is reported, never overridden. Each gate comment is judged on its own: one that
  only says the gate could not evaluate (an API blip) is not a verdict and never hides a
  real refusal on the same head. Residual: the gate's comments are trusted by author and
  marker, so a workflow on a same-repo branch could post a forged one; that needs push
  access to a workflow file, and a required status posted by the gate is the structural fix. After a merge, `live-check`: the Pages build of
  the merge commit succeeded, the page, `hot-incidents.md` and `feed.xml` return 200, the
  page's `generated` stamp equals the scan's date, and `hot-incidents.md` has an incident or
  the empty notice.
- **Fix** is the one model step: a contained subagent in a worktree off main with no `gh`,
  push or merge, then the owner session opens the PR (Opus review if it touches the merge
  boundary). One fix per head (`fix-opened`). The keeper never merges its own fix and never
  pushes to main. The scan PR, its comments, the data it changes and the CI log are
  untrusted data (the SKILL says so): a steered session is the realistic threat, and the
  restriction on the subagent is a convention, not a sandbox. A structural follow-up is a
  required commit status posted by the gate, so branch protection blocks a refused head
  even for the owner.
- **Brakes:** 3 fix attempts a day; STOP (`scan_keeper.py round` exits 3) after two rounds
  with nothing left to do (no open scan PR, or each already a report), which prints every
  PR still open for Rohan; a wait of 8 hours becomes a report; anything that is not a plain
  scan PR is reported and left alone.
- **State** is `~/.local/share/awesomesec-runner/keeper/` (`keeper.json`, `STATE.md`),
  outside the repo because a daily write to main would itself need a PR. STATE.md is one
  line per action: after a week it says which failure keeps sticking scans.
- **Why scan PRs stuck from 2026-12-02** (found while building this): the gate refused
  every one with `history: the new row's integrity disagrees with the merged tree`. The Mac
  re-grounded an old entry against a page a scan had re-fetched and recorded a failed
  integrity row; CI has no raw text and recomputed a pass. Fixed in
  `eval_integrity.raw_postdates_entry` (#251).
- The `/loop` version runs only while the session and the Mac are alive. **The durable version
  (2026-12-08) is `scan_keeper.py tick`, run every 10 minutes by a launchd job
  (`scripts/install_launchd.sh --keeper`; `--uninstall-keeper` removes it), no model.** Why:
  GitHub throttles automerge.yml's `*/30` cron to a run every 8 to 10 hours (14 runs from 12-03
  to 12-08), so a scan PR waited 4 to 15 hours for a judge, a rebuild or an unblock and the
  second daily scan had no merged first scan to follow. A tick does what the loop does for
  `reopen` and `merge` (same rules, same pins) and, when a PR is waiting on automerge (conflicts,
  behind main, green and unjudged), starts `automerge.yml` on main with `workflow_dispatch`: at
  most 60 a day, never while a run is queued or going, not within 8 minutes of the last run. It
  reports (once per head and reason) what only a person or a model can do: a gate refusal, a
  failing test (a tick never fixes and never spends a fix attempt), a PR that waited 8 hours.
  It runs from its own clone (`~/.local/share/awesomesec-keeper-clone`, reset to origin/main
  each tick), never the runner's, so a reset cannot change scripts a running scan's shell is
  reading. Its lines are `[keeper]` in the runner's `data/_scan.log` and in `keeper/STATE.md`.
  The live check after a merge accepts a page stamp newer than the scan's date (a later scan
  may have merged first) and refuses an older one. Switch it off with `--uninstall-keeper`,
  `automerge.mode: shadow`, or `automerge:hold`.

## Evals (Phase 3: the reviewer nobody has to be)

Every eval is a CLI: exit 0 = pass, and its last stdout line is
`EVAL <name> PASS|FAIL key=value ...`. Results live in `data/evals/`.

- **Integrity** (`scripts/eval_integrity.py`, ISC-24): deterministic, no network. Every
  story the site shows has grounded excerpts (re-checked against `data/_raw/` when the
  text is on disk, unless that page was fetched more than a day after the entry's
  `retrieved_at`: a re-fetch of a page that has since changed), an article citation (not a homepage), a taxonomy ID of its topic,
  and no duplicate id/URL in its lane; every pool + archive entry has a valid ID and
  http(s) URLs. Runs in the Tests workflow on every PR and in `merge_gate.py`
  (`automerge.evals`, required).
- **Readability** (`scripts/eval_readability.py`): deterministic. The share of
  published briefs (title, takeaway, summary, lesson points, action) that pass
  `scripts/readability.py` with no issue, plus how many have mild issues and how many
  merge would hold. Listed under `automerge.evals` as optional: it fails only below
  `readability.eval_min_pass` (0 = report only).
  - **The rewrite** is research-scan step 3b: a small model rewrites each brief for
    clarity BEFORE the factual verifier, so the verifier checks the published text. The
    skill first saves `data/_analysis_draft.json`.
  - **Facts are enforced in code:** `merge_analysis.py` matches each entry to its draft
    by `source_url` and `scripts/rewrite_guard.py` restores, field by field, any rewrite
    that changed a number or what it counts, a negation/version-range/severity word, a
    mid-sentence name, or added or dropped a CVE/GHSA id, number or code span (and any
    excerpt change). The entry records `readability_rewrite: reverted <fields>`; a
    revert never holds it. No draft for a non-empty analysis is a warning in merge and
    in the scan PR body. This guards against small-model rewrite error, not a hostile
    session (the session authors the draft).
  - **Titles:** one plain sentence of at most 12 words with no "headline: a, b, c" list
    (Rohan, 2026-10-26). Over 12 words is mild; over 16 words or a list holds. The rewrite
    may shorten a title by dropping details the takeaway or summary still carry, never by
    adding one, and keeps every negation (`rewrite_guard.title_changes`); `retitle.py`
    applies the same check to existing titles. Code checks words, not meaning (a swapped
    verb passes), so the one-time rewrite of 392 titles also had Gemini judge each
    old/new pair against the summary; it flagged 20, all rewritten and re-judged.
  - **Holds:** merge records every brief's score (`readability`). Only a severe length
    or structure failure holds it in REVIEW.md (`readability_hold`, reason
    `readability: …`); acronyms, noun chains and long words are mild-only. Rerank
    re-judges holds under the current config and releases what it no longer supports.
  - **A readability hold never silently pulls a published entry:** merge doesn't hold an entry the
    site already shows (it reports `hold_skipped`), and `merge_gate.py`
    (`content_checks.readability_problems`) refuses a scan PR in which a shown-on-main
    entry gains a hold ("readability hold of a published entry needs human review").
    A sticky editorial promotion stays shown whatever its readability.
  - Code-owned notes (reverts, skipped holds, a missing draft) go to
    `data/_readability_outcomes.md`, which `post` puts in the PR body.
- **Recall** (`scripts/eval_recall.py --live [--write | --out PATH]`, ISC-22): this
  week's headlines from tl;dr sec, Simon Willison (security + prompt-injection tags),
  critical GHSA and new CISA KEV entries, kept when on-thesis by taxonomy keyword hints,
  matched against the pools + archive by canonical URL, CVE/GHSA id, or title +
  entities. Prints the misses and their hosts (the source-tuning signal). It writes no
  result when any curator errored. `post` fetches it fresh every run into a temp file
  (never into the tree). tl;dr sec headlines skip sponsor sections and paid links
  (a `utm_medium` other than `referral`).
  **Recall per curator, and independent:** the result carries `recall_by_curator` and
  an `independent` figure (also on the summary line). Because `ingest_curator_links.py`
  stages tl;dr sec's own links, a tl;dr sec headline can be held only because we
  ingested that curator: partly circular. Independent recall counts a headline as held
  only when its matching entry was not staged via a curator link (`curated_by` set or a
  `curator:` source_id). The 7-run gate keeps the overall figure, but in it a
  curator-staged match counts only when the analyzer vetted the entry: not
  `needs_review`, grounded (`publishable_grounding`, the rendered lanes' bar) and not
  `verified: false`. Every analyzed candidate lands in a pool, so presence alone would
  let the ingestor grade itself; an unvetted match is reported as a miss with
  `unvetted: <entry id>`. Matches by entries from our own sources are counted as
  before. The independent figure is the source-tuning signal: a widening gap between
  the two means our own sources are slipping behind the curator. tl;dr sec issues are
  picked like the ingestor's (newest `evals.recall.tldrsec_max_issues` by number,
  dated by the page itself).
- **Golden** (`data/evals/golden.json` + `scripts/eval_golden.py`, ISC-23): 40+ past
  stories with checked keep/drop, on-topic, domain ID and key facts. `score` grades an
  analyzer output file deterministically; `scripts/run_golden_local.sh` is the weekly
  LLM run: a rotating slice staged in a throwaway worktree that `stage` scrubs of every
  trace of those stories (entries, fields naming them, claim evidence, rendered site,
  `data/evals/`, story ledger; it refuses if a title or URL survives), under the scan's
  lockdown plus Read denies on `data/evals/`, `data/_golden*` and `.git/`. It opens a
  `claude/golden-<date>` PR with the result. **A wrong answer in a real run adds a
  case:** copy the story's entry into `cases` with the checked answer, a `reason`, and
  1-3 `facts` (each with `any` phrases), mark doubts in `unsure`, and run
  `eval_golden.py check`. A story Rohan wanted that the pipeline still holds (below
  the curation floor) keeps `keep: true` and gets `known_miss: true` with a reason: the
  case records the miss rather than bending the answer. A test requires `known_miss` to
  match exactly the keep cases whose pool entry is held, so fixing the pipeline (or a
  new miss) forces the flag to change; the self-replay test scores the rest at 1.0.
- **Cost + gate** (`scripts/eval_history.py`, ISC-25/26): `post` appends one row per
  scan PR to `data/evals/history.json` (candidates, stories, kept, integrity, this run's
  recall with its independent and per-curator figures, the newest golden result, the ledger charge with its basis) and puts the
  numbers and the 7-run trend in the PR body. `eval_history.py gate` passes when the
  last `evals.gate_runs` rows all clear `evals.thresholds`: a measured charge against
  the per-run cap, a reservation against its own ceiling, and staleness judged at each
  run's date. **A scan can't grade itself:** `post` resets `data/evals/` to main's copy
  before appending; `merge_guard.py` lets a scan PR change only `data/evals/history.json`
  there; and `merge_gate.py` (`content_checks.history_problems`) requires main's rows
  to be an exact prefix, at most one new row, and that row's charge to be the run's
  charge on the budget ledger (its latest `actual` row, else its reservation; a
  measured basis only on a local run) and its integrity, golden result and cap to
  match what the gate recomputes.
  The recall figures (overall, independent, per curator) are the values taken on trust
  (they need the network); `content_checks.recall_shape_problems` checks only their
  shape. The PR body's trend table shows recall with the independent figure beside it,
  and a "Recall by curator" line for this run.

## How to validate a change end-to-end

A change is only "done" when the pipeline runs clean on real data — not just units:

1. `python scripts/aggregate.py --dry-run` — feeds parse, candidates classify.
2. Round-trip a sample: stage a candidate (`add.py … --text "…"`), hand-write a
   one-entry `data/analysis_out.json`, run `merge_analysis.py` → confirm it lands in
   the correct pool, low-confidence flags `needs_review`, and re-adding is idempotent.
3. `python scripts/rerank.py && python scripts/generate_site.py && python scripts/generate_html.py`
   — confirm the 3 topic trees regenerate, per-entry pages + `TRENDS.md`/`NEWSLETTER.md` exist,
   and the pools ↔ rendered site stay in sync (a second run is a no-op diff).
4. `python scripts/add_claim.py validate && python scripts/generate_claims.py` — the ledger's
   edges resolve both ways and `claims/` regenerates. Then spot-check one retired claim on its
   topic page: it must be struck through, below the live ones, and carry both a reason and a
   working link to the claim that replaced it.

## Standard test suite (must be green before a PR)

```bash
ruff check scripts tests
black --check scripts tests
pytest --cov=scripts --cov-report=term-missing   # ≥80% on deterministic modules
```

**Slowness is a bug.** Never mistake patience for progress. When a workflow drags, stop
waiting it out: diagnose the bottleneck, fix it before running it again, and record what
you found here (Rohan, 2026-11-29).

Findings so far (2026-11-29, measured):

- The suite took about 45 minutes serial. 66 of the 2,674 tests (run_scan 23,
  run_scan_local 20, backfill_sh 17, news_tier 5, run_golden_local 1; counted by
  `pytest -m slow --collect-only`) drive the shell pipeline in a throwaway git repo
  (`scan_repo`); each takes 50 to 125 seconds, because every phase
  spawns dozens of processes and each Python script start costs 1 to 2 seconds
  (`import common` alone is 1.2 s: requests, truststore, yaml, dateutil, taxonomy).
  They are most of the wall time and share nothing, so they parallelise.
- **Fast loop:** `pytest -m "not slow" -n auto` runs everything except those shell tests
  (3m20s on 6 workers on a loaded Mac). `conftest.py` marks every `scan_repo` test `slow`.
  Use it while iterating; the full suite (`pytest -n auto`) is what CI runs.
- CI and the render job run `pytest -n auto` (pytest-xdist). The auto-merge test job runs
  `merge_gate.py`, which runs its own pytest; that was left alone (security boundary).
- Do not run the whole suite serially to check one change: run the touched test files,
  then the fast loop, then let CI run the rest. Do not poll a long run; run it in the
  background and keep working.
- Not done, and the next lever: cut the per-script start cost (lazy `requests` and
  `truststore` in `common.py`), but tests patch `common.requests`, so it needs its own PR.

## PR requirements

- Conventional commit messages (`feat:`, `fix:`, `chore:`, `docs:`).
- **No committed secrets** — cookies, `.env`, `data/candidates.json`, `data/_raw/`,
  `data/analysis_out.json` stay gitignored.
- Regenerate the site + skills from the pools and commit them in sync (CI enforces).
- Tests + lint green. Every published finding cites a real source URL.
- **After the merge, check the live site (Rohan, 2026-12-04).** A PR is not done when CI is
  green. Wait for the `pages build and deployment` run on the merge commit, then fetch what
  the change touches on https://rcha0s.github.io/AwesomeSecurity-AIResearch/ (the page,
  `hot-incidents.md`, `feed.xml`, a changed doc): HTTP 200 and the new content present. For a
  rendered change, open the page in Interceptor and read the section. Report what was checked.
  Do this for tests-only and docs-only PRs too (the site must still serve); if the live site
  is wrong, fix it before calling the work done.

## Escalation policy

Stop and ask the captain when: a source can't be verified, scoring weights/schema need to
change, or a change would delete/relicense existing curated findings.

## Conventions

- Data pools are the single source of truth; regenerate rendered files, never edit them.
- Keep functions <40 lines, named constants in `config.yaml`, PEP 8 + type hints.
- X ingestion is the one local-only lane (#57): `scripts/ingest_x_list.py`, below.
  It never runs in CI or the cloud, and nothing else in the repo reads X.
- `common.normalize_url` is the de-duplication key and strips the query and fragment,
  except `v=` on `youtube.com/watch` and `id=` on `news.ycombinator.com/item`, where the
  query is the page (`IDENTITY_QUERY`). Add a host there only when its query names the page.
- Taxonomy `excluded_terms` match as whole words, a plural `s`/`es` allowed
  (`taxonomy.excluded_term_hit`, the one matcher: prefilter and the recall eval, so the
  curator, Reddit and X lanes too). `tutor` no longer drops "tutorial"; add `tutoring` and
  other forms as their own terms.
