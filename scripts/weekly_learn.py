#!/usr/bin/env python3
"""
weekly_learn.py - the week's "learn and try" list, built from what the daily scans already read.

Writes docs/learn-weekly.md and keeps data/learning_weekly.json. No model call: every title,
link, step and lesson is a pool row's own field or a public API's own answer, so the list
costs nothing per week and cannot invent a source. The one network use is the gap sweep
(learn_gap.py: arXiv and Hacker News, for what the pipeline does not hold), which fails
soft. Where the "What to learn" lane (briefing.py)
is a hard filter for a few items on the Briefing, this is the wider weekly sweep of AI
security and AI research (ISA F13): everything of the last `learning.weekly.days` days that
is verified and not a patch notice, in three tiers.

  Try         links the work itself (repo, paper, model page, a measured result) AND has a
              step to take: something to run or build this week
  Understand  has a step or lessons but nothing to run yet: read it, then decide
  Watch       an AI-topic news brief with no proof link yet: keep an eye on it
  Gap         arXiv preprints, Hacker News threads and news of the week the pipeline does not
              hold (unvetted candidates to read; learn_gap.py)

Items are ranked by goals matched (config.yaml `learning.goals`), proof, independent
parties, then the pipeline's composite score. It iterates through data/learning_weekly.json:
an item you mark `tried` or `skip` never comes back, one you mark `queued` stays listed,
and an unmarked one is shown for `carry_weeks` weeks and then drops. The next week's list
therefore holds new items, not last week's.

    python scripts/weekly_learn.py             write docs/learn-weekly.md + the state file
    python scripts/weekly_learn.py --due       exit 0 on the weekly weekday, else 1
    python scripts/weekly_learn.py --dry-run   print the list, write nothing
    python scripts/weekly_learn.py mark ID tried|skip|queued [--note TEXT]
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

import briefing
import common as c
import focus as focus_mod
import generate_html as gh
import learn_gap
import learn_research
from weekly_digest import _link_label, _link_url, _one_line

import claims as cl

STATE_FILE = c.DATA_DIR / "learning_weekly.json"
OUT_FILE = "learn-weekly.md"
STATUSES = ("tried", "skip", "queued")
TIERS = ("try", "understand", "watch", "research", "gap")
TIER_TITLES = {
    "try": "Try this week",
    "understand": "Understand",
    "watch": "Watch",
    "research": "Found by the weekly research pass (a quote from the page was found on it)",
    "gap": "Not in the pipeline yet (gap sweep)",
}
TIER_HINTS = {
    "try": "Links the work itself and has a step to take: something to run or build.",
    "understand": "Has a step or lessons but nothing to run yet: read it, then decide.",
    "watch": "News with no proof link yet: keep an eye on it.",
    "research": "A model session searched the web; code then fetched each page itself and kept "
    "the item only because the session's verbatim quote (ten or more words) is in the page's "
    "content text. That proves the page says those words, not that the summary is right. The "
    "summary, lesson and experiment are the model's words: read the source.",
    "gap": "arXiv preprints, Hacker News threads and news of the week that the daily scan does not "
    "hold. Unvetted: candidates to read, not findings.",
}
DEFAULTS = {
    "days": 7,
    "max": 12,
    "carry_weeks": 2,
    "weekday": 6,
    "topics": ["ai-security", "ai-research"],
    "gap_sweep": True,
    "research_max": 20,
    # The weekly research pass (scripts/learn_research.py, the weekly-research skill, the
    # wrapper's weekly_research): enabled, the session's hard USD and turn caps, a wall-clock
    # cap in seconds, and the model. Approved by Rohan, 2026-11-29; the cost of each run is
    # recorded in data/learning_research.json and printed under the list.
    "research": {
        "enabled": True,
        "max_usd": 1.5,
        "max_turns": 40,
        "wall_s": 900,
        "total_s": 2700,  # no new pass starts after this many seconds across the passes
        "model": "claude-sonnet-5-5",
        # One session per pass, each with its own brief (Rohan, 2026-11-29, after a recall
        # check: one session's 14 to 30 pages held 1 of 8 hand-checked in-window items). The
        # cost is about $0.40 a pass. A pass is {name, focus}; the focus is trusted config text
        # that goes into the session's prompt.
        "passes": [
            {
                "name": "incidents",
                "focus": "Attacks and incidents: new attack techniques with a write-up or proof of "
                "concept, exploitation of AI agents, MCP servers and AI coding tools in the wild, "
                "supply-chain compromises of AI tooling, threat-intelligence reports on attackers "
                "using AI. Start from the weekly roundups (Hackaday This Week in Security, Help Net "
                "Security Week in review, SecurityWeek, The Hacker News), then vendor threat-intel "
                "blogs (Okta, Rapid7, VulnCheck, OX Security, Wiz, Trail of Bits, Embrace The Red).",
            },
            {
                "name": "research",
                "focus": "Papers, tools and repos: arXiv cs.CR and cs.AI, Hugging Face blog and "
                "papers, new open-source security tools for AI (scanners, guardrails, red-team "
                "frameworks, evals) with a repo one can run, measured benchmark results, Simon "
                "Willison, and the research blogs of the AI labs.",
            },
            {
                "name": "standards",
                "focus": "Standards, vendor controls and government guidance: OWASP GenAI, NIST, "
                "CoSAI, the MCP spec, EU AI Act and national agency guidance (for example the Swiss "
                "NCSC and CISA), AI-agent security features and policies from Google, Microsoft, "
                "AWS, Anthropic and OpenAI, and AI regulation for insurers (NAIC).",
            },
        ],
    },
}
PASS_NAME = re.compile(r"[a-z0-9-]{1,30}")
MAX_PASSES = 4
STATE_ITEMS_MAX = 400  # remembered items (titles and links only); queued ones are never cut


def settings(learning: dict) -> dict:
    """The `learning.weekly` block over its defaults."""
    cfg = {**DEFAULTS, **(learning.get("weekly") or {})}
    cfg["topics"] = [str(t) for t in cfg["topics"]]
    for key in ("days", "max", "carry_weeks", "weekday"):
        cfg[key] = int(cfg[key])
    cfg["gap_sweep"] = bool(cfg["gap_sweep"])
    cfg["research_max"] = int(cfg["research_max"])
    res = {**DEFAULTS["research"], **(cfg.get("research") or {})}
    cfg["research"] = {
        "enabled": bool(res["enabled"]),
        "max_usd": max(0.0, float(res["max_usd"])),
        "max_turns": int(res["max_turns"]),
        "wall_s": int(res["wall_s"]),
        "total_s": int(res["total_s"]),
        "model": str(res["model"]),
        "passes": _passes(res.get("passes")),
    }
    return cfg


def _passes(raw: object) -> list[dict]:
    """The configured passes: at most MAX_PASSES of {name, focus}, a name of lowercase letters,
    digits and hyphens, a focus collapsed to one line of at most 700 characters. Anything else
    is dropped, and no valid pass at all falls back to the defaults."""
    out = []
    seen: set[str] = set()
    for p in raw if isinstance(raw, list) else []:
        if not isinstance(p, dict) or not PASS_NAME.fullmatch(str(p.get("name", ""))):
            continue
        if str(p["name"]) in seen:
            continue  # a repeated name would overwrite the first pass's result file
        seen.add(str(p["name"]))
        focus = " ".join(str(p.get("focus", "")).split())[:700]
        if focus:
            out.append({"name": str(p["name"]), "focus": focus})
    return (out or [dict(p) for p in DEFAULTS["research"]["passes"]])[:MAX_PASSES]


def latest_generated(state: dict) -> datetime | None:
    """The newest `generated` date in the state, or None for a state that has none."""
    days = []
    for rec in state.get("weeks", {}).values():
        try:
            days.append(datetime.strptime(str((rec or {}).get("generated")), "%Y-%m-%d"))
        except (ValueError, AttributeError):
            continue
    return max(days, default=None)


def is_due(
    cfg: dict,
    today: datetime | None = None,
    override: str | None = None,
    state: dict | None = None,
) -> bool:
    """True on the weekly weekday (0 = Monday); env LEARN_WEEKDAY is 0-6 or `any`.
    With `state`, also true on the one to three days after the weekday when no list was
    written for 9 days or more, so a Sunday whose scan was skipped or failed is made up on
    Monday to Wednesday instead of losing the week. Bounded on purpose: the runner sees the
    state only once a scan PR has merged, so an unbounded catch-up would re-run (and open a
    second PR) every day while a PR waits for a human. 9 days, not 8: a normal Sunday list
    whose PR has not merged yet must not fire again on the Monday after the next Sunday.
    An empty or unreadable state is not due off the weekday."""
    raw = os.environ.get("LEARN_WEEKDAY", "") if override is None else override
    if raw.strip().lower() == "any":
        return True
    want = int(raw) if raw.strip().isdigit() else cfg["weekday"]
    now = today or datetime.now(UTC)
    if now.weekday() == want:
        return True
    if state is None:
        return False
    last = latest_generated(state)
    behind = (now.weekday() - want) % 7  # days since the weekday
    return last is not None and 1 <= behind <= 3 and (now.replace(tzinfo=None) - last).days >= 9


def week_id(now: str) -> str:
    year, week, _ = datetime.strptime(now, "%Y-%m-%d").isocalendar()
    return f"{year}-W{week:02d}"


# --- State -----------------------------------------------------------------------------
def empty_state() -> dict:
    return {"version": 1, "weeks": {}, "marks": {}, "items": {}}


def load_state(path: Path | None = None) -> dict:
    """The state file, shape-checked: anything unexpected reads as empty rather than
    letting a hand edit crash the weekly run."""
    try:
        raw = c.load_json(path or STATE_FILE, default=None)
    except (ValueError, OSError):
        raw = None
    state = empty_state()
    if not isinstance(raw, dict):
        return state
    for key in ("weeks", "marks", "items"):
        if isinstance(raw.get(key), dict):
            state[key] = raw[key]
    state["marks"] = {
        str(i): m
        for i, m in state["marks"].items()
        if isinstance(m, dict) and m.get("status") in STATUSES
    }
    return state


def prior_weeks(state: dict, this_week: str) -> dict[str, int]:
    """item id -> how many earlier weeks listed it."""
    seen: dict[str, int] = {}
    for week, rec in state["weeks"].items():
        if week == this_week or not isinstance(rec, dict):
            continue
        for item_id in rec.get("ids") or []:
            seen[str(item_id)] = seen.get(str(item_id), 0) + 1
    return seen


# --- Selection -------------------------------------------------------------------------
def tier_of(row: dict, proof: str) -> str:
    step = row.get("actionable") or {}
    has_step = bool(step.get("title") and step.get("detail"))
    if proof and has_step:
        return "try"
    if has_step or row.get("lessons"):
        return "understand"
    return "watch"


def eligible(row: dict, cfg: dict, goals_hit: list[str]) -> bool:
    """AI security or AI research (or a goal match in any topic), verified, a story and
    not a patch notice, and something to say."""
    on_topic = row.get("topic") in cfg["topics"] or bool(goals_hit)
    return (
        on_topic
        and row.get("verified") is not False
        and not briefing.is_advisory(row)
        and bool(row.get("title") and row.get("url") and row.get("takeaway"))
    )


def candidates(rows: list[dict], learning: dict, cfg: dict, now: str) -> list[dict]:
    """The week's items, best first, before the carry-over and the cap."""
    cutoff = briefing._cutoff(now, cfg["days"])
    hosts = {str(h).lower() for h in learning.get("proof_hosts") or []}
    goals = {"areas": learning.get("goals") or []}
    out: list[dict] = []
    seen_story: set[str] = set()
    for row in rows:
        if briefing.last_activity(row) < cutoff:
            continue
        hit = focus_mod.names(focus_mod.areas(row, goals), goals)
        if not eligible(row, cfg, hit):
            continue
        story = str(row.get("story_id") or row.get("id"))
        if story in seen_story:
            continue
        seen_story.add(story)
        proof = briefing._proof(row, hosts)
        out.append(
            {
                "row": row,
                "goals": hit,
                "proof": proof,
                "tier": tier_of(row, proof),
                "parties": len(briefing._pointers(row)),
            }
        )
    out.sort(
        key=lambda i: (
            len(i["goals"]),
            bool(i["proof"]),
            i["parties"],
            briefing._composite(i["row"]),
            briefing.last_activity(i["row"]),
        ),
        reverse=True,
    )
    return out


