#!/usr/bin/env python3
"""
streams.py - the one loader for data/streams.yaml, plus the pure rules that
decide which findings and claims belong to a stream and where.

A stream (Harness Engineering is the first) is a reading list across the
taxonomy: it adds no pool and no analysis. Each sub-category is checked in
order and the first match wins: a finding whose domain is in `domains` always
matches; one whose domain is in `from` matches only when a `keywords` phrase
appears as whole words in its text (scripts/focus.py's matcher).

Pure apart from load() and load_resources(): generate_stream.py and the tests share
these rules.

It also owns data/resources.json, the standing resources list (a leaderboard, a tool,
a dataset, a dictionary): curated references that never age out. `validate_resources`
is the one rule set; the file is written by reviewed PRs only (see AGENTS.md).

Usage:
    python scripts/streams.py list    # each stream's sub-categories and rules
    python scripts/streams.py check   # validate data/resources.json
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import urlsplit

import yaml

import common as c
import focus

STREAMS_FILE = Path(__file__).resolve().parent.parent / "data" / "streams.yaml"
TEXT_FIELDS = ("title", "takeaway", "summary", "statement")

# --- Standing resources (data/resources.json) -----------------------------------
RESOURCES_NAME = "resources.json"
HARNESS_STREAM = "harness-engineering"  # the stream the site page shows resources and findings for
RESOURCE_KINDS = ("leaderboard", "tool", "dataset", "dictionary")
RESOURCE_TEXT_CAPS = {  # characters; the title is also capped at TITLE_WORDS words
    "title": 120,
    "summary": 400,
    "method": 700,
    "caveats": 1600,
    "maintainer": 120,
}
RESOURCE_FIELDS = (
    ("id", "title", "url", "kind", "stream", "summary", "method", "caveats")
    + ("maintainer", "added", "checked", "sources")
)
TITLE_WORDS = 12
MAX_SOURCES = 6
SOURCE_TITLE_CAP = 160
URL_CAP = 400
ID_CAP = 80
RESOURCE_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
RESOURCE_URL = re.compile(r"https://[A-Za-z0-9.-]+(?::\d+)?(?:/[^\s\"<>`\\]*)?")
DATE_FORMAT = re.compile(r"\d{4}-\d{2}-\d{2}")
UNSAFE_CATEGORIES = frozenset({"Cc", "Cf", "Cs", "Co", "Cn", "Zl", "Zp"})


@dataclass(frozen=True)
class Subcategory:
    id: str
    name: str
    scope: str
    domains: tuple[str, ...]
    sources: tuple[str, ...]  # the `from` domains
    keywords: tuple[str, ...]


@dataclass(frozen=True)
class Stream:
    id: str
    name: str
    blurb: str
    library_days: int
    feed_max: int
    watch_min_relevance: float | None
    subcategories: tuple[Subcategory, ...]

    def domains(self) -> set[str]:
        """Every domain ID a finding of this stream can carry."""
        out: set[str] = set()
        for sub in self.subcategories:
            out |= set(sub.domains) | set(sub.sources)
        return out

    def subcategory(self, sid: str) -> Subcategory | None:
        return next((s for s in self.subcategories if s.id == sid), None)


def _subcategory(raw: dict) -> Subcategory:
    sid = str(raw.get("id") or "").strip()
    if not sid:
        raise ValueError("streams.yaml: a sub-category has no id")
    domains = tuple(raw.get("domains") or ())
    sources = tuple(raw.get("from") or ())
    keywords = tuple(str(k).strip().lower() for k in raw.get("keywords") or () if str(k).strip())
    if sources and not keywords:
        raise ValueError(f"streams.yaml: sub-category {sid!r} has `from` but no keywords")
    if not domains and not sources:
        raise ValueError(f"streams.yaml: sub-category {sid!r} matches nothing")
    return Subcategory(sid, str(raw.get("name") or sid), str(raw.get("scope") or ""), domains, sources, keywords)


def _check_ownership(sid: str, subs: tuple[Subcategory, ...]) -> None:
    """First match wins, so a keyword rule would take findings from a LATER
    sub-category's own `domains`. That is allowed only for the last sub-category,
    the stream's catch-all (air.agents for harness engineering)."""
    for i, sub in enumerate(subs):
        for later in subs[i + 1 : -1]:
            stolen = sorted(set(sub.sources) & set(later.domains))
            if stolen:
                raise ValueError(
                    f"streams.yaml: {sid}/{sub.id} reads {stolen} by keyword, "
                    f"but a later sub-category ({later.id}) owns them"
                )


