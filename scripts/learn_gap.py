#!/usr/bin/env python3
"""
learn_gap.py - the weekly list's gap sweep: what the daily scan does not hold (ISA F13).

The daily pipeline reads what its registered sources publish. Three things it leaves out on
purpose or by reach: arXiv preprints without a quality signal (the paper gate drops them),
Hacker News threads below its velocity floor, and vendor advisories, news and newsletter
posts on sites that are on no registered feed. This sweep pulls all three for the last
`learning.weekly.days` days with keyless, dated public searches (arXiv, Hacker News, Google
News RSS), keeps what matches the AI-security terms, and drops everything the pools, the
archive or the story ledger already hold (by URL, arXiv id, or near-identical title). What is
left is "not in the pipeline yet": a candidate to read, not a vetted finding.

No model, no spend: about 30 public requests a week. Every field is the API's own (title,
link, date, points, the publisher, the abstract's first sentence). A failure of any source is
reported, never raised: the weekly list still builds. A Google News link is a redirect to the
publisher's page, which is the one thing here that is not the publisher's own URL.
"""

from __future__ import annotations

import hashlib
import re
import time
import urllib.parse
from collections.abc import Callable
from datetime import datetime, timedelta
from html.parser import HTMLParser

import common as c
import ingest_conferences as conf
import ingest_hn as hn

