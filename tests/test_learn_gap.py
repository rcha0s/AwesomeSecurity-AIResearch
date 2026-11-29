"""The weekly list's gap sweep (scripts/learn_gap.py): what it keeps, what it drops, and that
a failing source never breaks the weekly build. Offline: the fetchers are injected."""

from __future__ import annotations

import learn_gap as lg
import weekly_learn as wl

NOW = "2026-11-29"
TERMS = ["prompt injection", "jailbreak", "MCP"]


def ax(title, day="2026-11-25", link="http://arxiv.org/abs/2611.12345v2", comment="", summary=""):
    return {"title": title, "published": f"{day}T10:00:00Z", "link": link,
            "comment": comment, "summary": summary}  # fmt: skip


def hn(title, points=100, day="2026-11-26", url="https://blog.example/post", oid="1"):
    return {"title": title, "points": points, "num_comments": 12, "url": url,
            "created_at": f"{day}T08:00:00.000Z", "objectID": oid}  # fmt: skip


def news(
    title,
    publisher="Example News",
    day="2026-11-26",
    link="https://news.google.com/rss/articles/CBM1",
):
    return {"title": title, "link": link, "published": day, "publisher": publisher}


def sweep(
    arxiv_rows=(),
    hn_rows=(),
    known=(set(), set()),
    cfg=None,
    news_rows=None,
    titles=(),
    roundup_posts=None,
):
    """News and roundups are off unless their rows are given, so no test touches the network."""
    base = lg.GAP_DEFAULTS["gap_roundups"] if roundup_posts is not None else []
    return lg.sweep(
        {
            "gap_terms": TERMS,
            "gap_news": news_rows is not None,
            "gap_roundups": base,
            **(cfg or {}),
        },
        NOW,
        7,
        known=known,
        arxiv=lambda term, limit: list(arxiv_rows),
        hacker=lambda term, since, pts: list(hn_rows),
        news=lambda term, days: list(news_rows or []),
        titles=list(titles),
        roundups=lambda specs, cutoff, n: list(roundup_posts or []),
        pause=0,
    )


def test_an_on_topic_arxiv_paper_in_the_window_is_kept_with_its_version_stripped():
    items, notes = sweep([ax("A new prompt injection defense")], [hn("MCP servers leak tokens")])
    urls = {i["url"] for i in items}
    assert "https://arxiv.org/abs/2611.12345" in urls and notes == []


def test_off_topic_old_and_known_items_are_dropped():
    rows = [
        ax("A music tool", summary="mentions an agent"),  # no term in title, <2 in abstract
        ax("Old prompt injection paper", day="2026-10-01"),
        ax("Known jailbreak paper", link="http://arxiv.org/abs/2611.99999v1"),
    ]
    items, _ = sweep(rows, [hn("A Vim manual", points=400), hn("Old MCP post", day="2026-09-01")],
                     known=({"2611.99999"}, set()))  # fmt: skip
    assert items == []


def test_a_known_url_is_dropped_by_its_normalized_form():
    known = (set(), {lg.c.normalize_url("https://blog.example/post")})
    items, _ = sweep(
        [], [hn("MCP servers leak tokens", url="https://blog.example/post/?utm=x")], known
    )
    assert items == []


def test_ranking_prefers_venue_accepted_papers_and_more_hits():
    rows = [
        ax("Prompt injection and jailbreak study", link="http://arxiv.org/abs/2611.00001v1"),
        ax(
            "MCP prompt injection",
            link="http://arxiv.org/abs/2611.00002v1",
            comment="Accepted at USENIX",
        ),
    ]
    items, _ = sweep(rows)
    assert items[0]["url"].endswith("2611.00002") and "accepted" in items[0]["why"]


