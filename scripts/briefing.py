#!/usr/bin/env python3
"""
briefing.py - what leads the front page, decided once for README and site.

The README teaser and the site's Briefing both show "this week's top stories"
and the ledger's "claim changes". They are picked here, from the same site
rows, so the two surfaces can never disagree.

  focus_stories the lead lane: the week's stories matching a focus area
                (config.yaml `focus:`), ranked by areas matched, then newest
                activity. Thin week -> topped up with the latest earlier ones.
                biggest/top/efficiency leave these out so nothing shows twice.
  focus_claim_changes  the week's claim changes whose claim matches a focus area;
                claim_changes leaves them out the same way.
  top_stories   rows active in the last `days` (a fresh Updated line counts),
                most covering sources first (capped at 3), then composite, then
                newest activity (Rohan, 2026-11-15: a same-day patch note must not
                outrank a bigger story). Advisories never qualify. Fewer than
                `n_min` in the window -> topped up with the most recent stories
                outside it (and the caller says so).
  biggest_stories  the week's lead lane: stories in the window with 2+ covering
                sources or marked exploited, most sources first, then exploited,
                newest activity, composite. Advisories never qualify. At most
                BIGGEST_MAX; none -> no lane. top_stories leaves these out so no
                story shows twice.
  claim_changes what the ledger changed in the last `days`: claims added,
                newly contested, and overturned (superseded or refuted, shown
                as the claim that replaced them). Fewer than `n_min` in the
                window -> topped up with the most recent earlier changes; the
                latest reversal is always included when there is one.
  claim_domain  a claim's free-text domain label as a taxonomy ID, or "".

Pure functions over payload rows; generate_html.py and generate_site.py do I/O.
"""

from __future__ import annotations

import datetime as _dt
import re
from datetime import datetime, timedelta
from urllib.parse import urlparse

import focus as focus_mod
import newsworthy as nw
import taxonomy

BIGGEST_MAX = 3
TOP_STORIES_MAX = 8
TOP_STORIES_MIN = 5
# A label resolved by these rules is trusted on a topic page; a bare default is not.
_TRUSTED_RESOLUTION = frozenset({"id", "alias", "name", "keywords"})


def last_activity(row: dict) -> str:
    """The later of a story's publish date and its newest Updated line."""
    return max(str(row.get("published") or ""), str(row.get("updated") or ""))


def source_count(row: dict) -> int:
    """The story's own source plus every other outlet that covered it."""
    return 1 + len(row.get("corroborators") or [])


# A story or an advisory? The Briefing is for what matters in the news, not for every
# vendor patch note (Rohan, 2026-11-15). The analyzer labels each brief when it reads the
# article (`kind`); this rule covers rows it has not labelled yet, and only ever calls a
# row an advisory when ALL of these hold: an unvetted news-gate brief, from one outlet, not a
# curator's pick, whose headline is one product's patch notice (or a CVE write-up, a bulletin, a
# CISA KEV addition). A flaw being exploited is NOT enough: mass exploitation (Node-RED, OpenSSH)
# is often the story. Anything unsure stays a story, so a real story is never hidden by a guess.
KINDS = ("story", "advisory")
ROUNDUP_TITLE = re.compile(r"\bpatch tuesday\b", re.IGNORECASE)  # an advisory however covered
ADVISORY_TITLE = re.compile(
    r"\b(patches|fixes|hotfix(es)?|ships? (an? )?(emergency )?(fix|patch))\b"
    r".{0,60}\b(flaws?|vulnerabilit(y|ies)|bugs?|issues?|cves?|rces?|zero-days?)\b"
    r"|\bsecurity (bulletin|advisory)\b|\bbulletin\b"
    r"|\bcisa adds\b.{0,80}\bknown exploited"
    r"|\bcve-\d{4}-\d+",
    re.IGNORECASE,
)