ARXIV_CATS = "(cat:cs.CR OR cat:cs.AI OR cat:cs.LG OR cat:cs.CL)"
ARXIV_ID = re.compile(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", re.I)
GAP_DEFAULTS = {
    "gap_terms": [
        "prompt injection",
        "jailbreak",
        "agent security",
        "MCP",
        "backdoor",
        "data poisoning",
        "red teaming",
        "model supply chain",
        "guardrail",
        "tool poisoning",
    ],
    "gap_max": 16,
    "gap_news": True,
    # Weekly roundups written by people who read the week's AI-security news. The paragraphs
    # of the last `gap_roundup_max_posts` posts that carry an outbound link and name both an
    # AI word and a security word become candidates, linked to the publisher's own page.
    # Found by measurement (2026-11-29): a model web search named seven items for the week,
    # the free sources found none of six, and Hackaday's roundup alone held four of them.
    "gap_roundups": [
        {
            # The category feed, not the tag feed: the tag feed lagged by a week (the
            # 2026-11-27 post was missing from it and present here).
            "name": "Hackaday: This Week in Security",
            "feed": "https://hackaday.com/category/security-hacks/feed/",
            "title_re": "this week in security",
        },
        {
            # Its review links to Help Net's own articles, so own-site links count here.
            "name": "Help Net Security: Week in review",
            "feed": "https://www.helpnetsecurity.com/feed/",
            "title_re": "week in review",
            "own_links": True,
        },
    ],
    "gap_roundup_max_posts": 2,
    "gap_arxiv_per_term": 25,
    "gap_hn_min_points": 40,
    # Stop issuing requests after this many seconds: a hung source must not stall the scan
    # (each request can wait 30 to 45 s, so 40 of them could run for half an hour).
    "gap_time_cap_s": 150,
}
Fetch = Callable[..., list]


def gap_settings(cfg: dict) -> dict:
    out = {**GAP_DEFAULTS, **{k: v for k, v in cfg.items() if k in GAP_DEFAULTS}}
    out["gap_terms"] = [str(t) for t in out["gap_terms"]]
    for key in (
        "gap_max",
        "gap_arxiv_per_term",
        "gap_hn_min_points",
        "gap_time_cap_s",
        "gap_roundup_max_posts",
    ):
        out[key] = int(out[key])
    out["gap_news"] = bool(out["gap_news"])
    out["gap_roundups"] = [r for r in out["gap_roundups"] if _valid_roundup(r)]
    return out


def _valid_roundup(spec: object) -> bool:
    """A usable roundup spec: name, https feed and a title regex that compiles (a bad one
    would otherwise fail silently inside the fetch)."""
    if not isinstance(spec, dict):
        return False
    if not all(str(spec.get(k) or "").strip() for k in ("name", "feed", "title_re")):
        return False
    if not str(spec["feed"]).startswith("https://"):
        return False
    try:
        re.compile(str(spec["title_re"]))
    except re.error:
        return False
    return True


NEWS_RSS = "https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
TOKEN = re.compile(r"[a-z0-9]+")


def tokens(title: str) -> frozenset[str]:
    return frozenset(t for t in TOKEN.findall(str(title).lower()) if len(t) > 2)


TITLE_MIN_TOKENS = 4  # shorter titles overlap by chance ("CISA adds X flaw to KEV exploited")
TITLE_THRESHOLD = 0.75


def title_known(
    title: str, known: list[frozenset[str]], threshold: float = TITLE_THRESHOLD
) -> bool:
    """True when `title` is near-identical to a held title (token overlap): how a news item
    is matched to a story the pipeline already has, since its link is a redirect. Used for
    news only; arXiv and Hacker News items are matched by id and URL. Strict on purpose:
    templated titles ("CISA adds <vendor> flaw to KEV") are different stories at 0.6."""
    mine = tokens(title)
    if len(mine) < TITLE_MIN_TOKENS:
        return False
    return any(
        len(mine & other) / len(mine | other) >= threshold
        for other in known
        if len(other) >= TITLE_MIN_TOKENS
    )


def load_known_titles() -> list[frozenset[str]]:
    """Token sets of every held title; an unreadable file is skipped, not fatal."""
    import json

    titles: list[frozenset[str]] = []
    for path in [c.POOL_FILES[t] for t in c.TOPICS] + [c.ARCHIVE_FILE]:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        rows = data.get("entries", []) if isinstance(data, dict) else data
        titles += [tokens(r.get("title", "")) for r in rows if isinstance(r, dict)]
    return titles


def arxiv_id(url: str) -> str:
    m = ARXIV_ID.search(url or "")
    return m.group(1) if m else ""


def known_keys(texts: list[str]) -> tuple[set[str], set[str]]:
    """(arXiv ids, normalized URLs) found anywhere in the given raw JSON texts: the pools,
    the archive and the story ledger. Text search, so a URL in any field counts."""
    ids: set[str] = set()
    urls: set[str] = set()
    for text in texts:
        ids.update(m.group(1) for m in ARXIV_ID.finditer(text))
        urls.update(
            c.normalize_url(u.rstrip(")],.;:'"))
            for u in re.findall(r'https?://[^"\s\\]+', text)
            if len(u) < 300
        )
    return ids, urls


def load_known() -> tuple[set[str], set[str]]:
    paths = [c.POOL_FILES[t] for t in c.TOPICS] + [c.ARCHIVE_FILE, c.DATA_DIR / "news_stories.json"]
    texts = [p.read_text(encoding="utf-8") for p in paths if p.exists()]
    return known_keys(texts)


def fetch_arxiv(term: str, limit: int) -> list[dict]:
    """Recent arXiv entries for one term, newest first ([] on failure; conf reports it)."""
    import requests  # local import keeps offline unit tests import-clean

    query = f'{ARXIV_CATS} AND all:"{term}"'
    url = (
        f"{conf.ARXIV_API}?search_query={urllib.parse.quote(query)}"
        f"&sortBy=submittedDate&sortOrder=descending&max_results={limit}"
    )
    try:
        resp = requests.get(url, timeout=45, headers={"User-Agent": c.HTTP_USER_AGENT})
        resp.raise_for_status()
    except Exception:  # noqa: BLE001 - best effort
        return []
    return [
        {
            "title": conf._tag(chunk, "title"),
            "summary": conf._tag(chunk, "summary"),
            "published": conf._tag(chunk, "published"),
            "link": conf._tag(chunk, "id"),
            "comment": conf._tag(chunk, "arxiv:comment"),
        }
        for chunk in conf.ENTRY_RE.findall(resp.text)
    ]


def fetch_hn(term: str, since_ts: int, min_points: int) -> list[dict]:
    return hn.search_stories(term, 20, since_ts, min_points)


def fetch_news(term: str, days: int) -> list[dict]:
    """Google News RSS for `term` over the last `days` days ([] on failure): vendor
    advisories, news and newsletter posts on sites no registered feed covers."""
    import feedparser
    import requests  # local imports keep offline unit tests import-clean

    query = urllib.parse.quote(f'"{term}" AI when:{days}d')
    try:
        resp = requests.get(
            NEWS_RSS.format(q=query), timeout=25, headers={"User-Agent": c.HTTP_USER_AGENT}
        )
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)  # bytes: a str that looks like a URL is fetched
    except Exception:  # noqa: BLE001 - best effort
        return []
    out = []
    for e in feed.entries:
        parsed = e.get("published_parsed")
        publisher = (e.get("source") or {}).get("title", "") if hasattr(e, "get") else ""
        title = str(e.get("title", ""))
        if publisher and title.endswith(f" - {publisher}"):
            title = title[: -len(publisher) - 3]
        out.append(
            {
                "title": title,
                "link": e.get("link", ""),
                "published": time.strftime("%Y-%m-%d", parsed) if parsed else "",
                "publisher": publisher,
            }
        )
    return out


