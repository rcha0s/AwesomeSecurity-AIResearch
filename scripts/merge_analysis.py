#!/usr/bin/env python3
"""
merge_analysis.py — Fold the LLM's analysis output into the research pools.

Reads data/analysis_out.json (a list of fully-analyzed v2 entries emitted by the
/research-scan or /add-resource skill), validates each against the schema,
de-duplicates against the existing pools (URL + fuzzy title), gates low-confidence
findings to needs_review, holds any entry whose `domain` is not a taxonomy ID
(data/taxonomy.yaml; the free-text label moves to `tags`), records each brief's
readability (scripts/readability.py; only a severe failure holds it), routes each into its
topic pool, records verified new-domain proposals, clears the merged candidates,
and re-ranks. Before that it applies the story judge's verdicts
(data/story_verdicts.json, see story_ledger.py): `same`/`update` candidates join
their story without a new entry, and every merged entry is put in its story.
News briefs (`brief: "news"`, research-scan step 3c) are accepted only for a
news-tier candidate named in the code-owned data/_scan_tiers.json
(select_batch.py); merge stamps `news_brief`, attaches the story group's
covering sources from that record, and drops any grounding verdict the
analyzer wrote before grounding the one excerpt itself. Idempotent: re-merging the same URL
updates the entry in place rather than duplicating it.

Each run also adds its counts to data/_merge_outcomes.json (merged, new,
updated, skipped_invalid), a code-owned record like data/_story_outcomes.md:
the scan session can't edit it, and `scan_count.py --work` reads it to decide
whether a scan did any work.

Usage:
    python scripts/merge_analysis.py
"""

from __future__ import annotations

import sys

import common as c
import content_checks as cc
import readability as rd
import rerank
import rewrite_guard as rg
import sources_registry as sr
import story_ledger as sl
import taxonomy as tx
import taxonomy_proposals as tp
import verify_citations as vc


def record_merge(merged: int, new: int, invalid: int) -> dict:
    """Add one merge_analysis.py run's counts to the code-owned record."""
    rec = c.merge_record()
    add = {"merged": merged, "new": new, "updated": merged - new, "skipped_invalid": invalid}
    rec = {k: rec[k] + add[k] for k in c.MERGE_COUNTS}
    c.save_json(c.DATA_DIR / c.MERGE_RECORD_NAME, rec)
    return rec


def update_source_hit_rate(new_entries: list[dict]) -> None:
    """Bump each source's ingested/curated stats so productive sources rank up.
    Pass ONLY newly-added entries (not in-place updates) so re-merging the same
    input never double-counts. ingested = analyzed, curated = needs_review False."""
    deltas: dict[str, list[int]] = {}
    for e in new_entries:
        sid = e.get("source_id")
        if not sid or c.is_news_brief(e):  # a brief is never vetted: not a hit-rate sample
            continue
        d = deltas.setdefault(sid, [0, 0])
        d[0] += 1
        if not e.get("needs_review") and not c.readability_held(e):
            d[1] += 1
    sr.update_stats({sid: (d[0], d[1]) for sid, d in deltas.items()})


def entry_confidence(entry: dict) -> float:
    lessons = entry.get("lessons") or []
    confs = [
        float(x.get("confidence"))
        for x in lessons
        if isinstance(x, dict) and x.get("confidence") is not None
    ]
    if "confidence" in entry:
        confs.append(float(entry["confidence"]))
    return min(confs) if confs else 1.0


def reconcile(existing: dict, new: dict) -> dict:
    """Fold a matched entry into an existing one. Same source ⇒ in-place update.
    Different source telling the same story ⇒ corroboration: keep the existing
    entry canonical and record the other source (raises its credibility)."""
    same_source = c.normalize_url(new.get("source_url", "")) == c.normalize_url(
        existing.get("source_url", "")
    )
    corr = list(existing.get("corroborating_sources") or [])
    if same_source:
        # A re-analysis may retitle the entry: keep its old page slug so the
        # renderers leave a "Moved" stub at the old path.
        return c.carry_previous_slugs(
            existing,
            {
                **existing,
                **new,
                "id": existing.get("id") or new.get("id"),
                "corroborating_sources": corr,
            },
        )
    nu = c.normalize_url(new.get("source_url", ""))
    if nu and all(c.normalize_url(s.get("url", "")) != nu for s in corr):
        corr.append(
            {
                "name": new.get("source_name"),
                "url": new.get("source_url"),
                "published": new.get("published"),
            }
        )
    return {**existing, "corroborating_sources": corr}