def classify_story(entry: dict, row: dict) -> dict:
    """`{"kind", "kind_by"}` for a row: the analyzer's label on the pool entry when it set a
    valid one, else the conservative rule above. `kind_by` says which decided."""
    label = entry.get("kind")
    if label in KINDS:
        return {"kind": label, "kind_by": "analyzer"}
    title = row.get("title") or ""
    unvetted_brief = row.get("lane") == "news" and not row.get("has_page")
    picked = bool(row.get("curated_by"))
    if unvetted_brief and not picked and ROUNDUP_TITLE.search(title):
        return {"kind": "advisory", "kind_by": "rule"}
    single_source = source_count(row) <= 1 and not picked
    if unvetted_brief and single_source and ADVISORY_TITLE.search(title):
        return {"kind": "advisory", "kind_by": "rule"}
    return {"kind": "story", "kind_by": "rule"}


def is_advisory(row: dict) -> bool:
    return row.get("kind") == "advisory"


def _ranked(rows, *keys) -> list[dict]:
    """`rows` sorted descending by each key in turn (first key is primary)."""
    out = list(rows)
    for key in reversed(keys):  # stable sorts: the last pass decides first
        out.sort(key=key, reverse=True)
    return out


def _composite(row: dict) -> float:
    try:
        return float(row.get("composite") or 0)
    except (TypeError, ValueError):
        return 0.0


# One story, once. The ledger can hold one event as several stories (NemesIIS: three story ids
# and two hot cards, so the Briefing listed it five times, Rohan 2026-12-14), and the lanes
# below rank per row. So a row is left out of Biggest and Top stories when a Hot incident
# already covers it (same CVE, same page, or its coined name in the title) or when a row ranked
# above it names the same CVE. Rows that name no CVE are untouched: no guess about wording.
CVE_IN_TEXT = re.compile(r"\bCVE-\d{4}-\d{4,}\b", re.IGNORECASE)
COINED_MIN = 6  # shortest hot-incident name word that counts as a coined name (NemesIIS)


def cve_ids(row: dict) -> frozenset[str]:
    text = " ".join(str(row.get(k) or "") for k in ("id", "title", "takeaway", "summary"))
    return frozenset(m.upper() for m in CVE_IN_TEXT.findall(text))


def _page(url: object) -> str:
    parsed = urlparse(str(url or ""))
    host = (parsed.hostname or "").lower().removeprefix("www.")
    return f"{host}{parsed.path.rstrip('/')}" if host else ""


def _coined(name: str) -> set[str]:
    """Words of a hot incident's name that read as a coined name: NemesIIS, NGINX2Root,
    Java4Shell. Plain words and CVE ids do not."""
    name = CVE_IN_TEXT.sub(" ", name)  # the CVE's digits are not a name
    words = re.findall(r"[A-Za-z0-9]+", name)
    return {
        w.lower()
        for w in words
        if len(w) >= COINED_MIN
        and not w.upper().startswith("CVE")
        and (any(ch.isdigit() for ch in w) or any(ch.isupper() for ch in w[1:]))
    }


def hot_cover(hot_rows: list[dict] | None) -> dict:
    """What the Hot incidents section already shows: its CVEs, source pages and coined names."""
    cover: dict = {"cves": set(), "pages": set(), "names": set(), "ids": set()}
    for row in hot_rows or []:
        if not isinstance(row, dict):
            continue
        cover["cves"] |= {str(x).upper() for x in row.get("cves") or []}
        cover["pages"] |= {
            _page(s.get("url")) for s in row.get("sources") or [] if isinstance(s, dict)
        }
        cover["names"] |= _coined(str(row.get("name") or ""))
        cover["ids"].add(str(row.get("finding_id") or ""))
    cover["pages"].discard("")
    cover["ids"].discard("")
    return cover


def covered_by_hot(row: dict, cover: dict | None) -> bool:
    if not cover:
        return False
    if row.get("id") in cover["ids"] or cve_ids(row) & cover["cves"]:
        return True
    if cover["pages"] & {_page(u) for u in _urls(row)}:
        return True
    words = set(
        re.findall(r"[a-z0-9]+", f"{row.get('title') or ''} {row.get('takeaway') or ''}".lower())
    )
    return bool(cover["names"] & words)