def test_the_sweep_returns_every_fresh_candidate_and_the_caller_cuts_after_marks():
    """Cutting to gap_max inside the sweep starved the lane once the top 10 were skipped."""
    rows = [
        ax(f"Prompt injection {n}", link=f"http://arxiv.org/abs/2611.{n:05d}v1") for n in range(30)
    ]
    items, _ = sweep(rows, cfg={"gap_max": 4})
    assert len(items) == 30
    cfg = {**wl.settings({}), "gap_max": 4}
    state = wl.empty_state()
    first = wl.select([wl.gap_item(i) for i in items], state, {**cfg, "max": 4}, NOW)
    assert len(first) == 4
    state["marks"] = {i["row"]["id"]: {"status": "skip"} for i in first}
    second = wl.select([wl.gap_item(i) for i in items], state, {**cfg, "max": 4}, NOW)
    assert len(second) == 4 and not {i["row"]["id"] for i in second} & set(state["marks"])


def test_hostile_titles_and_snippets_are_made_inert():
    nasty = ax(
        "Cool [click](https://evil.example/x) <img src=x onerror=1> prompt injection",
        summary="See [here](https://evil.example/pay) now `code` \\ prompt injection jailbreak",
    )
    items, _ = sweep([nasty])
    text = items[0]["title"] + items[0]["snippet"]
    assert not any(ch in text for ch in "[]()<>`\\") and "evil.example" not in text


def test_a_news_title_needs_an_ai_word_so_device_jailbreaks_are_dropped():
    items, _ = sweep(
        news_rows=[
            news("GTA 6 PS5 Pro jailbreak unlocks 4K gameplay"),
            news(
                "Untethered jailbreak demo for iOS on iPhone",
                link="https://news.google.com/rss/articles/B",
            ),
            news(
                "New jailbreak lets attackers bypass an AI agent guardrail",
                link="https://news.google.com/rss/articles/C",
            ),
        ]
    )
    assert [i["title"] for i in items] == [
        "New jailbreak lets attackers bypass an AI agent guardrail"
    ]


def test_an_hn_url_must_be_a_clean_http_url():
    bad = hn("MCP leak", url='https://x.io/a"b<c>')
    worse = hn("MCP leak two", url="httpx://x.io/a", oid="2")
    assert sweep([], [bad, worse])[0] == []


def test_known_keys_strips_trailing_prose_punctuation():
    _, urls = lg.known_keys(["see (https://example.com/a/b), and https://example.com/c."])
    assert lg.c.normalize_url("https://example.com/a/b") in urls
    assert lg.c.normalize_url("https://example.com/c") in urls


def test_a_marked_item_is_excluded_by_url_when_the_paper_enters_the_pools():
    state = wl.empty_state()
    state["items"]["gap-1"] = {
        "title": "t",
        "url": "https://arxiv.org/abs/2611.1",
        "first_week": "x",
    }
    state["marks"]["gap-1"] = {"status": "skip"}
    pooled = wl.gap_item(
        {"id": "pool-id", "title": "t", "url": "https://arxiv.org/abs/2611.1", "source": "arXiv",
         "date": "2026-11-25", "why": "w", "snippet": "s", "score": 1}  # fmt: skip
    )
    assert wl.select([pooled], state, wl.settings({}), NOW) == []


def test_a_hung_source_cannot_run_past_the_time_cap():
    """Each request can wait 30-45 s; without a cap 40 of them stall the scan for ~30 min."""
    clock_now = [0.0]
    calls = []

    def slow(term, *a):
        calls.append(term)
        clock_now[0] += 50  # every request 'takes' 50 s
        return []

    items, notes = lg.sweep(
        {"gap_terms": TERMS, "gap_time_cap_s": 120, "gap_news": False, "gap_roundups": []},
        NOW,
        7,
        known=(set(), set()),
        arxiv=slow,
        hacker=slow,
        pause=0,
        clock=lambda: clock_now[0],
    )
    # The cap is checked before every request: arXiv, HN, arXiv (at 100 s), then 150 s > 120.
    assert len(calls) == 3 and sum("time cap" in n for n in notes) == 1
    assert items == []