def select(cands: list[dict], state: dict, cfg: dict, now: str) -> list[dict]:
    """Drop what was marked tried/skip, drop what earlier weeks already showed
    `carry_weeks` times, keep the best `max`, never more than half Watch."""
    this_week = week_id(now)
    shown = prior_weeks(state, this_week)
    # A marked item whose paper later enters the pools gets a new (pool) id: match it by URL too.
    marked_urls = {
        c.normalize_url(str(info.get("url") or ""))
        for item_id, info in state["items"].items()
        if item_id in state["marks"] and isinstance(info, dict)
    }
    kept = [
        i
        for i in cands
        if i["row"]["id"] not in state["marks"]
        and c.normalize_url(i["row"]["url"]) not in marked_urls
        and shown.get(i["row"]["id"], 0) < cfg["carry_weeks"]
    ]
    out: list[dict] = []
    watch_cap = max(1, cfg["max"] // 2)
    for item in kept:
        if len(out) >= cfg["max"]:
            break
        if item["tier"] == "watch" and sum(1 for o in out if o["tier"] == "watch") >= watch_cap:
            continue
        out.append(item)
    return out


def remember(state: dict, picks: list[dict], now: str) -> dict:
    """Record this week's ids and each item's title and link (so a queued item can still
    be listed after its row ages out of the pools)."""
    week = week_id(now)
    state["weeks"][week] = {"generated": now, "ids": [i["row"]["id"] for i in picks]}
    for item in picks:
        row = item["row"]
        if not isinstance(state["items"].get(row["id"]), dict):
            state["items"][row["id"]] = {"first_week": week}
        state["items"][row["id"]].update(
            {"title": row["title"], "url": row["url"], "tier": item["tier"]}
        )
    if len(state["items"]) > STATE_ITEMS_MAX:
        keep = [i for i in state["items"] if state["marks"].get(i, {}).get("status") == "queued"]
        newest = sorted(
            state["items"], key=lambda i: state["items"][i].get("first_week", ""), reverse=True
        )
        keep = set(keep) | set(newest[:STATE_ITEMS_MAX])
        state["items"] = {i: v for i, v in state["items"].items() if i in keep}
    return state


# --- Rendering -------------------------------------------------------------------------
def gap_item(gap: dict) -> dict:
    """A gap-sweep candidate in the shape the picks use, so selection, memory and rendering
    treat it like any other item (its `row` carries only the API's own fields)."""
    return {
        "row": {
            "id": gap["id"],
            "title": gap["title"],
            "url": gap["url"],
            "source_name": gap["source"],
            "takeaway": gap.get("snippet") or gap["why"],
            "published": gap["date"],
            "actionable": None,
            "lessons": [],
        },
        "goals": [],
        "proof": "",
        "parties": 0,
        "tier": "gap",
        "gap": gap,
    }


def research_item(res: dict) -> dict:
    """A verified research-pass item in the shape the picks use."""
    return {
        "row": {
            "id": res["id"],
            "title": res["title"],
            "url": res["url"],
            "source_name": "research pass",
            "takeaway": res["summary"],
            "published": res["date"],
            "actionable": {"title": res["try_title"], "detail": res["try"]},
            "lessons": [{"point": res["learn"]}],
        },
        "goals": [],
        "proof": "",
        "parties": 0,
        "tier": "research",
        "research": res,
    }


def _why(item: dict) -> str:
    if item.get("research"):
        date_note = (
            "date matches the page"
            if item["research"].get("date_checked")
            else "date is the model's, the page declares none"
        )
        return f"a quote was found on the page by code; {date_note}; summary, lesson and experiment are the model's"
    if item.get("gap"):
        return item["gap"]["why"]
    bits = []
    if item["goals"]:
        bits.append("goals: " + ", ".join(item["goals"]))
    if item["proof"]:
        bits.append("proof: " + item["proof"])
    if item["parties"] > 1:
        bits.append(f"{item['parties']} independent parties")
    return "; ".join(bits)


def _item_lines(item: dict) -> list[str]:
    row = item["row"]
    line = f"- [{_link_label(row['title'])}]({_link_url(row['url'])})"
    line += f" ({row.get('source_name') or 'source'}, {briefing.last_activity(row) or 'undated'})"
    out = [line, f"  - {_one_line(row['takeaway'], 220)}"]
    step = row.get("actionable") or {}
    if step.get("title") and item["tier"] != "watch":
        out.append(
            f"  - Try: **{_one_line(step['title'], 120)}**. {_one_line(step.get('detail'), 220)}"
        )
    for lesson in (row.get("lessons") or [])[:2]:
        if (
            isinstance(lesson, dict)
            and lesson.get("point")
            and item["tier"] in ("understand", "research")
        ):
            out.append(f"  - Learn: {_one_line(lesson['point'], 200)}")
    why = _why(item)
    if why:
        out.append(f"  - _{why}_")
    out.append(f"  - id `{row['id']}`")
    return out


def _queued_lines(state: dict, listed: set[str]) -> list[str]:
    out = []
    for item_id, mark in state["marks"].items():
        info = state["items"].get(item_id)
        if mark.get("status") != "queued" or item_id in listed or not info:
            continue
        note = f" - {_one_line(mark['note'], 120)}" if mark.get("note") else ""
        out.append(f"- [{_link_label(info['title'])}]({_link_url(info['url'])}){note}")
    return out


def _count(value: object) -> int:
    try:
        return max(0, min(int(value), 10_000))  # type: ignore[call-overload]
    except (TypeError, ValueError):
        return 0


def research_note(meta: dict) -> str:
    """One line under the list: what the weekly research pass kept and what it cost."""
    if not meta:
        return ""
    # The record is a tracked data file: every stored value is coerced or made inert here.
    try:
        cost = float(meta["cost_usd"]) if meta.get("cost_usd") is not None else None
    except (TypeError, ValueError):
        cost = None
    cost_text = "cost not recorded" if cost is None else f"cost ${cost:.2f}"
    drops = meta.get("dropped") if isinstance(meta.get("dropped"), dict) else {}
    why = "; ".join(
        f"{_count(n)} {learn_gap.plain(str(k))[:60]}" for k, n in sorted(drops.items())[:8]
    )
    model = learn_gap.plain(str(meta.get("model") or ""))[:60] or "model"
    return (
        f"Research pass ({model}): {_count(meta.get('kept'))} kept of "
        f"{_count(meta.get('proposed'))} proposed, {cost_text}"
        + (f"; dropped: {why}" if why else "")
        + "."
    )


def render(
    picks: list[dict],
    state: dict,
    cfg: dict,
    now: str,
    notes: list[str] = (),
    research: str = "",
) -> str:
    """The list as markdown. Plain sentences; every line is a field of a pool row, of the gap
    sweep's API answer, or (research tier) of a model session whose quote code checked."""
    out = [
        "# Learn and try: this week",
        "",
        f"AI security and AI research of the last {cfg['days']} days up to {now}, from what the "
        "daily scans read, plus a gap sweep of arXiv, Hacker News and Google News for what they do not hold. "
        "Built by code: nothing here is model-written beyond what each finding already says.",
        "",
        "Mark one when you act on it: `python scripts/weekly_learn.py mark <id> tried|skip|queued`. "
        "Tried and skipped items never return; queued ones stay listed; the rest are shown "
        f"for {cfg['carry_weeks']} weeks and then drop.",
    ]
    for tier in TIERS:
        group = [i for i in picks if i["tier"] == tier]
        if not group:
            continue
        out += ["", f"## {TIER_TITLES[tier]} ({len(group)})", "", f"_{TIER_HINTS[tier]}_", ""]
        for item in group:
            out += _item_lines(item)
    if not picks:
        out += ["", "Nothing new cleared the filters this week."]
    if notes:
        out += ["", "Gap sweep: " + "; ".join(str(n) for n in notes) + "."]
    if research:
        out += ["", research]
    queued = _queued_lines(state, {i["row"]["id"] for i in picks})
    if queued:
        out += ["", f"## Queued ({len(queued)})", ""] + queued
    return "\n".join(out) + "\n"


def message(picks: list[dict], now: str) -> str:
    """One line for the notification."""
    by = {t: sum(1 for i in picks if i["tier"] == t) for t in TIERS}
    return (
        f"Learn and try, week of {now}: {by['try']} to try, {by['understand']} to understand, "
        f"{by['watch']} to watch, {by['research']} found by research, {by['gap']} not in the "
        "pipeline yet. See docs/learn-weekly.md."
    )


# --- Commands --------------------------------------------------------------------------
def gap_picks(cfg: dict, state: dict, now: str) -> tuple[list[dict], list[str]]:
    """The gap sweep's items for this week (marks and carry-over applied) and its notes.
    A failure of the sweep is a note, never an error: the weekly list still builds."""
    if not cfg["gap_sweep"]:
        return [], []
    try:
        found, notes = learn_gap.sweep(cfg, now, cfg["days"])
    except Exception as exc:  # noqa: BLE001 - best effort by design
        return [], [f"sweep failed ({type(exc).__name__})"]
    gap_cfg = {**cfg, "max": learn_gap.gap_settings(cfg)["gap_max"]}
    return select([gap_item(g) for g in found], state, gap_cfg, now), notes


def research_picks(cfg: dict, state: dict, now: str) -> tuple[list[dict], str]:
    """This week's verified research-pass items (marks and carry-over applied) and the one-line
    note on the pass. Nothing is added here that code did not verify against its page."""
    items, meta = learn_research.current_items(learn_research.load_state(), now)
    res_cfg = {**cfg, "max": cfg["research_max"]}
    return select([research_item(i) for i in items], state, res_cfg, now), research_note(meta)


def drop_duplicates_of(first: list[dict], later: list[dict]) -> list[dict]:
    """`later` without any item whose URL is already in `first`: a research item and a gap or
    roundup candidate for the same page are one item, and the research one wins."""
    held = {c.normalize_url(i["row"]["url"]) for i in first}
    return [i for i in later if c.normalize_url(i["row"]["url"]) not in held]


def build(now: str | None = None) -> tuple[list[dict], dict, dict, str, list[str], str]:
    """(picks, new state, settings, now, gap notes, research note) from the live pools, the
    research pass's verified items and the sweep; writes nothing."""
    conf = c.load_config()
    now = now or c.utcnow().strftime("%Y-%m-%d")
    cfg = settings(conf.learning)
    payload = gh.build_payload(cl.load_ledger(), conf, now)
    rows = payload["findings"] + payload["editorial"]
    state = load_state()
    picks = select(candidates(rows, conf.learning, cfg, now), state, cfg, now)
    research, rnote = research_picks(cfg, state, now)
    research = drop_duplicates_of(picks, research)
    gap, notes = gap_picks(cfg, state, now)
    gap = drop_duplicates_of(picks + research, gap)
    picks = picks + research + gap
    return picks, remember(state, picks, now), cfg, now, notes, rnote


def cmd_write(dry_run: bool) -> int:
    picks, state, cfg, now, notes, rnote = build()
    text = render(picks, state, cfg, now, notes, rnote)
    if dry_run:
        print(text)
        return 0
    c.save_json(STATE_FILE, state)
    (c.ROOT / "docs").mkdir(exist_ok=True)
    (c.ROOT / "docs" / OUT_FILE).write_text(text, encoding="utf-8")
    print(message(picks, now))
    return 0


def cmd_mark(item_id: str, status: str, note: str) -> int:
    state = load_state()
    if item_id not in state["items"] and item_id not in {
        i for rec in state["weeks"].values() if isinstance(rec, dict) for i in rec.get("ids") or []
    }:
        print(f"weekly_learn: no listed item with id {item_id!r}", file=sys.stderr)
        return 1
    state["marks"][item_id] = {
        "status": status,
        "note": " ".join(note.split())[:200],
        "on": c.utcnow().strftime("%Y-%m-%d"),
    }
    c.save_json(STATE_FILE, state)
    print(f"marked {item_id} {status}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--due", action="store_true", help="exit 0 on the weekly weekday")
    ap.add_argument(
        "--research-passes",
        action="store_true",
        help="print one `name<TAB>focus` line per research pass for run_weekly_research.sh",
    )
    ap.add_argument(
        "--research-config",
        action="store_true",
        help="print `enabled max_usd max_turns wall_s model` for run_weekly_research.sh",
    )
    ap.add_argument("--dry-run", action="store_true", help="print the list, write nothing")
    sub = ap.add_subparsers(dest="cmd")
    mk = sub.add_parser("mark")
    mk.add_argument("id")
    mk.add_argument("status", choices=STATUSES)
    mk.add_argument("--note", default="")
    args = ap.parse_args(argv)
    if args.cmd == "mark":
        return cmd_mark(args.id, args.status, args.note)
    if args.research_passes:
        for p in settings(c.load_config().learning)["research"]["passes"]:
            print(f"{p['name']}\t{p['focus']}")
        return 0
    if args.research_config:
        r = settings(c.load_config().learning)["research"]
        print(
            int(r["enabled"]), r["max_usd"], r["max_turns"], r["wall_s"], r["model"], r["total_s"]
        )
        return 0
    if args.due:
        return 0 if is_due(settings(c.load_config().learning), state=load_state()) else 1
    return cmd_write(args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