def one_per_story(
    rows: list[dict],
    cover: dict | None = None,
    seen: set | None = None,
    limit: int | None = None,
) -> list[dict]:
    """The first `limit` of `rows` in rank order without the ones a Hot incident covers and
    without a second row for a CVE an earlier one named. `seen` carries CVEs across lanes
    and is updated by the rows taken, not by the ones cut."""
    seen = seen if seen is not None else set()
    out: list[dict] = []
    for row in rows:
        if limit is not None and len(out) >= limit:
            break
        ids = cve_ids(row)
        if covered_by_hot(row, cover) or ids & seen:
            continue
        seen |= ids
        out.append(row)
    return out


def biggest_stories(
    rows: list[dict],
    now: str,
    days: int,
    n_max: int = BIGGEST_MAX,
    exclude: frozenset | set = frozenset(),
    cover: dict | None = None,
) -> list[dict]:
    """The "Biggest this week" lane: widely covered or exploited, active in the window,
    most covered first (exploited breaks a tie: a flaw being used is not by itself a big
    story, 2026-11-15). Advisories never qualify. Rows whose id is in `exclude` (the focus
    lane's) are left out."""
    cutoff = _cutoff(now, days)
    big = [
        r
        for r in rows
        if r.get("id") not in exclude
        and not is_advisory(r)
        and last_activity(r) >= cutoff
        and (r.get("exploited") is True or source_count(r) >= 2)
    ]
    ranked = _ranked(
        big, source_count, lambda r: r.get("exploited") is True, last_activity, _composite
    )
    return one_per_story(ranked, cover, limit=n_max)


def top_stories(
    rows: list[dict],
    now: str,
    days: int,
    n_max: int = TOP_STORIES_MAX,
    n_min: int = TOP_STORIES_MIN,
    exclude: frozenset | set = frozenset(),
    cover: dict | None = None,
    seen_cves: frozenset | set = frozenset(),
) -> tuple[list[dict], bool]:
    """(the front page's top stories, whether the window had to be topped up).
    Rows whose id is in `exclude` (the Biggest lane's) are left out, top-up included, and
    so are advisories. Ranked by coverage (capped at 3 outlets), then composite, then
    recency: newest-first let a same-day patch note outrank a bigger story from 3 days ago."""
    cutoff = _cutoff(now, days)
    rows = [r for r in rows if r.get("id") not in exclude and not is_advisory(r)]
    fresh = [r for r in rows if last_activity(r) >= cutoff]
    seen = set(seen_cves)
    ranked = _ranked(fresh, lambda r: min(source_count(r), 3), _composite, last_activity)
    picked = one_per_story(ranked, cover, seen, limit=n_max)
    if len(picked) >= n_min:
        return picked, False
    older = _ranked([r for r in rows if last_activity(r) < cutoff], last_activity, source_count)
    return picked + one_per_story(older, cover, seen, limit=n_min - len(picked)), True


def _cutoff(now: str, days: int) -> str:
    return (datetime.strptime(now, "%Y-%m-%d") - timedelta(days=days)).strftime("%Y-%m-%d")


def fresh_count(rows: list[dict], now: str, days: int) -> int:
    """How many of `rows` were active in the last `days` (the rest topped up)."""
    cutoff = _cutoff(now, days)
    return sum(1 for r in rows if last_activity(r) >= cutoff)


def biggest_note(days: int) -> str:
    """The one sentence README and site both print above the Biggest lane."""
    return f"Most covered in the last {days} days; single-outlet patch notices are left out."


def window_note(fresh: int, total: int, days: int) -> str:
    """The one sentence README and site both print above the top stories."""
    if not total:
        return "No stories yet."
    if fresh == 0:
        return f"Nothing new in the last {days} days, so these are the latest top stories."
    if fresh < total:
        return (
            f"Fewer than five stories in the last {days} days, so the most recent ones "
            "before it fill in."
        )
    return f"The last {days} days, most covered first."


# --- Claim changes: the ledger's job is to call claims out, not to-do lists ---
CHANGES_MAX = 6
CHANGES_MIN = 3
CHANGE_KINDS = ("added", "contested", "overturned")
_CONTESTING = ("contests", "refutes")