def parse(data: dict, known_domains: set[str] | None = None) -> dict[str, Stream]:
    """Streams from the parsed YAML. With `known_domains`, every domain a rule
    names must be a taxonomy ID (a typo would silently empty a sub-category)."""
    out: dict[str, Stream] = {}
    for sid, body in (data.get("streams") or {}).items():
        subs = tuple(_subcategory(s) for s in body.get("subcategories") or ())
        ids = [s.id for s in subs]
        if len(set(ids)) != len(ids):
            raise ValueError(f"streams.yaml: stream {sid!r} repeats a sub-category id")
        _check_ownership(sid, subs)
        stream = Stream(
            id=sid,
            name=str(body.get("name") or sid),
            blurb=" ".join(str(body.get("blurb") or "").split()),
            library_days=int(body.get("library_days") or 120),
            feed_max=int(body.get("feed_max") or 80),
            watch_min_relevance=(
                float(body["watch_min_relevance"]) if body.get("watch_min_relevance") is not None else None
            ),
            subcategories=subs,
        )
        if known_domains is not None:
            unknown = sorted(stream.domains() - known_domains)
            if unknown:
                raise ValueError(f"streams.yaml: stream {sid!r} names unknown domains {unknown}")
        out[sid] = stream
    return out


def load(path: Path | None = None, known_domains: set[str] | None = None) -> dict[str, Stream]:
    with open(path or STREAMS_FILE, encoding="utf-8") as fh:
        return parse(yaml.safe_load(fh) or {}, known_domains)


def item_text(item: dict) -> str:
    """Title, takeaway, summary, statement and tags, lowercased, for keyword rules."""
    parts = [str(item.get(f) or "") for f in TEXT_FIELDS]
    parts += [str(t).replace("-", " ") for t in item.get("tags") or ()]
    return " ".join(parts).lower()


def classify(item: dict, stream: Stream) -> str | None:
    """The id of the first sub-category `item` (a pool entry or a claim) matches,
    or None when it is not in the stream."""
    domain = str(item.get("domain_id") or item.get("domain") or "")
    if not domain:
        return None
    text = None
    for sub in stream.subcategories:
        if domain in sub.domains:
            return sub.id
        if domain in sub.sources:
            text = item_text(item) if text is None else text
            if any(focus._has_phrase(text, kw) for kw in sub.keywords):
                return sub.id
    return None


def item_date(item: dict) -> str:
    """The finding's own date (common.best_date: published, else its month), or ""."""
    return str(c.best_date(item) or "")[:10]


def in_library(item: dict, now: datetime, days: int) -> bool:
    """True if a dated finding is inside the stream's library window
    (common.is_fresh: a month-only date counts from the month's last day).
    Undated findings stay out: a reading list should not grow on unknown ages."""
    if not item_date(item):
        return False
    when = now if now.tzinfo else now.replace(tzinfo=UTC)
    return c.is_fresh(item, days, when)


def _text_problems(where: str, value: object, cap: int) -> list[str]:
    """One plain line: a non-empty string, at most `cap` characters, no control,
    format (bidi, zero-width), line-break or unassigned characters."""
    if not isinstance(value, str) or not value.strip():
        return [f"{where} is empty or not text"]
    out = []
    if value != value.strip():
        out.append(f"{where} has leading or trailing space")
    if len(value) > cap:
        out.append(f"{where} is over {cap} characters")
    if any(unicodedata.category(ch) in UNSAFE_CATEGORIES for ch in value):
        out.append(f"{where} has a control, format or line-break character")
    return out


def _url_problems(where: str, value: object) -> list[str]:
    """An https URL that is safe in HTML and in a Markdown link: no whitespace, quote,
    angle bracket, backtick, backslash or parenthesis (efficiency_feed._url drops a link
    with one, so the URL would validate and then lose its link on the stream page), and
    no control, format (bidi, zero-width) or unassigned character."""
    if (
        not isinstance(value, str)
        or len(value) > URL_CAP
        or not RESOURCE_URL.fullmatch(value)
        or any(ch in "()" or unicodedata.category(ch) in UNSAFE_CATEGORIES for ch in value)
    ):
        return [f"{where} is not an https URL of at most {URL_CAP} characters"]
    return []


def url_key(url: str) -> str:
    """The form two URLs are compared in for uniqueness: host lowercased with no trailing
    dot, no trailing slash on the path, no fragment. Unlike common.normalize_url it keeps
    the path's case and the query, which can name a different page."""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower().rstrip(".")
    try:
        port = f":{parts.port}" if parts.port else ""
    except ValueError:  # a port past 65535: keep the raw text so two such URLs still differ
        port = ":" + parts.netloc.rpartition(":")[2]
    query = f"?{parts.query}" if parts.query else ""
    return f"{host}{port}{parts.path.rstrip('/')}{query}"


def _date_problems(where: str, value: object, today: date | None) -> tuple[list[str], date | None]:
    if not isinstance(value, str) or not DATE_FORMAT.fullmatch(value):
        return [f"{where} is not YYYY-MM-DD"], None
    try:
        when = date.fromisoformat(value)
    except ValueError:
        return [f"{where} is not a real date"], None
    if today is not None and when > today:
        return [f"{where} is in the future"], when
    return [], when


def _source_problems(where: str, sources: object) -> list[str]:
    if not isinstance(sources, list) or not 1 <= len(sources) <= MAX_SOURCES:
        return [f"{where} needs 1 to {MAX_SOURCES} sources"]
    out: list[str] = []
    for j, src in enumerate(sources):
        if not isinstance(src, dict) or set(src) != {"title", "url"}:
            out.append(f"{where}[{j}] must be exactly {{title, url}}")
            continue
        out += _text_problems(f"{where}[{j}].title", src["title"], SOURCE_TITLE_CAP)
        out += _url_problems(f"{where}[{j}].url", src["url"])
    return out