def test_news_items_are_kept_with_the_publisher_and_a_safe_link():
    items, notes = sweep(
        news_rows=[
            news("Vendor ships MCP gateway [click](https://evil.example)"),
            news("Unrelated funding round", link="https://news.google.com/rss/articles/CBM2"),
            news(
                "Old MCP story", day="2026-09-01", link="https://news.google.com/rss/articles/CBM3"
            ),
            news("MCP bad link", link='https://x.io/a"b'),
        ]
    )
    assert [i["source"] for i in items] == ["News: Example News"]
    assert not any("Google News" in n for n in notes)
    assert "evil.example" not in items[0]["title"] and "[" not in items[0]["title"]


def test_a_news_item_matching_a_held_title_is_dropped_even_though_its_link_is_a_redirect():
    held = [lg.tokens("Vendor ships an MCP gateway for agents")]
    kept, _ = sweep(news_rows=[news("Vendor ships MCP gateway for agents")], titles=held)
    other, _ = sweep(news_rows=[news("Vendor ships MCP gateway for agents")], titles=[])
    assert kept == [] and len(other) == 1


def test_templated_titles_are_different_stories_and_only_news_is_matched_by_title():
    """'CISA adds <vendor> flaw to KEV' overlaps 0.6 but is another CVE (review #2)."""
    held = [lg.tokens("CISA adds Ivanti flaw to KEV exploited list")]
    assert not lg.title_known("CISA adds Fortinet FortiWeb flaw to KEV exploited list", held)
    short = [lg.tokens("Prompt injection agents survey")]
    assert not lg.title_known("Prompt injection agents", short)  # under 4 tokens: never matched
    # an arXiv or HN title equal to a held title is NOT dropped by title: id/URL do that job
    items, _ = sweep(
        [ax("Prompt injection in Claude Code agents")],
        titles=[lg.tokens("Prompt injection in Claude Code agents")],
    )
    assert len(items) == 1


def test_bare_domains_www_hosts_and_emails_are_stripped_from_third_party_text():
    out = lg.plain("Reported by www.evil.example/login or a@b.co and evil.io/x **bold** ok")
    assert "evil" not in out and "@" not in out and "www" not in out and "ok" in out


PAGE = """<html><body><nav><p><a href="https://hackaday.com/x">menu</a> menu menu menu menu menu menu menu</p></nav>
<article>
<p>Meta&#8217;s Muse is a personal AI agent that can be made to exfiltrate memories: a single malicious
webpage let an attacker read the conversation history, <a href="https://thehackernews.com/2026/11/a-single-malicious-webpage-let.html">reported</a>.</p>
<p>The 23 main papers in Phrack 73 cover hacking, from escaping Docker to the Chrome sandbox,
<a href="https://phrack.org/issues/73/introduction">here</a>.</p>
<p>On November 17 two malicious versions of agent-framework, the Python package for the AI agent
framework, were published to PyPI, <a href="https://www.wiz.io/blog/malicious-version">Wiz reports</a>.</p>
<p>A leak of an AI model prompt log, as <a href="https://twitter.com/someone/status/1">tweeted</a>, was bad.</p>
<p>Our own AI agent attack write-up is <a href="https://hackaday.com/2026/11/20/other">here</a> for you.</p>
</article></body></html>"""


def test_a_roundup_page_yields_the_ai_security_paragraphs_with_publisher_links():
    paras = lg.parse_roundup(PAGE, "hackaday.com")
    links = [p["link"] for p in paras]
    # own-site and social links are skipped; the nav paragraph is outside <article>
    assert "https://thehackernews.com/2026/11/a-single-malicious-webpage-let.html" in links
    assert not any("twitter.com" in x or "hackaday.com" in x for x in links)
    post = {"name": "Hackaday: This Week in Security", "date": "2026-11-27", "paragraphs": paras}
    items = lg.from_roundups([post], TERMS, "2026-11-22")
    got = {i["url"] for i in items}
    assert got == {
        "https://thehackernews.com/2026/11/a-single-malicious-webpage-let.html",
        "https://www.wiz.io/blog/malicious-version",
    }  # Phrack has no AI word; the others are off-site or social
    assert all(i["source"] == "Roundup: Hackaday: This Week in Security" for i in items)
    assert "&#" not in items[0]["title"] and len(items[0]["title"]) <= 121