def added_on(claim: dict) -> str:
    """When the claim entered the ledger. `added_on` is the ledger's own record;
    an older claim without one falls back to `first_seen` (when the belief dates
    from). Never `last_reviewed`: every review bumps it, so it says nothing changed."""
    return str(claim.get("added_on") or claim.get("first_seen") or "")


def _contested_on(claim: dict) -> str:
    """When a contested claim became contested: the ledger's `changed_on`, else
    its newest contesting evidence, else the day it entered the ledger."""
    if claim.get("changed_on"):
        return str(claim["changed_on"])
    dates = [
        str(e.get("published") or "")
        for e in claim.get("evidence") or []
        if isinstance(e, dict) and e.get("stance") in _CONTESTING
    ]
    return max(dates, default="") or added_on(claim)


def _first(value) -> str:
    ids = value if isinstance(value, list) else [value] if value else []
    return str(ids[0]) if ids else ""


def _change_of(claim: dict) -> dict | None:
    """The one change a claim stands for, or None.

    overturned  a retired claim: headlined by the claim that replaced it
    contested   a live claim with evidence on both sides
    added       a current claim; one that replaced another is told by the
                overturned change instead, so a reversal shows once"""
    cid, status = str(claim.get("id") or ""), claim.get("status")
    if status in ("superseded", "refuted"):
        when = claim.get("changed_on") or claim.get("superseded_on") or ""
        change = {"kind": "overturned", "date": str(when)}
        change |= {"claim": _first(claim.get("superseded_by")) or cid, "replaced": cid}
    elif status == "contested":
        change = {"kind": "contested", "date": _contested_on(claim), "claim": cid}
    elif status == "current" and not claim.get("supersedes"):
        change = {"kind": "added", "date": added_on(claim), "claim": cid}
    else:
        return None
    return change if change["date"] and cid else None


def all_changes(claims: list[dict]) -> list[dict]:
    """Every claim change, newest first (ties: kind, then claim id)."""
    out = [ch for ch in map(_change_of, claims) if ch]
    out.sort(key=lambda ch: (ch["kind"], ch["claim"]))
    out.sort(key=lambda ch: ch["date"], reverse=True)
    return out


def claim_changes(
    claims: list[dict],
    now: str,
    days: int,
    n_max: int = CHANGES_MAX,
    n_min: int = CHANGES_MIN,
    exclude: frozenset | set = frozenset(),
) -> tuple[list[dict], int]:
    """(the front page's claim changes, how many changes fall in the last `days`).

    At most `n_max` are shown. The window's changes come first, then the
    n_min top-up; the newest reversal is added after those only when a slot is
    still free, so an old one never pushes a change from the window off the
    list. A reversal older than the window carries `"pinned": True`. The count
    is of every change in the window, not just the ones shown. Changes whose claim
    is in `exclude` (the focus lane's) are left out."""
    cutoff = _cutoff(now, days)
    changes = [ch for ch in all_changes(claims) if ch["claim"] not in exclude]
    fresh = [ch for ch in changes if ch["date"] >= cutoff]
    older = [ch for ch in changes if ch["date"] < cutoff]
    picked = fresh[:n_max] + older[: max(0, n_min - len(fresh))]
    reversal = next((ch for ch in changes if ch["kind"] == "overturned"), None)
    if reversal is not None:
        if reversal in picked:
            picked = [_pin(ch, cutoff) if ch is reversal else ch for ch in picked]
        elif len(picked) < n_max:
            picked.append(_pin(reversal, cutoff))
    return _by_date(picked), len(fresh)


def _pin(change: dict, cutoff: str) -> dict:
    """The newest reversal, marked `pinned` when it is older than the window."""
    return {**change, "pinned": True} if change["date"] < cutoff else change


def _by_date(changes: list[dict]) -> list[dict]:
    """Newest first, in all_changes' order within a date (stable sort)."""
    return sorted(changes, key=lambda ch: ch["date"], reverse=True)