def same_url(a: dict, b: dict) -> bool:
    return c.normalize_url(a.get("source_url", "")) == c.normalize_url(b.get("source_url", ""))


def match_index(entries: list[dict], entry: dict) -> int | None:
    urls = {
        c.normalize_url(entry.get(k, ""))
        for k in ("source_url", "article_url", "tweet_url")
        if entry.get(k)
    }
    for i, existing in enumerate(entries):
        for k in ("source_url", "article_url", "tweet_url"):
            if existing.get(k) and c.normalize_url(existing[k]) in urls:
                return i
        if c.title_similar(existing.get("title", ""), entry.get("title", "")):
            return i
    return None


def curation_floor(entry: dict, conf: c.Config) -> tuple[float, float]:
    """(min_novelty, min_relevance) for this entry: the global curation bar, unless
    `curation.domain_floors` sets one for the entry's domain. Efficiency research is
    mostly measured refinements of known techniques, so a novelty bar tuned for
    security news held nearly all of it (Rohan, 2026-11-18)."""
    floors = (conf.curation.get("domain_floors") or {}).get(entry.get("domain") or "", {})
    return (
        float(floors.get("min_novelty", conf.curation.get("min_novelty", 0))),
        float(floors.get("min_relevance", conf.curation.get("min_relevance", 0))),
    )


def below_curation_bar(entry: dict, conf: c.Config) -> bool:
    """True if the finding isn't novel/relevant enough for the vetted set."""
    scores = entry.get("scores") or {}
    min_nov, min_rel = curation_floor(entry, conf)
    return (
        float(scores.get("novelty", 0) or 0) < min_nov
        or float(scores.get("relevance", 0) or 0) < min_rel
    )


READABILITY_RECORD = "_readability_outcomes.md"  # code-owned; post puts it in the PR body


def readability_step(
    entry: dict, existing: dict | None, drafts: dict | None, ctx: dict, notes: list[str]
) -> None:
    """Give back any field the readability rewrite changed a fact in (from the
    draft), then score the brief. A brief main already shows is never held here:
    the hold is reported instead, so a scan can't silently unpublish it."""
    title = (entry.get("title") or "?")[:80]
    draft = rg.draft_for(drafts, entry)
    if drafts is not None and draft is None:
        notes.append(f"- no draft for {title!r}; rewrite not fact-checked")
    reverted = rg.restore(entry, draft)
    for path, why in reverted.items():
        notes.append(f"- reverted {path} of {title!r}: {'; '.join(why)}")
    shown = existing is not None and c.is_shown(existing, ctx["conf"], ctx["sources"])
    rd.apply(entry, ctx["rcfg"], allow_hold=not shown)
    skipped = entry["readability"].get("hold_skipped")
    if skipped:
        notes.append(f"- not held, already published: {title!r}: {skipped}")


def save_readability_notes(notes: list[str], drafts: dict | None, analyzed: int) -> None:
    """Print the readability notes and append them to the code-owned record."""
    if drafts is None and analyzed:
        notes.insert(0, f"- {rg.NOTE}")
    if not notes:
        return
    print("Readability:\n" + "\n".join(notes), file=sys.stderr if drafts is None else sys.stdout)
    path = c.DATA_DIR / READABILITY_RECORD
    head = "" if path.exists() else "### Readability (merge_analysis.py)\n\n"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(head + "\n".join(notes) + "\n")


TCM_FIELDS = ("threat", "conditions", "mitigations")


def tcm_text(value):
    """One string for a threat/conditions/mitigations field. Sessions sometimes
    write a list of items (2026-10-25: 13 entries crashed generate_site)."""
    if isinstance(value, list):
        return "; ".join(str(v).strip() for v in value if str(v).strip())
    return value


def clean_kind(entry: dict) -> None:
    """Keep the analyzer's `kind` (story | advisory) and short `kind_reason` only when they
    are well formed. A bad label is dropped, not an error: a typo must not lose the entry,
    and with no label the briefing's rule decides."""
    if entry.get("kind") not in c.STORY_KINDS:
        entry.pop("kind", None)
        entry.pop("kind_reason", None)
        return
    reason = entry.get("kind_reason")
    if isinstance(reason, str):
        entry["kind_reason"] = reason = reason.strip()
    if reason is not None and not (
        isinstance(reason, str) and 0 < len(reason.strip()) <= c.KIND_REASON_MAX
    ):
        entry.pop("kind_reason", None)