def test_a_news_sites_roundup_may_link_its_own_articles_but_never_itself():
    page = (
        "<article>"
        "<p>Xalgorix: AI penetration testing agent finds a vulnerability in an exposed service, "
        'see <a href="https://www.helpnetsecurity.com/2026/11/23/xalgorix-ai-pentest/">the story</a>.</p>'
        '<p>The previous AI agent attack roundup is <a href="https://www.helpnetsecurity.com/2026/11/22/week-in-review-old/">here</a> for reading.</p>'
        '<p>This very AI agent attack review lives at <a href="https://www.helpnetsecurity.com/2026/11/29/this-page/">this page</a> okay.</p>'
        "</article>"
    )
    other_site = lg.parse_roundup(page, "helpnetsecurity.com", own_links=False)
    assert other_site == []  # a blog's own-site links are navigation
    own = lg.parse_roundup(
        page,
        "helpnetsecurity.com",
        own_links=True,
        page_url="https://www.helpnetsecurity.com/2026/11/29/this-page/",
    )
    assert [p["link"] for p in own] == [
        "https://www.helpnetsecurity.com/2026/11/23/xalgorix-ai-pentest/"
    ]
    item = lg.from_roundups(
        [{"name": "H", "date": "2026-11-27", "paragraphs": own}], TERMS, "2026-11-22"
    )[0]
    assert item["title"].startswith("Xalgorix: AI penetration testing")  # not cut at the colon


def test_roundup_items_outside_the_window_or_with_bad_links_are_dropped():
    para = {
        "text": "An AI agent attack exfiltrated data from the model provider today ok",
        "link": "https://x.io/a",
    }
    old = {"name": "R", "date": "2026-11-01", "paragraphs": [para]}
    bad = {"name": "R", "date": "2026-11-26", "paragraphs": [{**para, "link": 'https://x.io/a"b'}]}
    assert lg.from_roundups([old, bad], TERMS, "2026-11-22") == []


def test_roundup_links_are_deduped_against_the_pools_by_url_and_listed_first_class():
    para = {"text": "A single malicious webpage let attackers steal an AI agent's memories and data.",
            "link": "https://thehackernews.com/2026/11/a-single-malicious-webpage-let.html"}  # fmt: skip
    name = lg.GAP_DEFAULTS["gap_roundups"][0]["name"]  # the configured Hackaday roundup
    post = {"name": name, "date": "2026-11-27", "paragraphs": [para]}
    held = (set(), {lg.c.normalize_url(para["link"])})
    assert sweep(known=held, roundup_posts=[post])[0] == []
    items, notes = sweep(roundup_posts=[post])
    assert [i["source"] for i in items] == [f"Roundup: {name}"]
    assert not any("returned nothing" in n and "roundups" in n for n in notes)
    # a configured roundup with no post in the window is named, even when another worked
    assert any(n.startswith("no roundup post in the window from Help Net Security") for n in notes)
    assert not any("from Hackaday" in n for n in notes)


def test_an_empty_roundup_fetch_is_a_note_not_an_error():
    _, quiet = sweep()  # no specs configured: the roundup source is off, so no note
    assert not any("roundups" in n for n in quiet)
    items, notes = lg.sweep(
        {"gap_terms": TERMS, "gap_news": False},
        NOW,
        7,
        known=(set(), set()),
        arxiv=lambda t, n: [],
        hacker=lambda t, s, p: [],
        roundups=lambda specs, cutoff, n: [],
        titles=[],
        pause=0,
    )
    assert items == [] and any("roundups returned nothing" in n for n in notes)