def changes_note(fresh: int, total: int, days: int, last: str = "") -> str:
    """The one sentence README and site both print above the claim changes.
    `last` is the newest change's date (shown when the window had none)."""
    if not total:
        return "No claim has changed yet."
    if fresh == 0:
        return f"No claim changed in the last {days} days; the last change was {last}."
    if fresh > total:
        return f"The {total} newest of {fresh} changes in the last {days} days."
    if fresh < total:
        return (
            f"{fresh} change{'s' if fresh > 1 else ''} in the last {days} days; "
            "earlier ones fill in, each with its date."
        )
    return f"Every claim added, contested or overturned in the last {days} days."


def claim_domain(claim: dict, tax: taxonomy.Taxonomy) -> str:
    """The taxonomy ID a claim's domain label names, or "" if only a default fits."""
    topic, label = claim.get("topic") or "", claim.get("domain") or ""
    if topic not in tax.defaults or not label:
        return ""
    did, how = taxonomy.resolve(tax, topic, label)
    return did if how in _TRUSTED_RESOLUTION else ""


# --- Efficiency: cost and work efficiency read as their own tracks ---
EFFICIENCY_DOMAINS = {"cost": "air.cost-efficiency", "work": "air.work-efficiency"}
EFFICIENCY_CLAIMS_MAX = 4
EFFICIENCY_FINDINGS_MAX = 5
# Efficiency research arrives a few items a month, not a week: a 7-day window left
# the section empty most days (Rohan, 2026-11-18), so its findings look back 30.
EFFICIENCY_FINDINGS_DAYS = 30
_DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _last_change(claim: dict) -> str:
    """The claim's newest ledger date (the site's "Last change" sort)."""
    keys = ("changed_on", "superseded_on", "added_on", "first_seen")
    return next((str(claim[k]) for k in keys if claim.get(k)), "")


def newest_evidence_day(claim: dict) -> str:
    """The newest dated evidence item's publish day (YYYY-MM-DD), or "". Undated,
    month-only, invalid and future dates are skipped rather than guessed."""
    today = _dt.date.today().isoformat()
    days = []
    for e in claim.get("evidence") or []:
        day = str(e.get("published") or "") if isinstance(e, dict) else ""
        if not _DAY.match(day):
            continue
        try:
            _dt.date.fromisoformat(day)
        except ValueError:
            continue  # 2026-13-45 matches the pattern but is no day
        if day <= today:  # a future date would pin the claim to the top
            days.append(day)
    return max(days, default="")


def claim_updated(claim: dict) -> str:
    """When the claim last moved: its newest ledger change or its newest evidence,
    whichever is later. Attaching evidence does not touch `changed_on` (that date is
    reserved for status moves), so without this a claim fed new research every week
    still read as the day it was written."""
    return max(_last_change(claim), newest_evidence_day(claim))


def efficiency_claims(
    claims: list[dict], n_max: int = EFFICIENCY_CLAIMS_MAX, exclude: frozenset | set = frozenset()
) -> list[dict]:
    """Live claims filed under the cost or work efficiency domain, most recently
    updated first (ledger change or newest evidence; ties: claim id). Retired claims
    are history, not a track to follow."""
    ids = set(EFFICIENCY_DOMAINS.values())
    live = [
        c
        for c in claims
        if c.get("domain_id") in ids
        and c.get("status") in ("current", "contested")
        and c.get("id")
        and c["id"] not in exclude
    ]
    live.sort(key=lambda c: str(c["id"]))
    live.sort(key=claim_updated, reverse=True)
    return live[:n_max]


def efficiency_findings(
    rows: list[dict],
    now: str,
    days: int,
    n_max: int = EFFICIENCY_FINDINGS_MAX,
    exclude: frozenset | set = frozenset(),
) -> list[dict]:
    """Stories in the efficiency domains active in the last `days`, newest first."""
    ids, cutoff = set(EFFICIENCY_DOMAINS.values()), _cutoff(now, days)
    hits = [
        r
        for r in rows
        if r.get("domain_id") in ids and last_activity(r) >= cutoff and r.get("id") not in exclude
    ]
    return _ranked(hits, last_activity, source_count, _composite)[:n_max]


