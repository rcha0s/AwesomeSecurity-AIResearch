#!/usr/bin/env python3
"""
ingest_x_list.py — Stage the last 24 hours of Rohan's X list, local runner only.

Reads the list timeline through the Interceptor CLI, in its test browser profile
and its own managed tab group (`x_list.context`, `x_list.group`), so it never
touches the operator's active tab. It is read-only: the only Interceptor verbs
this module can invoke are in ALLOWED_VERBS, enforced in `build_command()`; it
never posts, likes, follows, replies or opens compose. Scrolling happens only
in its own tab (pinned with --tab), to load more of the list.

A status link's id is a snowflake: it carries the post's exact creation time.
Posts are dated by that, so a repost carries the original's time, and anything
older than `x_list.lookback_hours` (24, hard) or without a status id is dropped.
The list page's text shows no per-post URLs, so the `links` verb supplies them
and the page text supplies the words. Since 2026-12-22 X leaves the posts out of a
background tab's page text, so when the text holds none, each post is read from its
own `<article>` element (`query` for the refs, then `html` per ref). A read that
opens the page and finds no post says so loudly, and in the scan PR.

Each kept post is on-thesis (the taxonomy keyword hints, no excluded terms, not
on the news deny-list) and not already held (pools, archive, story ledger). A
post that links an article stages the article as the citation (`source_url`)
with the post as `tweet_url`; a post with no article stages its own text as
`raw_path`, like `add.py --text`, so the analysis session never fetches x.com.

`--collect` only reads the list into a gitignored 48h store (data/_x_list_seen.json,
or $X_LIST_SEEN); the scan-time run merges that store with a fresh read, because a
background tab loads only 5 to 10 posts per read. An optional launchd job runs it.

It also reads the X roster (data/x_roster.json): researchers and labs whose posts are worth
a look, whether or not they are on the list. Every collect run reads a few of them by search
into the same store, and asks X who posted pages this site published. An account that shared
`x_roster.promote_min_findings` such pages joins the roster at the next scan, by code. Likes
decide nothing: ranked by likes, X returns growth accounts (measured 2026-12-28). Nothing is
ever written to X: the roster is a file here, and Rohan's own list stays his.

Skips (exit 0, one "skipped" line) under CI/GITHUB_ACTIONS, when SCAN_RUNNER is
not `local`, and when Interceptor or its test profile is unavailable.

Usage:
    SCAN_RUNNER=local python scripts/ingest_x_list.py [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, fields, replace
from datetime import UTC, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote, urljoin, urlparse

import aggregate as agg
import common as c
import eval_recall as er
import ingest_curator_links as icl
import taxonomy as tx

SOURCE_ID = "x:list"
SOURCE_NAME = "X list"
TWITTER_EPOCH_MS = 1288834974657
# The only Interceptor verbs this module may run. Nothing here writes to X:
# no click, type, act, keys, eval, navigate. `tab` is further limited to `close`
# (its own tab), `scroll` to `down`, `query` to the post selector and `html` to
# one element ref.
ALLOWED_VERBS = frozenset({"open", "read", "links", "scroll", "tab", "query", "html"})
POST_CSS = "article:not(article article)"  # a repost and a quote nest an article
REF_RE = re.compile(r"e\d+")
SKIP_TAGS = {"script", "style", "svg", "button"}
BLOCK_TAGS = {"article", "br", "div", "li", "p"}
CALL_TIMEOUT_S = 90.0
READ_BUDGET_S = 180.0  # all the calls of one read together, so a hung browser can't hold a scan
CLOSE_TIMEOUT_S = 20.0  # closing our own tab is always tried, budget spent or not
BLIND = "opened the list but read no posts; X may have changed its page, or the browser hung"
SKIP_ENV = ("CI", "GITHUB_ACTIONS")
DEFAULTS = {
    "list_url": "https://x.com/i/lists/2115494675994071362",
    "lookback_hours": 24,
    "context": "interceptor-test",
    "group": "x-list",
    "open_timeout_ms": 25000,
    "max_scrolls": 6,
    "scroll_wait_s": 3.0,
    "source_rank": 60.0,
    "max_candidates": 40,
}
ROSTER_DEFAULTS = {
    "group": "x-search",  # never the list's group: `open` reuses a group's tab
    "max_handles": 60,
    "handles_per_search": 8,
    "roster_searches": 2,
    "finding_searches": 2,
    "finding_days": 14,
    "min_faves": 5,
    "promote_min_findings": 2,
    "evidence_days": 60,
    "max_adds_per_run": 3,
    "quiet_days": 90,
    "news_hosts": [],
}
AGE_RE = re.compile(r"^(\d+)([smhd])$")
DATE_RE = re.compile(r"^[A-Z][a-z]{2} \d{1,2}(, \d{4})?$")
HANDLE_RE = re.compile(r"^@(\w{1,15})$")
STATUS_RE = re.compile(r"^https://x\.com/(\w+)/status/(\d+)$")
NOISE = {"Show more", "Quote", "Pinned", "Replying to"}
FEED_END = (
    "Subscribe to Premium",
    "Who to follow",
    "Trending now",
    "What’s happening",
    "What's happening",
)
LIST_URL_RE = re.compile(r"^https://x\.com/i/lists/\d+$")
OPEN_FLAGS = {"--text-only", "--full", "--json"}  # plus `--timeout <int>`; never --activate
MIN_VERSION = (0, 16)
SEARCH_URL_RE = re.compile(
    r"^https://x\.com/search\?q=[A-Za-z0-9%._~-]+&src=typed_query&f=(live|top)$"
)
ROSTER_HANDLE_RE = re.compile(r"[A-Za-z0-9_]{1,15}")
UNPROVEN_RANK = 50.0  # an account code added: neutral, below the story lane's floor
SEEN_KEEP_HOURS = 48
SEEN_ENV = "X_LIST_SEEN"
OWN_HOSTS = ("x.com", "twitter.com", "twimg.com", "x.ai")
ECHO_RE = re.compile(r"^\[[0-9a-f]+\] → \S+\n?")


def pause(seconds: float) -> None:
    """time.sleep, looked up when called, so a test can replace it (as a default argument
    the real one was bound at import, and one test slept for 53 s)."""
    time.sleep(seconds)


class Skip(Exception):
    """A reason to skip the lane without failing the scan."""


@dataclass
class Post:
    handle: str
    age: str
    text: str
    status_id: str | None = None
    links: list[str] = field(default_factory=list)
    roster: bool = False  # read by a roster search, and not seen on the list itself


def settings() -> dict:
    """config.yaml `x_list`, over DEFAULTS."""
    cfg = (c.load_yaml(c.CONFIG_FILE) or {}).get("x_list") or {}
    return {**DEFAULTS, **cfg}


def check_runner(env: dict | None = None) -> None:
    """Raise Skip unless this is the local runner outside CI."""
    env = os.environ if env is None else env
    for name in SKIP_ENV:
        if env.get(name):
            raise Skip(f"{name} is set; the X lane never runs in CI or the cloud")
    if env.get("SCAN_RUNNER") != "local":
        raise Skip("SCAN_RUNNER is not 'local'; the X lane runs only on the local runner")


# --- Interceptor (read-only wrapper) ---------------------------------------
def check_open_args(args: list[str]) -> None:
    """`open` takes only the list URL and read flags; --activate (foreground) is refused."""
    if not args or not (LIST_URL_RE.match(args[0]) or SEARCH_URL_RE.fullmatch(args[0])):
        raise ValueError("open is limited to an https://x.com/i/lists/<id> or search URL")
    rest = args[1:]
    i = 0
    while i < len(rest):
        if rest[i] == "--activate":
            raise ValueError("open --activate is refused (never foreground the tab)")
        if rest[i] == "--timeout" and i + 1 < len(rest) and rest[i + 1].isdigit():
            i += 2
        elif rest[i] in OPEN_FLAGS:
            i += 1
        else:
            raise ValueError(f"open flag {rest[i]!r} is not allowed")


def check_version() -> None:
    """Skip unless the installed Interceptor is at least MIN_VERSION."""
    binary = shutil.which("interceptor")
    if binary is None:
        raise Skip("interceptor is not installed")
    try:
        res = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=20)
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise Skip(f"interceptor --version failed: {type(exc).__name__}") from exc
    m = re.search(r"(\d+)\.(\d+)", res.stdout)
    if res.returncode != 0 or not m or (int(m.group(1)), int(m.group(2))) < MIN_VERSION:
        floor = ".".join(map(str, MIN_VERSION))
        raise Skip(f"interceptor {floor} or newer is required: {res.stdout.strip()[:40]!r}")


def build_command(verb: str, args: list[str], cfg: dict, tab: str | None) -> list[str]:
    """The argv for one allowed Interceptor call; ValueError for anything else."""
    if verb not in ALLOWED_VERBS:
        raise ValueError(f"interceptor verb {verb!r} is not allowed (read-only lane)")
    if verb == "open":
        check_open_args(args)
    if verb == "scroll" and args != ["down"]:
        raise ValueError("scroll is limited to `scroll down`")
    if verb == "tab" and args != ["close"]:
        raise ValueError("tab is limited to `tab close` (own tab)")
    if verb == "query" and args != [POST_CSS, "--json"]:
        raise ValueError("query is limited to the list's posts")
    if verb == "html" and not (len(args) == 1 and REF_RE.fullmatch(args[0])):
        raise ValueError("html is limited to one element ref")
    if verb != "open" and not tab:
        raise ValueError(f"{verb} must name our own tab (--tab)")
    cmd = ["interceptor", verb, *args, "--context", cfg["context"], "--group", cfg["group"]]
    if tab:
        cmd += ["--tab", tab]
    return cmd


def interceptor(verb: str, args: list[str], cfg: dict, tab: str | None = None) -> str:
    """Run one allowed verb; return stdout minus the request echo line."""
    cmd = build_command(verb, args, cfg, tab)
    binary = shutil.which("interceptor")
    if binary is None:
        raise Skip("interceptor is not installed")
    left = float(cfg.get("deadline", math.inf)) - time.monotonic()
    timeout = CLOSE_TIMEOUT_S if verb == "tab" else min(CALL_TIMEOUT_S, left)
    if timeout <= 0:
        raise Skip(f"the {READ_BUDGET_S:.0f} s read budget is spent")
    try:
        res = subprocess.run(
            [binary, *cmd[1:]], capture_output=True, text=True, timeout=timeout, check=False
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        raise Skip(f"interceptor {verb} failed: {type(exc).__name__}") from exc
    out = ECHO_RE.sub("", res.stdout.strip())
    out = "\n".join(ln for ln in out.splitlines() if not ln.startswith("warning:"))
    if res.returncode != 0 or out.startswith("error"):
        raise Skip(f"interceptor {verb} unavailable: {(out or res.stderr)[:120]!r}")
    return out


def parse_open(out: str) -> tuple[str, str]:
    """(tab id, page text) from `open --json` (data.tabId, data.text); else the
    first line only (`Tab: <id> | <url>`) with the rest as text. Never searches
    the page text for a tab id."""
    if out.lstrip().startswith("{"):
        try:
            data = json.loads(out).get("data") or {}
        except ValueError:
            data = {}
        tab = data.get("tabId")
        if isinstance(tab, int) and not isinstance(tab, bool):
            return str(tab), str(data.get("text") or "")
    first, _, rest = out.partition("\n")
    m = re.match(r"Tab: (\d+) \|", first)
    if not m:
        raise Skip("interceptor open returned no tab id")
    return m.group(1), rest


def open_list(cfg: dict) -> tuple[str, str]:
    """Open the list in the managed group; return (tab id, page text)."""
    args = [cfg["list_url"], "--text-only", "--full", "--json"]
    args += ["--timeout", str(int(cfg["open_timeout_ms"]))]
    return parse_open(interceptor("open", args, cfg))


def read_links(cfg: dict, tab: str) -> list[dict]:
    out = interceptor("links", ["--json"], cfg, tab)
    try:
        data = json.loads(out[out.index("{") :]).get("data") or []
    except ValueError:
        return []
    return [x for x in data if isinstance(x, dict) and x.get("href")]


# --- Parsing ---------------------------------------------------------------
def is_age(line: str) -> bool:
    return bool(AGE_RE.match(line) or DATE_RE.match(line))


def find_headers(lines: list[str]) -> list[int]:
    """Index of each post header's `@handle` line: handle, `·`, then an age."""
    return [
        i
        for i in range(len(lines) - 2)
        if HANDLE_RE.match(lines[i]) and lines[i + 1] == "·" and is_age(lines[i + 2])
    ]