def normalize_entry(entry: dict, conf: c.Config) -> dict:
    entry = dict(entry)
    for key in TCM_FIELDS:
        if key in entry:
            entry[key] = tcm_text(entry[key])
    for key in ("source_url", "article_url", "tweet_url"):
        if entry.get(key):
            entry[key] = c.clean_source_url(entry[key])
    clean_kind(entry)
    url = entry.get("source_url") or entry.get("article_url") or entry.get("title", "")
    entry.setdefault("id", c.make_id(entry.get("title", ""), c.normalize_url(url)))
    entry.setdefault("retrieved_at", c.utcnow_iso())
    entry.setdefault("discovered_via", "manual")
    # Held from the vetted set if unverifiable OR not novel/relevant enough.
    entry["needs_review"] = entry_confidence(entry) < conf.confidence_min or below_curation_bar(
        entry, conf
    )
    return entry


def stale_source(entry: dict, conf: c.Config) -> str | None:
    """Why a new entry's fetched page is too old to merge, or None. The page's
    own `Published Time` decides; a feed or sitemap date can be a republish or
    a rebuild (2026-10-25: 2022 and Dec 2025 posts staged as Sep 28 news)."""
    path = c.raw_file(entry.get("raw_path"))
    if not path or not path.exists():
        return None
    old = c.stale_page(path.read_text(encoding="utf-8", errors="replace"), conf.max_age_days)
    if old is None:
        return None
    return f"stale: the page says it was published {old.date().isoformat()}"


def merge(
    analyzed: list[dict], conf: c.Config, placements: list | None = None
) -> tuple[list[dict], list[str], set[str], list[dict]]:
    """Returns (merged, errors, merged_urls, newly_added). `newly_added` are the
    entries that were freshly appended (not in-place updates) — only these should
    credit a source's hit-rate, so re-merging the same input never double-counts.
    `placements`, when given, collects (pool entry id, merged entry) pairs."""
    pools = {t: c.load_pool(t) for t in c.TOPICS}
    merged: list[dict] = []
    errors: list[str] = []
    merged_urls: set[str] = set()
    newly_added: list[dict] = []
    ctx = {"conf": conf, "rcfg": rd.settings(), "sources": c.load_sources_by_id()}
    drafts, notes = rg.load_drafts(), []
    tiers = load_tiers()
    for raw in analyzed:
        raw = {k: v for k, v in raw.items() if k != "news_brief"}  # code-stamped only
        note = news_tier_note(raw, tiers)
        # Only http(s) links reach the site: a javascript: URL is rejected here.
        problems = c.validate_entry(raw) + cc.url_problems(raw) + brief_problems(raw, note)
        if problems:
            errors.append(f"{raw.get('title', '?')[:50]}: {'; '.join(problems)}")
            continue
        entry = tx.enforce(normalize_entry(raw, conf), tx.get())
        if raw.get("brief") == c.NEWS_BRIEF:
            stamp_brief(entry, note)
        if c.reddit_only(entry):  # after stamp_brief, which can rewrite source_url
            entry["needs_review"] = True
            entry["citation_hold"] = REDDIT_ONLY_HOLD
        entries = pools[entry["topic"]]["entries"]
        idx = match_index(entries, entry)
        old = stale_source(entry, conf) if idx is None else None
        if old:
            errors.append(f"{raw.get('title', '?')[:50]}: {old}")
            continue
        # Undo fact changes from the rewrite, then score; a severe failure holds it.
        readability_step(entry, None if idx is None else entries[idx], drafts, ctx, notes)
        # Ground each cited excerpt against the source; unverified quotes → review.
        vc.ground_entry(entry)
        if conf.curation.get("require_grounding", True) and not vc.fully_grounded(entry):
            entry["needs_review"] = True
        if c.is_news_brief(entry) and not vc.news_brief_grounded(entry):
            notes.append(f"- news brief held, excerpt not grounded: {entry['title'][:80]!r}")
        # A low-authority source whose quotes we couldn't confirm is suspect → review.
        gs = entry.get("grounding_score")
        confirmed = gs is not None and gs >= 1.0
        if c.credibility_of(entry) < conf.curation.get("min_credibility", 0) and not confirmed:
            entry["needs_review"] = True
        # The independent verifier (run by the skill) may have refuted the finding.
        if conf.curation.get("require_verification", True) and entry.get("verified") is False:
            entry["needs_review"] = True
        if idx is None:
            entries.append(entry)
            newly_added.append(entry)
        else:
            entries[idx] = reconcile(entries[idx], entry)
            if "domain_hold" not in entry and same_url(entries[idx], entry):
                for stale in ("domain_hold", "domain_label"):  # re-analysis fixed it
                    entries[idx].pop(stale, None)
            for stale in ("readability_hold", "readability_rewrite"):
                if stale not in entry and same_url(entries[idx], entry):
                    entries[idx].pop(stale, None)
        merged.append(entry)
        if placements is not None:
            placements.append((entries[len(entries) - 1 if idx is None else idx]["id"], entry))
        for k in ("source_url", "article_url"):
            if entry.get(k):
                merged_urls.add(c.normalize_url(entry[k]))
    for topic, pool in pools.items():
        c.save_pool(topic, pool)
    save_readability_notes(notes, drafts, len(analyzed))
    return merged, errors, merged_urls, newly_added