def efficiency_note() -> str:
    """The one sentence README and site both print above the Efficiency section."""
    return "Where agent harnesses still waste tokens or time, and what to change."


# --- Your focus: the lead lane (config.yaml `focus:`, ISA ISC-56) ---
FOCUS_LANE_MAX = 6
FOCUS_LANE_MIN = 3
FOCUS_CHANGES_MAX = 3


def focus_stories(rows: list[dict], focus: dict, now: str, days: int) -> tuple[list[dict], bool]:
    """(the focus lane's stories, whether older ones had to fill in).

    Matching stories active in the last `days`: most areas first, then newest
    activity, most sources, composite. Fewer than `lane_min` -> topped up with
    the latest earlier matches, so a quiet week still shows the newest standard
    or advisory in a focus area instead of an empty lane."""
    n_max = int(focus.get("lane_max") or FOCUS_LANE_MAX)
    n_min = min(n_max, int(focus.get("lane_min") or FOCUS_LANE_MIN))
    cutoff = _cutoff(now, days)
    hits = [(r, len(focus_mod.areas(r, focus))) for r in rows]
    hits = [(r, n) for r, n in hits if n]
    count = {r["id"]: n for r, n in hits}
    rank = (lambda r: count[r["id"]], last_activity, source_count, _composite)
    fresh = _ranked([r for r, _ in hits if last_activity(r) >= cutoff], *rank)[:n_max]
    if len(fresh) >= n_min:
        return fresh, False
    older = _ranked([r for r, _ in hits if last_activity(r) < cutoff], last_activity, source_count)
    return fresh + older[: n_min - len(fresh)], bool(older[: n_min - len(fresh)])


def focus_claim_changes(claims: list[dict], focus: dict, now: str, days: int) -> list[dict]:
    """The window's claim changes whose headline claim matches a focus area,
    newest first (no top-up: an old claim change is not this week's news)."""
    n_max = int(focus.get("claim_changes_max") or FOCUS_CHANGES_MAX)
    by_id = {str(c.get("id")): c for c in claims}
    cutoff = _cutoff(now, days)
    hits = [
        ch
        for ch in all_changes(claims)
        if ch["date"] >= cutoff and focus_mod.matches(by_id.get(ch["claim"]) or {}, focus)
    ]
    return hits[:n_max]


def focus_tags(items: list[dict], focus: dict) -> dict[str, list[str]]:
    """item id -> display names of the focus areas it matches (for the lane's chips)."""
    return {
        str(i["id"]): focus_mod.names(focus_mod.areas(i, focus), focus)
        for i in items
        if i.get("id")
    }


def focus_note(fresh: int, total: int, days: int) -> str:
    """The one sentence README and site both print above the focus lane."""
    if not total:
        return "Nothing in your focus areas yet."
    if fresh == 0:
        return f"Nothing new in your focus areas in the last {days} days, so these are the latest."
    if fresh < total:
        return f"Only {fresh} in the last {days} days, so the latest earlier ones fill in."
    return f"Your focus areas, last {days} days: most areas matched first, then newest."