def _item_id(url: str) -> str:
    return "gap-" + hashlib.sha1(url.encode()).hexdigest()[:12]


# A clean http(s) URL: no whitespace, quotes, angle brackets, backticks, backslashes (a
# trailing one escapes the closing parenthesis of a markdown link), control or bidi
# characters (a NUL turns the file binary in git; U+202E spoofs a displayed URL), and at
# most 400 characters.
SAFE_URL = re.compile(
    'https?://[^\\s"<>`\\\\\\x00-\\x1f\\x7f\\u202a-\\u202e\\u2066-\\u2069]{1,400}'
)
CONTROL = re.compile("[\\x00-\\x1f\\x7f\\u202a-\\u202e\\u2066-\\u2069]")


PLAIN_CAP = 4000  # characters read from one input; anything longer is cut before any pattern
PLAIN_TOKEN_MAX = 200  # a whitespace-free run longer than this is junk, not a word
_PLAIN_URL = re.compile(r"https?://\S+")
_PLAIN_MAIL = re.compile(r"\S+@\S+\.\S+|\bwww\.\S+")
_PLAIN_HOST = re.compile(
    r"\b[\w-]+(?:\.[\w-]+)*\.(?:com|net|org|io|co|ai|dev|app|xyz|info|gov|edu|me|ly|sh)\b\S*",
    re.I,
)


def plain(text: str) -> str:
    """Third-party text made inert for a markdown line: no URLs, brackets, angle brackets,
    backticks or backslashes, so an arXiv or Hacker News title cannot add a live link or
    HTML to a file that is merged unseen.

    Bounded on purpose: the input is cut to PLAIN_CAP characters and the patterns run on one
    whitespace-free token at a time, a token longer than PLAIN_TOKEN_MAX being dropped. Every
    pattern here is token-local, so this removes exactly what running them on the whole text
    did, but a hostile 20 KB run of "a." or "@" can no longer take minutes (measured on the
    unbounded version by the PR #226 audit: quadratic and cubic)."""
    text = CONTROL.sub(" ", str(text or "")[:PLAIN_CAP])
    kept = []
    for token in text.split():
        if len(token) > PLAIN_TOKEN_MAX:
            continue
        # Bare domains, www. hosts and e-mail addresses are auto-linked by GitHub's markdown.
        for pattern in (_PLAIN_URL, _PLAIN_MAIL, _PLAIN_HOST):
            token = pattern.sub("", token)
        kept.append(re.sub(r"[\[\]()<>`\\]", " ", token))
    return " ".join(" ".join(kept).split())


def _hits(text: str, terms: list[str]) -> int:
    low = text.lower()
    return sum(1 for t in terms if t.lower() in low)


def from_arxiv(entries: list[dict], terms: list[str], cutoff: str) -> list[dict]:
    out = []
    for e in entries:
        day = (e.get("published") or "")[:10]
        url = re.sub(r"v\d+$", "", (e.get("link") or "").replace("http://", "https://"))
        if not (e.get("title") and arxiv_id(url) and day and day >= cutoff):
            continue
        venue = conf.is_accepted(e.get("comment", ""))
        blob = f"{e['title']} {e.get('summary', '')}"
        # On topic: a term in the title, or two different terms in the abstract. The search
        # matches the term anywhere, which admits a music tool that mentions an "agent".
        if not (_hits(e["title"], terms) >= 1 or _hits(blob, terms) >= 2):
            continue
        out.append(
            {
                "id": _item_id(url),
                "title": plain(e["title"]),
                "url": url,
                "source": "arXiv",
                "date": day,
                "why": (
                    "accepted at a venue (per the authors)" if venue else "preprint, no review yet"
                ),
                "snippet": plain(c.clean_summary(e.get("summary", ""), 220)),
                "score": (3 if venue else 0) + _hits(blob, terms),
            }
        )
    return out