# --- news briefs (the scan's news tier) ---------------------------------------
def load_tiers() -> dict:
    """select_batch.py's tier record for this run ({} outside a scan)."""
    return c.load_json(c.DATA_DIR / c.SCAN_TIERS_SNAPSHOT, default={}) or {}


def news_tier_note(entry: dict, tiers: dict) -> dict | None:
    """The news-tier record of the candidate this entry analyzes (by candidate
    id, or by its source/article URL), with its `candidate_id`, else None."""
    news = tiers.get("news") or {}
    if entry.get("id") in news:
        return {**news[entry["id"]], "candidate_id": entry["id"]}
    urls = {c.normalize_url(entry[k]) for k in ("source_url", "article_url") if entry.get(k)}
    return next(
        ({**n, "candidate_id": cid} for cid, n in news.items() if note_urls(n) & urls), None
    )


def note_urls(note: dict) -> set[str]:
    """The URLs a news-tier record vouches for (the candidate's article and source)."""
    return {c.normalize_url(note[k]) for k in ("url", "source_url") if note.get(k)}


def brief_problems(entry: dict, note: dict | None) -> list[str]:
    """A news brief is accepted only for a news-tier candidate of this run, and
    only in the news-brief shape (common.news_brief_errors)."""
    if entry.get("brief") is None:
        return []
    if entry.get("brief") != c.NEWS_BRIEF:
        return [f"unknown brief kind: {entry.get('brief')!r}"]
    if note is None:
        return ["news brief for a candidate that is not in this run's news tier"]
    if c.normalize_url(entry.get("source_url") or "") not in note_urls(note):
        return ["news brief source_url is not its news-tier candidate's URL"]
    return c.news_brief_errors(entry)


def stamp_brief(entry: dict, note: dict) -> None:
    """Mark a news brief from the code-owned tier record: why it is news, and
    the story group's other copies as covering sources. Any grounding verdict
    the analyzer wrote is dropped, so only verify_citations decides it. A brief
    is never a vetted finding (needs_review), only a news-lane story."""
    entry.pop("brief", None)
    # The citation and the source text come from the code-owned tier record and
    # the run's own fetch, never from the analyzer: a brief can't cite one URL
    # and ground its quote against another page.
    entry["article_url"] = note.get("url") or entry.get("article_url")
    entry["source_url"] = note.get("source_url") or note.get("url") or entry["source_url"]
    raw = c.RAW_DIR / f"{note.get('candidate_id')}.txt"
    entry["raw_path"] = str(raw.relative_to(c.ROOT)) if raw.exists() else None
    entry.pop("grounding_score", None)
    for le in entry.get("lessons") or []:
        if isinstance(le, dict):
            le.pop("grounded", None)
    entry["needs_review"] = True
    entry["news_brief"] = {
        "reason": note.get("reason", ""),
        "markers": list(note.get("markers") or []),
        "sources": int(note.get("sources") or 1),
        "at": c.utcnow().date().isoformat(),
    }
    corr = list(entry.get("corroborating_sources") or [])
    seen = {c.normalize_url(s.get("url", "")) for s in corr} | {
        c.normalize_url(entry.get("source_url", ""))
    }
    for row in note.get("coverage") or []:
        url = row.get("url") or ""
        if url.startswith(("https://", "http://")) and c.normalize_url(url) not in seen:
            seen.add(c.normalize_url(url))
            corr.append({"name": row.get("name"), "url": url, "published": row.get("published")})
    entry["corroborating_sources"] = corr