# --- What to learn: a hard-filtered lane (config.yaml `learning:`, ISA F11) ---
LEARNING_DAYS = 14
LEARNING_MAX = 3
LEARNING_MIN_POINTERS = 1
# A measured result is a comparison, never a bare number: "40% fewer", "4x faster",
# "from 30 days to 2", "0.92 vs 0.81", "cut cost by 40%". A version range ("2.x"),
# a price ("$25M"), a deadline ("within 24 hours") or a size ("128,000 tokens") is not.
_NUM = r"\d[\d,.]*\s?[kmb]?"
_BETTER = (
    r"(?:fewer|less|lower|faster|slower|more|higher|better|worse|cheaper|smaller|larger"
    r"|reduction|improvement|speedup|gain|drop|increase|decrease)"
)
_MEASURED = re.compile(
    "|".join(
        (
            rf"\b{_NUM}\s?(?:%|percent|percentage points?)\s+{_BETTER}\b",
            rf"\b{_NUM}\s?(?:x|×)\s+{_BETTER}\b",
            rf"\bfrom\s+\$?{_NUM}\s?%?\s?[a-z]*\s+(?:down\s+|up\s+)?to\s+\$?\d",
            rf"\b{_NUM}\s?%?\s+(?:vs\.?|versus|compared (?:to|with))\s+\$?\d",
            r"\b(?:cut|cuts|reduced?|reduces|lowered|lowers|halved|halves|doubled|doubles"
            rf"|improved?|improves|raised|raises|boosted|boosts)\b[^.]{{0,60}}?\bby\s+{_NUM}"
            r"\s?(?:%|percent|x|×)",
        )
    ),
    re.I,
)
_X_HOSTS = frozenset({"x.com", "twitter.com"})
# Aggregators: a link there is a discussion of the work, not another publisher.
_NOT_A_PUBLISHER = frozenset({"ycombinator.com", "reddit.com", "t.co"})
# Hosting platforms where each subdomain is its own author (karpathy.github.io).
_SHARED_HOSTS = frozenset(
    {
        "github.io",
        "substack.com",
        "blogspot.com",
        "medium.com",
        "wordpress.com",
        "bearblog.dev",
        "netlify.app",
        "vercel.app",
        "pages.dev",
    }
)
# github.com/<owner>/<repo> pages that are not the work itself.
_GITHUB_NOT_PROOF = frozenset({"issues", "pull", "pulls", "discussions", "security"})
_HF_NOT_PROOF = frozenset({"blog", "pricing", "docs", "learn", "posts", "papers"})