def from_hn(hits: list[dict], terms: list[str], cutoff: str) -> list[dict]:
    out = []
    for h in hits:
        title = plain(h.get("title"))
        oid = h.get("objectID")
        url = h.get("url") or (hn.HN_ITEM + str(oid) if oid else "")
        day = (h.get("created_at") or "")[:10]
        if not (title and SAFE_URL.fullmatch(url) and day and day >= cutoff):
            continue
        if not _hits(title, terms):  # Algolia matches the body too: the title must be on topic
            continue
        points, comments = int(h.get("points") or 0), int(h.get("num_comments") or 0)
        out.append(
            {
                "id": _item_id(url),
                "title": title,
                "url": url,
                "source": "Hacker News",
                "date": day,
                "why": f"{points} points, {comments} comments on Hacker News",
                "snippet": "",
                "score": _hits(title, terms) + points / 100,
            }
        )
    return out


# News search is fuzzy: "jailbreak" finds phone and console stories. A news title must also
# carry an AI word (the term list alone is not enough context).
AI_WORD = re.compile(
    r"\b(ai|llms?|gpt|claude|gemini|copilot|agents?|agentic|mcp|openai|anthropic|chatbots?"
    r"|models?|prompts?|genai|deepfakes?)\b",
    re.I,
)


def from_news(entries: list[dict], terms: list[str], cutoff: str) -> list[dict]:
    out = []
    for e in entries:
        title = plain(e.get("title"))
        url = str(e.get("link") or "")
        day = str(e.get("published") or "")[:10]
        if not (title and SAFE_URL.fullmatch(url) and day and day >= cutoff):
            continue
        if not _hits(title, terms) or not AI_WORD.search(title):
            continue
        publisher = plain(e.get("publisher")) or "news"
        out.append(
            {
                "id": _item_id(url),
                "title": title,
                "url": url,
                "source": f"News: {publisher}",
                "date": day,
                "why": f"reported by {publisher} (found through Google News)",
                "snippet": "",
                "score": float(_hits(title, terms)),
            }
        )
    return out


# A roundup paragraph must name an AI word and a security word: the roundups cover all of
# security, and only a slice of each is AI.
SEC_WORD = re.compile(
    r"(inject|jailbreak|hijack|exfiltrat|poison|backdoor|vulnerab|\bcves?\b|exploit|malicious"
    r"|malware|attack|breach|leak|security|guardrail|red.?team|supply.?chain|flaw|bypass"
    r"|threat|compromis|takeover|steal|stolen)",
    re.I,
)
SOCIAL_HOSTS = ("twitter.com", "x.com", "t.co", "facebook.com", "linkedin.com", "youtube.com",
                "youtu.be", "reddit.com", "bsky.app", "mastodon.social")  # fmt: skip


class _Paragraphs(HTMLParser):
    """Linear-time collector of an HTML page's <p> paragraphs: their text, their http(s)
    links, and whether they sit inside an <article>. (Regexes on `<p>...</p>` were quadratic
    on malformed pages: 30 KB of unclosed tags took 0.65 s, so 1 MB would stall the scan.)"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.items: list[dict] = []
        self._article = 0
        self._cur: dict | None = None

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "article":
            self._article += 1
        elif tag == "p":
            self._cur = {"text": [], "links": [], "in_article": self._article > 0}
        elif tag == "a" and self._cur is not None:
            href = str(dict(attrs).get("href") or "")
            if href.startswith(("http://", "https://")):
                self._cur["links"].append(href)

    def handle_endtag(self, tag: str) -> None:
        if tag == "article" and self._article:
            self._article -= 1
        elif tag == "p" and self._cur is not None:
            self.items.append(self._cur)
            self._cur = None

    def handle_data(self, data: str) -> None:
        if self._cur is not None:
            self._cur["text"].append(data)


PAGE_MAX = 1_500_000  # a size sanity bound; parsing itself is linear
# Hosts whose links are never a story: social networks, and Google's "add as a preferred
# source" button that a news site puts in its first paragraph.
NOT_STORY_HOSTS = (*SOCIAL_HOSTS, "google.com")


def _in_family(host: str, family: str) -> bool:
    """`host` is `family` or a subdomain of it, ignoring a leading www. on either."""
    host, family = host.removeprefix("www."), family.removeprefix("www.")
    return bool(host) and (host == family or host.endswith("." + family))


def parse_roundup(
    page: str,
    own_host: str,
    own_links: bool = False,
    page_url: str = "",
    title: str = "",
) -> list[dict]:
    """Paragraphs of an article page that carry a link: [{text, link}]. The link is the first
    one that is not a social network, not Google, and, unless `own_links` (a news site whose
    roundup links to its own articles), not the roundup's own site. A roundup never links to
    itself, and the paragraph that restates the post's own title is not a story."""
    import html

    parser = _Paragraphs()
    parser.feed(page[:PAGE_MAX])
    paras = [p for p in parser.items if p["in_article"]] or parser.items
    heading = " ".join(html.unescape(title).split()).lower()
    out = []
    for para in paras:
        links = []
        for href in para["links"]:
            host = (urllib.parse.urlparse(href).hostname or "").lower()
            own = _in_family(host, own_host)
            if not host or any(_in_family(host, h) for h in NOT_STORY_HOSTS):
                continue
            if own and not own_links:
                continue
            if own and (
                c.normalize_url(href) == c.normalize_url(page_url) or "week-in-review" in href
            ):
                continue
            links.append(href)
        text = " ".join(" ".join(para["text"]).split())
        if heading and text.lower().startswith(heading[:40]):
            continue
        if links and len(text) >= 40:
            out.append({"text": text, "link": links[0]})
    return out