def _resource_problems(row: object, where: str, stream_ids: set[str], today: date | None) -> list[str]:
    if not isinstance(row, dict):
        return [f"{where} is not an object"]
    out = [f"{where} has no {k}" for k in RESOURCE_FIELDS if k not in row]
    out += [f"{where} has an unknown field {k!r}" for k in row if k not in RESOURCE_FIELDS]
    if out:
        return out
    rid = row["id"]
    if not isinstance(rid, str) or len(rid) > ID_CAP or not RESOURCE_ID.fullmatch(rid):
        out.append(f"{where}.id is not a kebab-case id of at most {ID_CAP} characters")
    for key, cap in RESOURCE_TEXT_CAPS.items():
        out += _text_problems(f"{where}.{key}", row[key], cap)
    if isinstance(row["title"], str) and len(row["title"].split()) > TITLE_WORDS:
        out.append(f"{where}.title is over {TITLE_WORDS} words")
    out += _url_problems(f"{where}.url", row["url"])
    if row["kind"] not in RESOURCE_KINDS:
        out.append(f"{where}.kind must be one of {', '.join(RESOURCE_KINDS)}")
    if not isinstance(row["stream"], str) or row["stream"] not in stream_ids:
        out.append(f"{where}.stream is not a stream in data/streams.yaml")
    added_problems, added = _date_problems(f"{where}.added", row["added"], today)
    checked_problems, checked = _date_problems(f"{where}.checked", row["checked"], today)
    out += added_problems + checked_problems
    if added and checked and checked < added:
        out.append(f"{where}.checked is before .added")
    return out + _source_problems(f"{where}.sources", row["sources"])


def validate_resources(doc: object, stream_ids: set[str], today: date | None = None) -> list[str]:
    """Every problem with a parsed data/resources.json, [] when it is sound. Pure: the
    stream ids and the date for the "not in the future" rule (`today`, skipped when
    None) come from the caller. https URLs only, unique ids and URLs, text one plain
    line within its cap, every field present and no other."""
    if not isinstance(doc, dict) or set(doc) != {"resources"} or not isinstance(doc["resources"], list):
        return ["resources.json must be an object with exactly one key, a `resources` list"]
    out: list[str] = []
    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    for i, row in enumerate(doc["resources"]):
        out += _resource_problems(row, f"resources[{i}]", stream_ids, today)
        if not isinstance(row, dict):
            continue
        for key, seen in (("id", seen_ids), ("url", seen_urls)):
            value = row.get(key)
            if not isinstance(value, str):
                continue
            try:
                norm = url_key(value) if key == "url" else value
            except ValueError:  # not a URL at all: its own problem is reported above
                norm = value
            if norm in seen:
                out.append(f"resources[{i}].{key} repeats an earlier resource")
            else:
                seen.add(norm)
    return out


def load_resources(
    path: Path | None = None, stream_ids: set[str] | None = None, today: date | None = None
) -> list[dict]:
    """The standing resources, validated; [] when the file does not exist (a sandbox, or
    no resource yet). Raises ValueError on a file that breaks `validate_resources`,
    so a bad file fails the render and the merge gate instead of drawing."""
    target = path or c.DATA_DIR / RESOURCES_NAME
    if not target.exists():
        return []
    try:
        doc = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"{RESOURCES_NAME}: unreadable ({exc})") from exc
    ids = set(load()) if stream_ids is None else stream_ids
    problems = validate_resources(doc, ids, today)
    if problems:
        raise ValueError(f"{RESOURCES_NAME}: " + "; ".join(problems[:5]))
    return doc["resources"]


def resource_rows(stream_id: str | None = None, path: Path | None = None) -> list[dict]:
    """The rows the site payload, the stream page and the JSON Feed carry: every field
    in a fixed order, newest `added` first then by id, optionally one stream's only.
    The merge gate recomputes this from the file and compares (eval_integrity)."""
    rows = [r for r in load_resources(path) if stream_id in (None, r["stream"])]
    rows.sort(key=lambda r: r["id"])
    rows.sort(key=lambda r: r["added"], reverse=True)
    return [
        {**{k: r[k] for k in RESOURCE_FIELDS if k != "sources"}, "sources": [dict(s) for s in r["sources"]]}
        for r in rows
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["check"]:
        try:
            rows = load_resources(today=c.utcnow().date())
        except ValueError as exc:
            print(exc)
            return 1
        print(f"{len(rows)} standing resources, all valid.")
        return 0
    if args[:1] != ["list"]:
        print("\n".join(__doc__.strip().splitlines()[-2:]))
        return 2
    for stream in load().values():
        print(f"{stream.id}: {stream.name} (library {stream.library_days} days)")
        for sub in stream.subcategories:
            rule = ", ".join(sub.domains) or "-"
            extra = f"; from {', '.join(sub.sources)} on {len(sub.keywords)} keywords" if sub.sources else ""
            print(f"  - {sub.id}: {sub.name} [domains: {rule}{extra}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