def _host(url: str) -> str:
    host = (urlparse(url or "").hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def _segments(url: str) -> list[str]:
    return [p for p in urlparse(url or "").path.split("/") if p]


def _under_proof_path(host: str, seg: list[str], hosts: set[str]) -> bool:
    """A page below a `host/path` entry, a lab's own research section: the section's
    index and a path that only starts with the same letters do not count."""
    for entry in hosts:
        entry_host, _, path = entry.partition("/")
        prefix = [p for p in path.split("/") if p]
        if prefix and host == entry_host and len(seg) > len(prefix):
            if [s.lower() for s in seg[: len(prefix)]] == prefix:
                return True
    return False


def _is_proof_url(url: str, hosts: set[str]) -> bool:
    """A link to the work itself: a repo, a paper, a model, a lab's research page. A
    host on the list is not enough: github.com/<owner>/<repo> (not its issues),
    arxiv.org/abs|pdf, huggingface.co/<owner>/<model> (not its blog or pricing)."""
    host, seg = _host(url), _segments(url)
    if _under_proof_path(host, seg, hosts):
        return True
    if host not in hosts:
        return False
    if host == "github.com":
        return len(seg) >= 2 and (len(seg) < 3 or seg[2] not in _GITHUB_NOT_PROOF)
    if host == "arxiv.org":
        return bool(seg) and seg[0] in ("abs", "pdf", "html")
    if host == "huggingface.co":
        return len(seg) >= 2 and seg[0] not in _HF_NOT_PROOF
    return bool(seg)


def states_result(text: str) -> bool:
    """True when the text states a measured comparison (50% fewer tokens, 12 vs 30 calls)."""
    return bool(_MEASURED.search(text or ""))


def _proof(row: dict, hosts: set[str]) -> str:
    """Why a row counts as checkable: the host of the work it links, 'measured' for a
    stated comparison, or ''."""
    for url in _urls(row):
        if _is_proof_url(url, hosts):
            return _host(url)
    text = " ".join(str(row.get(f) or "") for f in ("takeaway", "summary"))
    return "measured" if _MEASURED.search(text) else ""


def _urls(row: dict) -> list[str]:
    return [row.get("url") or ""] + [s.get("url") or "" for s in row.get("corroborators") or []]


def _publisher(url: str) -> str:
    """Who a covering link stands for: an X post by its author's handle, a repo by
    its owner, a blog on a shared host by its subdomain (or medium.com/@author),
    anything else by its registrable domain."""
    host, seg, domain = _host(url), _segments(url), nw.registrable_domain(url)
    if domain in _NOT_A_PUBLISHER:
        return ""
    if domain in _X_HOSTS:
        return f"x:{seg[0].lower()}" if seg else ""
    if host == "github.com" and seg:
        return f"github:{seg[0].lower()}"
    if domain == "medium.com" and seg and seg[0].startswith("@"):
        return seg[0].lower()
    if domain in _SHARED_HOSTS and host != domain:
        return host
    return domain


def _pointers(row: dict) -> set[str]:
    """The distinct parties covering a row. A vendor's own repo is the vendor
    (github:acme with acme.com counts once). How the row reached us (a curator
    pick, an X list post) is its channel, not a second voice, so it adds nothing."""
    out = {p for p in (_publisher(u) for u in _urls(row)) if p}
    labels = {p.split(".")[0] for p in out if ":" not in p}
    return {p for p in out if not (p.startswith("github:") and p[7:] in labels)}


def learning_candidate(row: dict) -> bool:
    """A vetted, verified finding with a step to take. News-lane rows qualify only
    when they are vetted findings too (`has_page`); a news brief never does."""
    act = row.get("actionable") or {}
    return (
        (not row.get("lane") or row.get("has_page") is True)
        and row.get("verified") is True
        and bool(act.get("title") and act.get("detail"))
    )


def _setting(learning: dict, key: str, default: int) -> int:
    value = learning.get(key)
    return default if value is None else int(value)


def _learning_why(
    rows: list[dict], learning: dict, cutoff: str, exclude: frozenset | set
) -> dict[str, dict]:
    """id -> why, for every row that passes all three filters (proof, `min_pointers`
    independent parties, a goal match) and was active on or after `cutoff`."""
    goals = {"areas": learning.get("goals") or []}
    hosts = {str(h).lower() for h in learning.get("proof_hosts") or []}
    need = _setting(learning, "min_pointers", LEARNING_MIN_POINTERS)
    why: dict[str, dict] = {}
    for row in rows:
        if row.get("id") in exclude or not learning_candidate(row) or last_activity(row) < cutoff:
            continue
        proof, ptrs = _proof(row, hosts), _pointers(row)
        matched = focus_mod.names(focus_mod.areas(row, goals), goals)
        if proof and len(ptrs) >= need and matched:
            why[row["id"]] = {"proof": proof, "pointers": len(ptrs), "goals": matched}
    return why


def learning_all(rows: list[dict], learning: dict) -> tuple[list[dict], dict[str, dict]]:
    """(the Learn tab's rows, id -> why). The same three filters as the Briefing lane,
    with no window, no cap and nothing left out: a finding that ever qualified stays.
    Newest activity first, then composite, so the list reads as a growing log."""
    if not learning:
        return [], {}
    why = _learning_why(rows, learning, "", frozenset())
    hits = [r for r in rows if r.get("id") in why]
    return _ranked(hits, last_activity, _composite), why


def learning_picks(
    rows: list[dict], learning: dict, now: str, exclude: frozenset | set = frozenset()
) -> tuple[list[dict], dict[str, dict]]:
    """(the lane's rows, id -> why it is there). A row must pass all three filters:
    proof, `min_pointers` independent parties, a goal match. Ranked by parties,
    goals matched, newest activity, composite. No top-up: a quiet window shows none."""
    if not learning:
        return [], {}
    cutoff = _cutoff(now, _setting(learning, "days", LEARNING_DAYS))
    why = _learning_why(rows, learning, cutoff, exclude)
    hits = [r for r in rows if r.get("id") in why]
    ranked = _ranked(
        hits,
        lambda r: why[r["id"]]["pointers"],
        lambda r: len(why[r["id"]]["goals"]),
        last_activity,
        _composite,
    )[: _setting(learning, "max", LEARNING_MAX)]
    return ranked, {r["id"]: why[r["id"]] for r in ranked}


def learning_note(shown: int, days: int) -> str:
    """The one sentence README and site both print above the What to learn lane."""
    if not shown:
        return f"Nothing in the last {days} days cleared all three filters."
    return (
        f"From the last {days} days: each has proof (the work itself or a measured "
        "comparison) and serves one of your goals; more independent sources rank first."
    )