def fetch_roundups(roundups: list[dict], cutoff: str, max_posts: int) -> list[dict]:
    """The newest roundup posts of each configured feed inside the window, with their
    paragraphs: [{name, title, date, url, paragraphs}] ([] on failure; sources fail alone)."""
    import feedparser
    import requests  # local imports keep offline unit tests import-clean

    headers = {"User-Agent": c.HTTP_USER_AGENT}
    posts: list[dict] = []
    for spec in roundups:
        try:
            resp = requests.get(spec["feed"], timeout=25, headers=headers)
            resp.raise_for_status()
            feed = feedparser.parse(resp.content)  # bytes: a str that looks like a URL is fetched
            feed_host = (urllib.parse.urlparse(spec["feed"]).hostname or "").lower()
            chosen = []
            for e in feed.entries:
                parsed = e.get("published_parsed")
                day = time.strftime("%Y-%m-%d", parsed) if parsed else ""
                if day >= cutoff and re.search(spec["title_re"], str(e.get("title", "")), re.I):
                    chosen.append((day, str(e.get("title", "")), str(e.get("link", ""))))
        except Exception:  # noqa: BLE001 - each roundup fails alone
            continue
        for day, title, url in chosen[:max_posts]:
            # Only https pages on the feed's own site: a feed entry must not point the runner
            # at localhost or a cloud metadata address, directly or through a redirect.
            parts = urllib.parse.urlparse(url)
            if parts.scheme != "https" or not _in_family((parts.hostname or "").lower(), feed_host):
                continue
            try:
                page = requests.get(url, timeout=25, headers=headers)
                page.raise_for_status()
                final = (urllib.parse.urlparse(page.url).hostname or "").lower()
                if not _in_family(final, feed_host):
                    continue
                host = (parts.hostname or "").lower()
                paragraphs = parse_roundup(page.text, host, bool(spec.get("own_links")), url, title)
            except Exception:  # noqa: BLE001 - one post failing does not drop the rest
                continue
            posts.append(
                {"name": spec["name"], "title": title, "date": day, "url": url,
                 "paragraphs": paragraphs}  # fmt: skip
            )
    return posts


def _first_sentence(text: str, limit: int = 120) -> str:
    cut = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0]
    return (cut if len(cut) <= limit else cut[: limit - 1].rstrip() + "…").strip()


def from_roundups(posts: list[dict], terms: list[str], cutoff: str) -> list[dict]:
    out = []
    for post in posts:
        publisher = plain(post.get("name")) or "roundup"
        day = str(post.get("date") or "")[:10]
        if not day or day < cutoff:
            continue
        for para in post.get("paragraphs") or []:
            text, url = str(para.get("text") or ""), str(para.get("link") or "")
            if not (SAFE_URL.fullmatch(url) and AI_WORD.search(text) and SEC_WORD.search(text)):
                continue
            clean = plain(text)
            if len(clean) < 40:
                continue
            out.append(
                {
                    "id": _item_id(url),
                    "title": _first_sentence(clean),
                    "url": url,
                    "source": f"Roundup: {publisher}",
                    "date": day,
                    "why": f"picked out of {publisher} ({day})",
                    "snippet": clean[:240],
                    "score": 2.0
                    + len(SEC_WORD.findall(text))
                    + len(AI_WORD.findall(text))
                    + _hits(text, terms),
                }
            )
    return out