def clear_candidates(merged: list[dict], merged_urls: set[str]) -> int:
    merged_ids = {m["id"] for m in merged}
    remaining = [
        cand
        for cand in c.load_candidates()
        if cand.get("id") not in merged_ids
        and c.normalize_url(cand.get("source_url", "")) not in merged_urls
    ]
    before = len(c.load_candidates())
    c.save_candidates(remaining)
    return before - len(remaining)


def _corroborate_leads(outcomes: list[dict], ledger: dict) -> int:
    """A `same`/`update` source raises the story's lead pool entry's
    corroboration (and so its credibility). Archived leads are left alone."""
    pools = {t: c.load_pool(t) for t in c.TOPICS}
    by_id = {e.get("id"): e for p in pools.values() for e in p["entries"]}
    bumped = 0
    for out in outcomes:
        if out["action"] not in ("same", "update"):
            continue
        story = ledger["stories"][out["story_id"]]
        lead = next((by_id[e] for e in story["entry_ids"] if e in by_id), None)
        src = {"url": out["url"], "source_name": out.get("source_name"), "tier": out.get("tier")}
        if lead is not None and sl.corroborate_entry(lead, src):
            bumped += 1
    if bumped:
        for topic, pool in pools.items():
            c.save_pool(topic, pool)
    return bumped


def apply_story_verdicts() -> list[dict]:
    """Apply data/story_verdicts.json (the judge's output) to the ledger, drop
    the candidates it settled (same/update need no analysis), and record what a
    human should see — counts, every same/update, every CLAIM REVIEW, every
    rejection — both on stdout and in the code-owned data/_story_outcomes.md.
    Each verdict is checked against a freshly recomputed shortlist."""
    verdicts = c.load_json(c.DATA_DIR / sl.VERDICTS_FILE.name, default=None)
    if not verdicts:
        return []
    ledger = sl.load_ledger()
    cands = c.load_candidates()
    entries_by_id = {e["id"]: e for e in sl.all_entries() if e.get("id")}
    shortlists = sl.recompute_shortlists(ledger, cands, entries_by_id)
    outcomes = sl.apply_verdicts(
        ledger,
        verdicts,
        cands,
        shortlists,
        sources_by_id=c.load_sources_by_id(),
        entries_by_id=entries_by_id,
    )
    for out in outcomes:
        out["source_name"] = next(
            (x.get("source_name") for x in cands if x.get("id") == out.get("candidate_id")), ""
        )
    sl.save_ledger(ledger)
    _corroborate_leads(outcomes, ledger)
    settled = {o["candidate_id"] for o in outcomes if o["action"] in ("same", "update")}
    c.save_candidates([x for x in cands if x.get("id") not in settled])
    (c.DATA_DIR / sl.VERDICTS_FILE.name).unlink(missing_ok=True)
    sl.append_outcomes(outcomes)
    _print_outcomes(outcomes)
    return outcomes


def _print_outcomes(outcomes: list[dict]) -> None:
    counts = {a: sum(1 for o in outcomes if o["action"] == a) for a in sl.VERDICTS}
    rejected = [o for o in outcomes if o["action"] == "rejected"]
    print(
        f"Story verdicts: {counts['same']} same, {counts['update']} update, "
        f"{counts['new']} new, {len(rejected)} rejected."
    )
    for o in outcomes:
        if o["action"] == "update" and o.get("claims_to_review"):
            print(
                f"  CLAIM REVIEW: story {o['story_id']} updated by {o['url']}; linked claims "
                f"{', '.join(o['claims_to_review'])} may need supersession (not automatic)"
            )
    for o in rejected:
        print(f"  rejected verdict for {o.get('candidate_id')}: {o.get('reason')}", file=sys.stderr)


def ledger_placements(placements: list, outcomes: list[dict]) -> None:
    """Put every merged entry in its story: the judge's story for a judged
    candidate that was analyzed anyway, a forced new story for a `new`
    verdict, else the conservative deterministic match."""
    by_url = {c.normalize_url(o.get("url", "")): o for o in outcomes if o.get("url")}
    ledger = sl.load_ledger()
    sources = c.load_sources_by_id()
    window = sl.settings()["match_window_days"]
    for pool_id, entry in placements:
        out = by_url.get(c.normalize_url(entry.get("source_url", ""))) or {}
        src = sources.get(entry.get("source_id") or "", {})
        sl.assign_entry(
            ledger,
            {**entry, "id": pool_id},
            story_id=out.get("story_id") if out.get("action") in ("same", "update") else None,
            force_new=out.get("action") == "new",
            tier=src.get("tier", ""),
            source_name=src.get("name", ""),
            window_days=window,
        )
    sl.save_ledger(ledger)