def test_google_social_and_self_title_links_are_never_a_story():
    """Review findings 1 and 2: Help Net's first paragraph carries Google's 'preferred source'
    button; real roundups link the www. forms of social hosts; the lede restates the title."""
    page = (
        "<article>"
        "<p>Week in review: AI agent prompt injection flaw. Here is an overview of the week, add us "
        '<a href="https://google.com/preferences/source?q=www.example.com">as a preferred source</a>.</p>'
        '<p>An AI agent attack was posted on <a href="https://www.youtube.com/watch?v=x">video</a> and '
        '<a href="https://mobile.twitter.com/a/status/1">a tweet</a> and <a href="https://www.linkedin.com/p/1">linkedin</a> today.</p>'
        '<p>The AI agent attack write-up <a href="https://good.example/post">is here</a> with the details.</p>'
        "</article>"
    )
    paras = lg.parse_roundup(
        page, "example.com", title="Week in review: AI agent prompt injection flaw"
    )
    assert [p["link"] for p in paras] == ["https://good.example/post"]


def test_www_and_bare_hosts_are_the_same_site_for_own_links():
    page = '<article><p>An AI agent attack story <a href="https://helpnetsecurity.com/2026/11/23/a-story/">story</a> today ok.</p></article>'
    assert lg.parse_roundup(page, "www.helpnetsecurity.com", own_links=False) == []
    assert len(lg.parse_roundup(page, "www.helpnetsecurity.com", own_links=True)) == 1
    own_page = "https://www.helpnetsecurity.com/2026/11/29/this-page/?utm_source=x#top"
    again = '<article><p>This very AI agent attack review <a href="https://www.helpnetsecurity.com/2026/11/29/this-page/">page</a> ok ok.</p></article>'
    assert (
        lg.parse_roundup(again, "www.helpnetsecurity.com", own_links=True, page_url=own_page) == []
    )


def test_a_malformed_page_parses_in_linear_time():
    import time

    start = time.monotonic()
    lg.parse_roundup("<p><a href='https://x.io/a'" * 20000 + "<article>" + "<p>" * 20000, "x.io")
    assert (
        time.monotonic() - start < 2.0
    )  # the regex version took 0.65 s per 30 KB, growing quadratically


def test_urls_with_control_bidi_backslash_or_length_are_refused_and_text_is_cleaned():
    for bad in (
        "https://x.io/a\x00b",
        "https://x.io/a‮b",
        "https://x.io/a\\",
        "https://x.io/" + "a" * 500,
    ):
        assert lg.SAFE_URL.fullmatch(bad) is None
    assert lg.SAFE_URL.fullmatch("https://x.io/ok?q=1") is not None
    assert "\x00" not in lg.plain("a\x00b ‮ c") and "‮" not in lg.plain("a‮b")


def test_roundup_fetch_only_follows_https_pages_on_the_feeds_own_site(monkeypatch):
    """A hostile feed entry must not point the runner at localhost or a metadata address, and
    a redirect off-site is not followed into the results (review finding 4)."""
    import types

    import requests

    spec = {"name": "R", "feed": "https://feeds.example.com/f", "title_re": "week"}
    entries = "".join(
        f"<item><title>Week {n}</title><link>{u}</link><pubDate>Fri, 27 Nov 2026 10:00:00 GMT</pubDate></item>"
        for n, u in enumerate(
            [
                "http://127.0.0.1:8000/x",
                "https://169.254.169.254/latest",
                "https://evil.io/p",
                "https://www.example.com/ok-not-family",
            ]
        )
    )
    rss = f"<rss version='2.0'><channel>{entries}</channel></rss>".encode()
    fetched = []

    def fake_get(url, **kw):
        fetched.append(url)
        return types.SimpleNamespace(
            content=rss, text="<article></article>", url=url, raise_for_status=lambda: None
        )

    monkeypatch.setattr(requests, "get", fake_get)
    assert lg.fetch_roundups([spec], "2026-11-01", 4) == []
    assert fetched == ["https://feeds.example.com/f"]  # the feed only: no entry link was fetched


def test_a_bad_title_regex_is_dropped_at_settings_time():
    g = lg.gap_settings({"gap_roundups": [{"name": "ok", "feed": "https://a.io/f", "title_re": "week"},
                                          {"name": "bad", "feed": "https://a.io/f", "title_re": "(unclosed"}]})  # fmt: skip
    assert [r["name"] for r in g["gap_roundups"]] == ["ok"]