def interleave(items: list[dict]) -> list[dict]:
    """Best-first within each kind of source (Roundup, arXiv, Hacker News, News), then
    round-robin across kinds, so one chatty source cannot fill the whole lane. A roundup is a
    person's pick of the week's stories, the best measured yield of the four, so it gets two
    places per round (ROUND_WEIGHT)."""
    groups: dict[str, list[dict]] = {}
    for item in sorted(items, key=lambda i: (i["score"], i["date"]), reverse=True):
        groups.setdefault(item["source"].split(":")[0], []).append(item)
    out: list[dict] = []
    while any(groups.values()):
        for kind in list(groups):
            for _ in range(ROUND_WEIGHT.get(kind, 1)):
                if groups[kind]:
                    out.append(groups[kind].pop(0))
    return out


ROUND_WEIGHT = {"Roundup": 2}


def sweep(
    cfg: dict,
    now: str,
    days: int,
    known: tuple[set[str], set[str]] | None = None,
    arxiv: Fetch = fetch_arxiv,
    hacker: Fetch = fetch_hn,
    pause: float = conf.REQUEST_SPACING_SECONDS,
    clock: Callable[[], float] = time.monotonic,
    news: Fetch = fetch_news,
    titles: list[frozenset[str]] | None = None,
    roundups: Fetch = fetch_roundups,
) -> tuple[list[dict], list[str]]:
    """(candidates not in the pipeline, notes on any source that failed). Best first."""
    g = gap_settings(cfg)
    cutoff = (datetime.strptime(now, "%Y-%m-%d") - timedelta(days=days)).strftime("%Y-%m-%d")
    since_ts = int((datetime.strptime(cutoff, "%Y-%m-%d")).timestamp())
    ids, urls = known if known is not None else load_known()
    if titles is None:
        titles = load_known_titles() if known is None else []
    found: dict[str, dict] = {}
    notes: list[str] = []
    ax_ok = hn_ok = news_ok = 0
    started = clock()

    def capped(term: str) -> bool:
        """Checked before every request, not once per term: a term started just under the
        cap would otherwise add three more requests of up to 25 to 45 s each."""
        if clock() - started <= g["gap_time_cap_s"]:
            return False
        if not any("time cap" in n for n in notes):
            notes.append(f"stopped at the {g['gap_time_cap_s']} s time cap, before {term!r}")
        return True

    if g["gap_roundups"] and not capped("the roundups"):
        posts = roundups(g["gap_roundups"], cutoff, g["gap_roundup_max_posts"])
        if not posts:
            notes.append("the weekly roundups returned nothing (down, or none this week)")
        else:
            # Per roundup: a feed that only holds a few days (Help Net's holds about three)
            # has lost last Sunday's review by the Monday catch-up run, and one silent
            # source must not hide behind another that worked.
            seen = {p.get("name") for p in posts}
            quiet = [r["name"] for r in g["gap_roundups"] if r["name"] not in seen]
            if quiet:
                notes.append("no roundup post in the window from " + ", ".join(quiet))
        for item in from_roundups(posts, g["gap_terms"], cutoff):
            found.setdefault(item["url"], item)

    for term in g["gap_terms"]:
        if capped(term):
            break
        entries = arxiv(term, g["gap_arxiv_per_term"])
        ax_ok += bool(entries)
        for item in from_arxiv(entries, g["gap_terms"], cutoff):
            found.setdefault(item["url"], item)
        if capped(term):
            break
        hits = hacker(term, since_ts, g["gap_hn_min_points"])
        hn_ok += bool(hits)
        for item in from_hn(hits, g["gap_terms"], cutoff):
            found.setdefault(item["url"], item)
        if g["gap_news"]:
            if capped(term):
                break
            stories = news(term, days)
            news_ok += bool(stories)
            for item in from_news(stories, g["gap_terms"], cutoff):
                found.setdefault(item["url"], item)
        if pause:
            time.sleep(pause)
    if not ax_ok:
        notes.append("arXiv returned nothing (down, or no match)")
    if not hn_ok:
        notes.append("Hacker News returned nothing (down, or no match)")
    if g["gap_news"] and not news_ok:
        notes.append("Google News returned nothing (down, or no match)")
    fresh = [
        i
        for i in found.values()
        if arxiv_id(i["url"]) not in ids
        and c.normalize_url(i["url"]) not in urls
        and not (i["source"].startswith(("News:", "Roundup:")) and title_known(i["title"], titles))
    ]
    # All of them, mixed across kinds of source: the caller cuts to gap_max after marks and
    # carry-over, so a skipped top ten cannot starve the lane.
    return interleave(fresh), notes