def feed_lines(text: str) -> list[str]:
    lines = [ln.strip() for ln in text.splitlines()]
    for i, ln in enumerate(lines):
        if ln in FEED_END:
            return lines[:i]
    return lines


def body_of(lines: list[str]) -> str:
    body = [ln for ln in lines if ln and ln not in NOISE]
    while body and re.fullmatch(r"[\d.,]+[KM]?", body[-1]):
        body.pop()  # the reply/repost/like/view counters
    return "\n".join(body).strip()


def parse_posts(text: str) -> list[Post]:
    """Posts in page order. A quoted post folds into its parent's text."""
    lines = feed_lines(text)
    heads = find_headers(lines)
    posts: list[Post] = []
    for n, h in enumerate(heads):
        start = h + 3
        # The next post's name line (and a "X reposted" line) sit before its handle.
        end = heads[n + 1] - 1 if n + 1 < len(heads) else len(lines)
        if n + 1 < len(heads) and end > 0 and lines[end - 1].endswith("reposted"):
            end -= 1
        quoted = h >= 2 and lines[h - 2] == "Quote"
        piece = body_of(lines[start : max(start, end)])
        match = HANDLE_RE.match(lines[h])
        handle, age = (match.group(1) if match else ""), lines[h + 2]
        if quoted and posts:
            posts[-1].text += f"\n[quoting @{handle}] {piece}"
        else:
            posts.append(Post(handle, age, piece))
    return posts