CURATOR_FIELDS = ("curated_by", "curator_issue")
REDDIT_FIELDS = ("reddit_url", "reddit_score", "reddit_comments")  # ingest_reddit.py
REDDIT_ONLY_HOLD = "reddit-only: the only citations are Reddit threads"


def _match_keys(d: dict) -> set[str]:
    """How an analyzed entry is tied back to its candidate: id, either URL, raw_path."""
    keys = {f"id:{d['id']}"} if d.get("id") else set()
    keys |= {f"url:{c.normalize_url(d[k])}" for k in ("source_url", "article_url") if d.get(k)}
    return keys | ({f"raw:{d['raw_path']}"} if d.get("raw_path") else set())


def stamp_curator(analyzed: list[dict], candidates: list[dict]) -> int:
    """Copy a curator-link (or Reddit-link) candidate's provenance onto its analyzed entry.

    The recall eval must know which entries came from a curator's own links
    (ingest_curator_links.py), so the marker is copied here, by candidate id,
    source or article URL, or raw_path, instead of trusting the analyzer to carry
    it. A curator candidate no analyzed entry matches is logged (it may simply
    not have been analyzed this run, e.g. judged the same story)."""
    by_key: dict[str, dict] = {}
    for cand in (x for x in candidates if x.get("curated_by") or x.get("reddit_url")):
        by_key.update({k: cand for k in _match_keys(cand)})
    done: set[int] = set()
    for entry in (e for e in analyzed if isinstance(e, dict)):
        cand = next((by_key[k] for k in sorted(_match_keys(entry)) if k in by_key), None)
        if cand:
            entry.update({k: cand[k] for k in CURATOR_FIELDS + REDDIT_FIELDS if cand.get(k)})
            entry.setdefault("source_id", cand.get("source_id"))
            done.add(id(cand))
    for cand in {id(x): x for x in by_key.values()}.values():
        if id(cand) not in done:
            print(f"curator link left unstamped (not analyzed): {cand.get('title', '?')[:80]}",
                  file=sys.stderr)  # fmt: skip
    return len(done)


def stamp_sections(analyzed: list[dict], candidates: list[dict]) -> None:
    """Copy the feed's own category names (OpenAI: "Research") from the candidate onto its
    analyzed entry; `common.lab_research` reads them. The analyzer's own value is dropped."""
    by_key = {k: x for x in candidates if x.get("feed_sections") for k in _match_keys(x)}
    for entry in (e for e in analyzed if isinstance(e, dict)):
        entry.pop("feed_sections", None)
        cand = next((by_key[k] for k in sorted(_match_keys(entry)) if k in by_key), None)
        if cand:
            entry["feed_sections"] = cand["feed_sections"]


def main() -> int:
    conf = c.load_config()
    outcomes = apply_story_verdicts()
    analyzed = c.load_json(c.ANALYSIS_OUT, default=None)
    if not analyzed:
        if outcomes:
            rerank.rerank_all(conf)
            return 0
        print(f"No {c.ANALYSIS_OUT.name} to merge.", file=sys.stderr)
        return 1
    if isinstance(analyzed, dict):
        analyzed = analyzed.get("entries", [])

    stamp_curator(analyzed, c.load_candidates())
    stamp_sections(analyzed, c.load_candidates())
    placements: list = []
    merged, errors, merged_urls, newly_added = merge(analyzed, conf, placements)
    ledger_placements(placements, outcomes)
    record_merge(len(merged), len(newly_added), len(errors))
    print(f"Merged {len(merged)} entr(y/ies) into the pools ({len(newly_added)} new).")
    for topic in c.TOPICS:
        flagged = sum(1 for m in merged if m["topic"] == topic and m.get("needs_review"))
        count = sum(1 for m in merged if m["topic"] == topic)
        print(f"  {topic}: {count} merged ({flagged} flagged needs_review)")
    if errors:
        print(f"\nSkipped {len(errors)} invalid entr(y/ies):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)

    cleared = clear_candidates(merged, merged_urls)
    print(f"Cleared {cleared} staged candidate(s).")

    update_source_hit_rate(newly_added)  # credit only NEW findings, never re-counts
    proposals = tp.record(merged)
    if proposals:
        print(f"Recorded {len(proposals)} verified new-domain proposal(s).")
    rerank.rerank_all(conf)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