def test_roundup_specs_are_validated():
    g = lg.gap_settings({"gap_roundups": [{"name": "ok", "feed": "https://a.io/f", "title_re": "x"},
                                          {"name": "plain http", "feed": "http://a.io/f", "title_re": "x"},
                                          {"name": "", "feed": "https://a.io/f", "title_re": "x"},
                                          "junk"]})  # fmt: skip
    assert [r["name"] for r in g["gap_roundups"]] == ["ok"]


def test_a_corrupt_pool_file_does_not_lose_the_sweep(tmp_path, monkeypatch):
    bad = tmp_path / "pool.json"
    bad.write_text("not json")
    monkeypatch.setattr(lg.c, "POOL_FILES", {t: bad for t in lg.c.TOPICS})
    monkeypatch.setattr(lg.c, "ARCHIVE_FILE", tmp_path / "missing.json")
    assert lg.load_known_titles() == []


def test_one_chatty_source_cannot_fill_the_lane():
    papers = [
        ax(f"Prompt injection {n}", link=f"http://arxiv.org/abs/2611.{n:05d}v1") for n in range(8)
    ]
    stories = [
        news(f"MCP vendor story {n}", link=f"https://news.google.com/rss/articles/N{n}")
        for n in range(8)
    ]
    items, _ = sweep(papers, [], news_rows=stories)
    first_six = [i["source"].split(":")[0] for i in items[:6]]
    assert first_six.count("arXiv") == 3 and first_six.count("News") == 3


def test_a_roundup_gets_two_places_per_round():
    def item(n, source):
        return {"id": f"{source}{n}", "source": source, "score": 10 - n, "date": "2026-11-26"}

    items = [item(n, "Roundup: R") for n in range(4)] + [item(n, "arXiv") for n in range(4)]
    kinds = [i["source"].split(":")[0] for i in lg.interleave(items)]
    assert kinds[:6] == ["Roundup", "Roundup", "arXiv", "Roundup", "Roundup", "arXiv"]


def test_an_empty_news_source_is_a_note():
    _, notes = sweep([ax("Prompt injection study")], [], news_rows=[])
    assert any("Google News returned nothing" in n for n in notes)


def test_an_empty_source_is_a_note_not_an_error():
    items, notes = sweep([], [])
    assert items == [] and len(notes) == 2 and all("returned nothing" in n for n in notes)


def test_known_keys_reads_ids_and_urls_from_raw_json():
    ids, urls = lg.known_keys(
        ['{"u": "https://arxiv.org/abs/2611.11111v1", "v": "https://x.io/a/"}']
    )
    assert "2611.11111" in ids and lg.c.normalize_url("https://x.io/a") in urls


def test_the_weekly_build_survives_a_broken_sweep(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("network down")

    monkeypatch.setattr(wl.learn_gap, "sweep", boom)
    picks, notes = wl.gap_picks(wl.settings({}), wl.empty_state(), NOW)
    assert picks == [] and notes == ["sweep failed (RuntimeError)"]


def test_gap_items_are_marked_carried_and_rendered_like_any_item(monkeypatch):
    found = [{"id": "gap-1", "title": "A [bad] title", "url": "https://arxiv.org/abs/2611.1",
              "source": "arXiv", "date": "2026-11-25", "why": "preprint, no review yet",
              "snippet": "The first sentence.", "score": 3}]  # fmt: skip
    monkeypatch.setattr(wl.learn_gap, "sweep", lambda cfg, now, days: (found, []))
    state = wl.empty_state()
    picks, _ = wl.gap_picks(wl.settings({}), state, NOW)
    text = wl.render(picks, wl.remember(state, picks, NOW), wl.settings({}), NOW)
    assert "## Not in the pipeline yet (gap sweep) (1)" in text and "A (bad) title" in text
    state["marks"]["gap-1"] = {"status": "skip"}
    assert wl.gap_picks(wl.settings({}), state, NOW)[0] == []  # a skipped one never returns


def test_the_sweep_can_be_turned_off():
    assert wl.gap_picks({**wl.settings({}), "gap_sweep": False}, wl.empty_state(), NOW) == ([], [])