def external(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    if urlparse(url).scheme not in ("http", "https") or not host:
        return False
    if host == "t.co":
        return True
    return not any(host == h or host.endswith("." + h) for h in OWN_HOSTS)


def attach_links(posts: list[Post], links: list[dict]) -> None:
    """Give each post its status id and external links from the `links` list.
    A post's time link is `/<handle>/status/<id>` with the age as its text; the
    external links that follow, until the next post's time link, are its own."""
    stamps = [
        (i, m.group(1), m.group(2), link.get("text") or "")
        for i, link in enumerate(links)
        if (m := STATUS_RE.match(link["href"])) and is_age(link.get("text") or "")
    ]
    ends = [s[0] for s in stamps[1:]] + [len(links)]
    cursor = 0
    for post in posts:
        for k in range(cursor, len(stamps)):
            idx, handle, sid, age = stamps[k]
            if handle.lower() == post.handle.lower() and age == post.age:
                post.status_id = sid
                post.links = [
                    link["href"] for link in links[idx + 1 : ends[k]] if external(link["href"])
                ]
                cursor = k + 1
                break


class ArticleParser(HTMLParser):
    """The visible text of one post element, and each link with where it starts."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.links: list[tuple[str, str, int]] = []  # href, text, index into parts
        self.skip = 0
        self.open_links: list[tuple[str, int]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in SKIP_TAGS:
            self.skip += 1
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")
        elif tag == "a":
            self.open_links.append((dict(attrs).get("href") or "", len(self.parts)))

    def handle_endtag(self, tag: str) -> None:
        if tag in SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")
        elif tag == "a" and self.open_links:
            href, start = self.open_links.pop()
            text = "".join(self.parts[start:]).strip()
            self.links.append((href, text, start))

    def handle_data(self, data: str) -> None:
        if not self.skip:
            self.parts.append(data)


def parse_article(html: str) -> Post | None:
    """One post from its element: the first time link names the author and the id,
    and the words after it are the post's. A quoted post starts at a link to another
    status that has no text (X's card, 2026-12) or an age; the post's links end there,
    as in attach_links."""
    page = ArticleParser()
    page.feed(html)
    links = [(urljoin("https://x.com/", href), text, at) for href, text, at in page.links]
    stamps = [(m, text, at) for href, text, at in links if (m := STATUS_RE.match(href))]
    head, age, start = next((s for s in stamps if s[1]), (None, "", 0))
    if head is None or any(at <= start and m[2] != head[2] for m, _, at in stamps):
        return None  # an earlier link to another post: whose words these are is unclear
    end = len(page.parts) + 1
    for m, text, at in reversed(stamps):
        if at > start and m[2] != head[2] and (not text or is_age(text)):
            page.parts[at : at + bool(text)] = [f"\n[quoting @{m[1]}]\n"]
            end = at
    lines = [ln.strip() for ln in "".join(page.parts[start:]).splitlines()]
    lines = lines[lines.index(age) + 1 :] if age in lines else lines
    out = [href for href, _, at in links if start < at < end and external(href)]
    return Post(head.group(1), age, body_of(lines), head.group(2), list(dict.fromkeys(out)))


def read_articles(cfg: dict, tab: str) -> list[Post]:
    """Each post on the page, read from its own element (works in a background tab).
    A post that can't be read is left out; it never costs the others. A lookup that
    fails raises Skip, so it is reported and never reads as "nothing new"."""
    out = interceptor("query", [POST_CSS, "--json"], cfg, tab)
    try:
        found = json.loads(out[out.index("{") :])["data"]["elements"]
        refs = [str(e["ref"]) for e in found]
    except (ValueError, KeyError, TypeError) as exc:
        raise Skip(f"unreadable query reply: {type(exc).__name__}") from exc
    posts: list[Post] = []
    for ref in filter(REF_RE.fullmatch, refs):
        try:
            post = parse_article(interceptor("html", [ref], cfg, tab))
        except (Skip, ValueError):  # unreadable, or a link no URL parser accepts
            continue
        if post:
            posts.append(post)
    return posts


def snowflake_time(status_id: str) -> datetime:
    return datetime.fromtimestamp(((int(status_id) >> 22) + TWITTER_EPOCH_MS) / 1000, tz=UTC)


# --- Selection and staging -------------------------------------------------
def resolve_tco(url: str, timeout: float = 10.0) -> str | None:
    """Expand a t.co link by reading its redirect, without following it."""

    class NoFollow(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):  # noqa: ANN002, ANN003
            return None

    opener = urllib.request.build_opener(NoFollow)
    try:
        opener.open(urllib.request.Request(url, method="HEAD"), timeout=timeout)
    except urllib.error.HTTPError as err:
        loc = err.headers.get("Location")
        return loc if loc and loc.startswith(("http://", "https://")) else None
    except (urllib.error.URLError, OSError, ValueError):
        return None
    return None


def article_for(post: Post, resolve: Callable[[str], str | None]) -> str | None:
    """The first linked article (non-X host, t.co expanded), else None."""
    for href in post.links:
        url = resolve(href) if (urlparse(href).hostname or "") == "t.co" else href
        if url and external(url) and urlparse(url).hostname != "t.co":
            return c.clean_source_url(url)
    return None


def tweet_url(post: Post) -> str:
    return f"https://x.com/{post.handle}/status/{post.status_id}"


def title_of(post: Post) -> str:
    first = " ".join(post.text.split("\n")[0].split()) or "(media post)"
    return f"@{post.handle}: {first[:110]}"


def reject(post: Post, cutoff: datetime, tax: tx.Taxonomy) -> str | None:
    """Why a post is not staged, else None. Undated posts are dropped."""
    if not post.status_id:
        return "undated"
    if snowflake_time(post.status_id) < cutoff:
        return "too-old"
    if "Replying to" in post.text[:40] or post.text.startswith("@"):
        return "reply"
    item = {"title": title_of(post), "text": post.text}
    if not er.on_thesis(item, tax):
        return "off-thesis"
    if c.news_denylist_hit({"title": item["title"], "summary": post.text}):
        return "denylist"
    return None


def candidate(post: Post, article: str | None, rules: dict, cfg: dict) -> dict:
    when = snowflake_time(post.status_id or "0")
    title = title_of(post)
    page = tweet_url(post)
    url = article or page
    cand_id = c.make_id(title, c.normalize_url(url))
    unproven = post.roster and post.handle.lower() not in cfg.get("vouched", ())
    blob = f"{title} {post.text}"
    return {
        "id": cand_id,
        "discovered_via": "x-roster" if unproven else "x-list",
        "title": title,
        "source_name": SOURCE_NAME,
        "source_type": "X list post",
        "source_url": url,
        "article_url": article,
        "tweet_url": page,
        "author": f"@{post.handle}",
        "published": when.date().isoformat(),
        "date": when.strftime("%Y-%m"),
        "x_posted_at": when.replace(microsecond=0).isoformat(),
        "excerpt": c.clean_summary(post.text, 320),
        "raw_path": None if article else c.write_raw(cand_id, post.text),
        **agg.guess_fields(blob, icl.label_for(blob, rules, tx.get()), rules),
        "source_id": "x-roster:posts" if unproven else SOURCE_ID,
        "source_rank": min(float(cfg["source_rank"]), UNPROVEN_RANK if unproven else 100.0),
        "source_topics": ["ai-security", "product-security", "ai-research"],
        "retrieved_at": c.utcnow_iso(),
    }


def is_held(post: Post, article: str | None, keys: set[str], titles: list[str]) -> bool:
    if icl.url_key(article or tweet_url(post)) in keys:
        return True
    return any(c.title_similar(title_of(post), t) for t in titles if t)


def select(posts: list[Post], cfg: dict, rules: dict, resolve: Callable, dry: bool) -> dict:
    """Filter posts into {"candidates", "counts"}. `dry` writes no raw text."""
    cutoff = c.utcnow() - timedelta(hours=float(cfg["lookback_hours"]))
    tax = tx.get()
    keys, titles = icl.held()
    counts: dict[str, int] = {"read": len(posts)}
    out: list[dict] = []
    for post in posts:
        why = reject(post, cutoff, tax)
        article = None if why else article_for(post, resolve)
        if why is None and is_held(post, article, keys, titles):
            why = "held"
        if why is None and len(out) >= int(cfg["max_candidates"]):
            why = "over-cap"
        counts[why or "kept"] = counts.get(why or "kept", 0) + 1
        if why:
            continue
        keys.add(icl.url_key(article or tweet_url(post)))
        titles.append(title_of(post))
        cand = candidate(post, article, rules, cfg)
        if dry and cand["raw_path"]:
            (c.ROOT / cand["raw_path"]).unlink(missing_ok=True)
        out.append(cand)
    return {"candidates": out, "counts": counts}


# --- Collection ------------------------------------------------------------
def snapshot(cfg: dict, tab: str, text: str) -> list[Post]:
    posts = parse_posts(text)
    attach_links(posts, read_links(cfg, tab))
    return posts or read_articles(cfg, tab)


def read_text(cfg: dict, tab: str) -> str:
    return interceptor("read", ["--text-only", "--full"], cfg, tab)


def read_list_posts(
    cfg: dict, since: datetime, sleep: Callable[[float], None] = pause
) -> list[Post]:
    """THE reader boundary: posts of the list, newest window first, as Post
    objects with a status id. Everything after it (date and thesis filters,
    staging, dedup) consumes only this, so an API reader can replace this
    function. This one reads the list: scroll within our own tab until a post older than the
    lookback shows (or max_scrolls), and return every distinct dated post. X
    keeps only the visible posts in the page, so each pass is merged by id.
    A call that fails or runs out of budget ends the read; what was read is kept."""
    cfg = {**cfg, "deadline": time.monotonic() + READ_BUDGET_S}
    tab, text = open_list(cfg)
    cutoff = since
    seen: dict[str, Post] = {}
    try:
        posts = snapshot(cfg, tab, text)
        if not posts:  # an empty render: let the timeline load, read once more
            sleep(float(cfg["scroll_wait_s"]) + 2)
            posts = snapshot(cfg, tab, read_text(cfg, tab))
        for _ in range(int(cfg["max_scrolls"]) + 1):
            before = len(seen)
            for p in posts:
                if p.status_id:
                    seen.setdefault(p.status_id, p)
            # Done at a post past the lookback, or when a scroll loads nothing new
            # (the list's end, or a background tab that does not load more).
            if any(snowflake_time(i) < cutoff for i in seen) or (before and len(seen) == before):
                break
            interceptor("scroll", ["down"], cfg, tab)
            sleep(float(cfg["scroll_wait_s"]))
            posts = snapshot(cfg, tab, read_text(cfg, tab))
    except Skip as why:
        print(f"X list: read cut short ({why}); keeping {len(seen)} post(s)")
    finally:
        try:
            interceptor("tab", ["close"], cfg, tab)
        except Skip:
            pass
    return list(seen.values())


# --- The roster: who to read besides the list --------------------------------
def roster_settings() -> dict:
    """config.yaml `x_roster`, over ROSTER_DEFAULTS."""
    return {**ROSTER_DEFAULTS, **((c.load_yaml(c.CONFIG_FILE) or {}).get("x_roster") or {})}


def roster_path() -> Path:
    return c.DATA_DIR / "x_roster.json"


def valid_handle(value: object) -> bool:
    return isinstance(value, str) and bool(ROSTER_HANDLE_RE.fullmatch(value))


def roster_file() -> dict:
    """data/x_roster.json as it is: {"accounts": [...], "removed": [handles]}. Raises on
    broken JSON, so a file nobody can read is never overwritten."""
    data = c.load_json(roster_path(), default={}) or {}
    data = data if isinstance(data, dict) else {}
    lists = {k: v if isinstance(v := data.get(k), list) else [] for k in ("accounts", "removed")}
    return {**data, **lists}


def load_roster(conf: dict) -> list[dict]:
    """The accounts to read, capped and each once: a handle goes into a search URL, so
    anything that is not a plain handle is ignored."""
    good: dict[str, dict] = {}
    data = roster_file()
    gone = {str(h).lower().lstrip("@") for h in data["removed"]}
    for row in data["accounts"]:
        if not isinstance(row, dict) or not valid_handle(row.get("handle")):
            continue
        if row["handle"].lower() not in gone:
            good.setdefault(row["handle"].lower(), row)
    return list(good.values())[: int(conf["max_handles"])]


def vouched() -> frozenset[str]:
    """Roster accounts a person chose. Anyone can earn a place from code by posting two
    links, so every other roster post gets no more trust than an unknown site (`candidate`),
    and so does one whose account has left the file, or a file nobody can read."""
    try:
        rows = roster_file()["accounts"]
    except (OSError, ValueError):
        rows = []
    return frozenset(
        str(r.get("handle")).lower()
        for r in rows
        if isinstance(r, dict) and r.get("by") in ("seed", "hand")
    )


def authors_path() -> Path:
    """Who shared what: beside the seen store, so the 3-hourly job and the scan share it."""
    return seen_path().with_name("_x_authors.json")


def load_authors() -> dict:
    """{"asked": {page: when}, "shares": {handle: {"handle", "pages": {page: day}}}}. It is
    a cache: whatever cannot be read is dropped, never raised."""
    try:
        data = c.load_json(authors_path(), default={}) or {}
    except (OSError, ValueError):
        print("X roster: WARNING the share record was unreadable; starting it again")
        data = {}
    data = data if isinstance(data, dict) else {}
    asked, shares = data.get("asked"), data.get("shares")
    good = {
        k: r
        for k, r in (shares.items() if isinstance(shares, dict) else ())
        if isinstance(r, dict)
        and valid_handle(r.get("handle"))
        and isinstance(r.get("pages"), dict)
    }
    return {"asked": asked if isinstance(asked, dict) else {}, "shares": good}


def save_authors(book: dict) -> None:
    """In one step, so the scan never reads half a file."""
    path = authors_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(f".{os.getpid()}.tmp")
    c.save_json(part, book)
    os.replace(part, path)


def search_posts(
    query: str, tab_kind: str, cfg: dict, sleep: Callable[[float], None], retry: bool = False
) -> list[Post]:
    """The first screen of one X search, read like the list: own tab, closed after."""
    url = f"https://x.com/search?q={quote(query, safe='')}&src=typed_query&f={tab_kind}"
    args = [url, "--text-only", "--json", "--timeout", str(int(cfg["open_timeout_ms"]))]
    tab, _ = parse_open(interceptor("open", args, cfg))
    try:
        sleep(float(cfg["scroll_wait_s"]) + 1)
        posts = read_articles(cfg, tab)
        if not posts and retry:  # a slow render and an empty result look the same
            sleep(float(cfg["scroll_wait_s"]) + 2)
            posts = read_articles(cfg, tab)
        return posts
    finally:
        try:
            interceptor("tab", ["close"], cfg, tab)
        except Skip:
            pass


def read_roster(cfg: dict, conf: dict, now: datetime, sleep: Callable = pause) -> list[Post]:
    """New posts by the next few groups of roster accounts. The hour picks the groups, so
    every account is read several times inside the 24h window and no cursor can be lost."""
    handles = [r["handle"] for r in load_roster(conf)]
    size = int(conf["handles_per_search"])
    groups = [handles[i : i + size] for i in range(0, len(handles), size)]
    per_run = min(int(conf["roster_searches"]), len(groups))
    start = int(now.timestamp() // 10800) * per_run
    since = (now - timedelta(hours=float(cfg["lookback_hours"]))).date().isoformat()
    out: list[Post] = []
    read = 0
    for n in range(per_run):
        group = groups[(start + n) % len(groups)]
        who = " OR ".join(f"from:{h}" for h in group)
        query = f"({who}) min_faves:{int(conf['min_faves'])} since:{since} -filter:replies"
        names = {h.lower() for h in group}  # an ad or a stray post is by someone else
        try:
            posts = search_posts(query, "live", cfg, sleep, True)
        except Skip as why:  # one group's failure never costs another's posts
            print(f"X roster: a search failed ({why})")
            continue
        read += len(posts)
        out += [replace(p, roster=True) for p in posts if p.handle.lower() in names]
    if per_run and not read:
        print(f"X roster: WARNING {per_run} search(es) read no post; X may have changed its page")
    return out


def askable(url: str, news: tuple[str, ...]) -> bool:
    """A page worth asking about, whose key cannot break out of the quoted search term."""
    try:
        return external(url) and not icl.host_in(url, news) and not re.search(r'["\s\\]', url)
    except ValueError:  # a URL no parser accepts
        return False


def published_pages(conf: dict, now: datetime) -> list[str]:
    """Keys of the pages behind recent vetted findings, newest first (never a held row).
    Not a news outlet's page: thousands share those, and that says nothing about them."""
    site = c.load_config()
    news = tuple(conf["news_hosts"])
    since = (now - timedelta(days=int(conf["finding_days"]))).date().isoformat()
    rows = [
        e
        for topic in c.TOPICS
        for e in c.load_pool(topic).get("entries", [])
        if c.is_curated(e, site) and str(e.get("published") or "") >= since
    ]
    rows.sort(key=lambda e: str(e.get("published")), reverse=True)
    links = [str(e.get("article_url") or e.get("source_url") or "") for e in rows]
    return list(dict.fromkeys(icl.url_key(u) for u in links if askable(u, news)))


def find_sharers(
    cfg: dict, conf: dict, now: datetime, resolve: Callable, sleep: Callable = pause
) -> int:
    """Ask X who posted the pages this site published, least recently asked first, and
    record each author whose own post really links the page (an ad or a quote does not)."""
    book = load_authors()
    pages = sorted(published_pages(conf, now), key=lambda k: str(book["asked"].get(k) or ""))
    found = 0
    for key in pages[: int(conf["finding_searches"])]:
        if time.monotonic() >= float(cfg.get("deadline", math.inf)):
            print("X roster: out of time before every page was asked about")
            break  # not marked as asked, so these go first next run
        book["asked"][key] = now.isoformat()  # before asking: a page that fails waits its turn
        query = f'url:"{key}" min_faves:{int(conf["min_faves"])}'
        try:
            posts = search_posts(query, "top", cfg, sleep)
        except Skip as why:
            print(f"X roster: a search failed ({why})")
            posts = []
        for p in posts:
            links = [resolve(u) if urlparse(u).hostname == "t.co" else u for u in p.links]
            if not p.status_id or key not in {icl.url_key(u) for u in links if u}:
                continue
            row = book["shares"].setdefault(p.handle.lower(), {"handle": p.handle, "pages": {}})
            row["pages"].setdefault(key, snowflake_time(p.status_id).date().isoformat())
            found += 1
        save_authors(book)
    return found


def update_roster(conf: dict, now: datetime) -> list[str]:
    """Add accounts that shared enough published pages, most first; drop an account code
    added that has shared none for `quiet_days`. Every other row is left as it is, one in
    `removed` never comes back, and nothing is written when nobody joins or leaves."""
    today = now.date().isoformat()
    since = (now - timedelta(days=int(conf["evidence_days"]))).date().isoformat()
    quiet = (now - timedelta(days=int(conf["quiet_days"]))).date().isoformat()
    data, shares = roster_file(), load_authors()["shares"]
    rows, notes = [], []
    for row in data["accounts"]:
        if isinstance(row, dict) and row.get("by") == "code":
            pages = (shares.get(str(row.get("handle")).lower()) or {}).get("pages") or {}
            if max([str(row.get("last_share") or ""), str(row.get("added") or ""), *map(str, pages.values())]) < quiet:  # fmt: skip
                notes.append(f"dropped @{row.get('handle')}: shared nothing we published in {conf['quiet_days']} days")  # fmt: skip
                continue
        rows.append(row)
    have = {str(r.get("handle")).lower() for r in rows if isinstance(r, dict)}
    have |= {str(h).lower().lstrip("@") for h in data["removed"]}
    ready = []
    for person in shares.values():
        pages = sorted(k for k, day in person["pages"].items() if str(day) >= since)
        if person["handle"].lower() not in have and len(pages) >= int(conf["promote_min_findings"]):
            last = max(map(str, person["pages"].values()))
            ready.append((-len(pages), person["handle"], pages, last))
    room = min(int(conf["max_adds_per_run"]), int(conf["max_handles"]) - len(rows))
    for count, handle, pages, last in sorted(ready)[: max(room, 0)]:
        rows.append({"handle": handle, "by": "code", "added": today, "last_share": last, "why": f"shared {-count} pages this site published", "pages": pages[:5]})  # fmt: skip
        notes.append(f"added @{handle}: shared {-count} pages this site published")
    if notes:
        c.save_json(roster_path(), {**data, "accounts": rows})
    return notes


def refresh_roster(now: datetime) -> None:
    """A scan's roster step, after its posts are staged: nothing here can cost them. A
    backfill skips it (its PRs sit open beside the daily ones)."""
    if c.backfill_window():
        return
    try:
        for note in update_roster(roster_settings(), now):
            print(f"X roster: {note}")
    except Exception as exc:  # noqa: BLE001 - optional step
        print(f"X roster: WARNING not updated ({type(exc).__name__}: {exc})")


def collect_roster(cfg: dict, now: datetime) -> list[Post]:
    """The roster half of a collect run. Its failure never costs the list's posts."""
    conf = roster_settings()
    cfg = {**cfg, "group": conf["group"], "deadline": time.monotonic() + READ_BUDGET_S}
    posts: list[Post] = []
    try:
        posts = read_roster(cfg, conf, now)
        shares = find_sharers(cfg, conf, now, resolve_tco)
        print(f"X roster: {len(posts)} post(s) read; {shares} share(s) of published pages found")
    except Exception as exc:  # noqa: BLE001 - optional half of the run
        print(f"X roster: WARNING cut short ({type(exc).__name__}: {exc})")
    return posts


def seen_path() -> Path:
    return Path(os.environ.get(SEEN_ENV) or c.DATA_DIR / "_x_list_seen.json")


def load_seen() -> list[Post]:
    rows = c.load_json(seen_path(), default=[]) or []
    known = {f.name for f in fields(Post)}  # a newer or older run may have written the store
    rows = [r for r in rows if isinstance(r, dict) and r.get("status_id")]
    return [Post(**{k: v for k, v in r.items() if k in known}) for r in rows]


def merge_posts(*groups: list[Post]) -> list[Post]:
    """Union of post lists by status id; the first group to hold an id wins. A post seen on
    the list anywhere counts as the list's."""
    out: dict[str, Post] = {}
    for group in groups:
        for p in group:
            if p.status_id:
                had = out.setdefault(p.status_id, p)
                if had.roster and not p.roster:
                    out[p.status_id] = replace(had, roster=False)
    return list(out.values())


def upsert_seen(fresh: list[Post], now: datetime) -> list[Post]:
    """Merge `fresh` into the store, drop rows older than SEEN_KEEP_HOURS, save."""
    keep_from = now - timedelta(hours=SEEN_KEEP_HOURS)
    posts = [
        p
        for p in merge_posts(fresh, load_seen())
        if snowflake_time(p.status_id or "0") >= keep_from
    ]
    path = seen_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([asdict(p) for p in posts], indent=1), encoding="utf-8")
    return posts


def note_blind(dry: bool) -> None:
    """Say that the page opened but held no readable post: in the log always, and
    in the scan PR's body when this is a scan (four days of silent zeros, 2026-12)."""
    print(f"X list: WARNING {BLIND}")
    if not dry:
        (c.DATA_DIR / "_scan_lane_outcomes.md").write_text(
            f"- X list: {BLIND}.\n", encoding="utf-8"
        )


def report(result: dict) -> None:
    print("X list: " + ", ".join(f"{k}={v}" for k, v in result["counts"].items()))
    for cand in result["candidates"]:
        print(f"   {cand['x_posted_at']} {cand['title'][:90]}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--dry-run", action="store_true", help="print, write nothing")
    ap.add_argument(
        "--collect", action="store_true", help="only read the list into the 48h seen store"
    )
    args = ap.parse_args(argv)
    now = c.utcnow()
    fresh: list[Post] = []
    try:
        check_runner()
        cfg = settings()
        try:
            check_version()
            fresh = read_list_posts(cfg, now - timedelta(hours=float(cfg["lookback_hours"])))
            if not fresh:
                note_blind(args.dry_run or args.collect)
        except Skip as why:
            if args.collect or not load_seen():
                raise
            print(f"X list: fresh read skipped ({why}); using the seen store")
    except Skip as why:
        print(f"X list: skipped ({why})")
        return 0
    if args.collect:
        fresh = merge_posts(fresh, collect_roster(cfg, now))
        print(f"X list: collected {len(fresh)} post(s); {len(upsert_seen(fresh, now))} held")
        return 0
    posts = merge_posts(fresh, load_seen())
    rules = c.load_yaml(c.SOURCES_FILE)["classification"]
    cfg = {**cfg, "vouched": vouched()}
    result = select(posts, cfg, rules, resolve_tco, args.dry_run)
    report(result)
    if args.dry_run:
        return 0
    upsert_seen(fresh, now)
    added = c.add_candidates(result["candidates"], max_age=2)
    print(f"Staged {len(added)} new candidate(s) in {c.CANDIDATES_FILE.name}.")
    refresh_roster(now)
    return 0


if __name__ == "__main__":
    sys.exit(main())
