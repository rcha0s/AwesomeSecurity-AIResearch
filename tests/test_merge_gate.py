"""merge_gate.py: the Phase 3 eval hook fails closed only once an eval is required."""

from __future__ import annotations

import json

import merge_gate as gate
import pytest


def cfg(*evals) -> dict:
    return {"automerge": {"evals": list(evals)}}


def names(steps) -> list[str]:
    return [name for name, _ in steps]


def test_builtins_always_run(tmp_path):
    steps, problems = gate.plan({}, tmp_path)
    assert names(steps) == ["pytest", "claim ledger", "analysis eval"]
    assert problems == []


def test_missing_optional_eval_is_skipped(tmp_path):
    steps, problems = gate.plan(cfg({"script": "scripts/eval_integrity.py"}), tmp_path)
    assert "scripts/eval_integrity.py" not in names(steps) and problems == []


def test_missing_required_eval_fails_closed(tmp_path):
    entry = {"script": "scripts/eval_integrity.py", "required": True}
    _, problems = gate.plan(cfg(entry), tmp_path)
    assert problems == ["required eval scripts/eval_integrity.py is missing"]


@pytest.mark.parametrize("required", [True, False])
def test_present_eval_runs(tmp_path, required):
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "eval_integrity.py").write_text("")
    entry = {"script": "scripts/eval_integrity.py", "required": required}
    steps, problems = gate.plan(cfg(entry), tmp_path)
    assert names(steps)[-1] == "scripts/eval_integrity.py" and problems == []


def test_required_must_be_literally_true(tmp_path):
    _, problems = gate.plan(cfg({"script": "scripts/e.py", "required": "yes"}), tmp_path)
    assert problems == []  # "yes" is not true: optional, so skipped (documented)


@pytest.mark.parametrize(
    "entry",
    ["scripts/e.py", {"script": "/etc/passwd"}, {"script": "scripts/../x.py"}, {"script": 3}, {}],
)
def test_malformed_entries_raise(tmp_path, entry):
    with pytest.raises(ValueError):
        gate.plan(cfg(entry), tmp_path)


def test_evals_must_be_a_list(tmp_path):
    with pytest.raises(ValueError):
        gate.plan({"automerge": {"evals": "scripts/e.py"}}, tmp_path)


def test_shipped_config_plans_cleanly():
    import yaml

    config = yaml.safe_load((gate.ROOT / "config.yaml").read_text())
    steps, problems = gate.plan(config)
    assert problems == [] and names(steps)[:3] == ["pytest", "claim ledger", "analysis eval"]


def test_dry_run_runs_nothing(capsys):
    assert gate.main(["--dry-run"]) == 0
    assert "merge_gate: pytest" in capsys.readouterr().out


def test_failing_step_fails_the_gate(monkeypatch):
    monkeypatch.setattr(gate, "BUILTIN", (("boom", ["false"]),))

    class R:
        returncode = 1

    monkeypatch.setattr(gate, "content_problems", lambda base: [])
    monkeypatch.setattr(gate.subprocess, "run", lambda *a, **k: R())
    assert gate.main([]) == 1


def test_content_problems_fail_the_gate(monkeypatch):
    monkeypatch.setattr(gate, "BUILTIN", ())
    monkeypatch.setattr(gate, "content_problems", lambda base: ["x.json: bad"])
    assert gate.main([]) == 1
    monkeypatch.setattr(gate, "content_problems", lambda base: [])
    assert gate.main([]) == 0


def test_content_checks_that_cannot_run_fail_closed(monkeypatch):
    def boom(base):
        raise OSError("no such ref")

    monkeypatch.setattr(gate, "BUILTIN", ())
    monkeypatch.setattr(gate, "content_problems", boom)
    assert gate.main([]) == 1


def _tree(tmp_path, url="https://ok.example/", page=None):
    import json

    import generate_html as gh

    (tmp_path / "data").mkdir()
    (tmp_path / "docs").mkdir()
    pool = {"entries": [{"source_url": url}]}
    (tmp_path / "data" / "ai-security.json").write_text(json.dumps(pool))
    (tmp_path / "data" / "claims.json").write_text(json.dumps({"claims": [{"id": "a"}]}))
    (tmp_path / "docs" / "index.html").write_text(page or gh.render({"x": 1}, "2026-10-20"))
    return tmp_path


@pytest.fixture(autouse=True)
def _no_main_stories(monkeypatch):
    """main's story ledger and eval history come from git; these trees carry
    neither (the real main does once a scan has merged)."""
    monkeypatch.setattr(gate, "main_stories", lambda base: {})
    monkeypatch.setattr(gate, "main_has_feed", lambda base: False)
    no_main_history(monkeypatch)


# main's files these fixture trees don't model: the eval history, and the pools
# + archive the sticky-promotion check reads (the real main has promotions).
ABSENT_ON_MAIN = tuple(
    f":data/{n}"
    for n in ("evals/history.json", "ai-security.json", "product-security.json",
              "ai-research.json", "archive.json", "hot_incidents.json")
)  # fmt: skip


def no_main_history(monkeypatch) -> None:
    """main's history, pools and archive read as absent; every other git read is real."""
    real = gate.git_json

    def fake(ref_path: str, default: object) -> object:
        if ref_path.endswith(ABSENT_ON_MAIN):
            return default
        return real(ref_path, default)

    monkeypatch.setattr(gate, "git_json", fake)


def test_editorial_check_holds_a_demotion_for_a_human(tmp_path, monkeypatch):
    import json

    root = _tree(tmp_path)
    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": [{"id": "a"}]})
    promo = {"id": "p1", "editorial": {"promoted": True}, "grounding_score": 1.0}
    main = {"BASE:data/ai-security.json": {"entries": [promo]}}
    monkeypatch.setattr(gate, "git_json", lambda ref, default: main.get(ref, default))
    pool = root / "data" / "ai-security.json"
    pool.write_text(json.dumps({"entries": [{"id": "p1", "grounding_score": 1.0}]}))
    problems = gate.content_problems("BASE", root)
    assert problems == ["editorial demotion needs human review: p1 lost its promotion "
                        "with main's integrity intact"]  # fmt: skip
    pool.write_text(json.dumps({"entries": [{"id": "p1", "verified": False}]}))
    assert gate.editorial_check("BASE", root) != []  # refuted in this PR: a human decides
    main["BASE:data/ai-security.json"] = {"entries": [{**promo, "verified": False}]}
    assert gate.editorial_check("BASE", root) == []  # already refuted on main
    main["BASE:data/ai-security.json"] = {"entries": [promo]}
    pool.unlink()
    (root / "data" / "archive.json").write_text(json.dumps([promo]))
    assert gate.editorial_check("BASE", root) == []  # aged into the archive, still promoted


def test_content_problems_refuse_a_hold_on_a_published_entry(tmp_path, monkeypatch):
    import json

    from conftest import make_entry

    root = _tree(tmp_path)
    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": [{"id": "a"}]})
    shown = make_entry(id="s", topic="ai-security", domain="ais.agent-security")
    main = {"BASE:data/ai-security.json": {"entries": [shown]}}
    monkeypatch.setattr(gate, "git_json", lambda ref, default: main.get(ref, default))
    held = {**shown, "readability_hold": "readability: title_words 30 > 24"}
    (root / "data" / "ai-security.json").write_text(json.dumps({"entries": [held]}))
    assert gate.content_problems("BASE", root) == [
        "readability hold of a published entry needs human review: s"
    ]


def test_content_problems_on_a_clean_tree(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": [{"id": "a"}]})
    assert gate.content_problems("main", _tree(tmp_path)) == []


def test_content_problems_catch_each_invariant(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": [{"id": "a"}, {"id": "b"}]})
    root = _tree(tmp_path, url="javascript:alert(1)", page="<html>hand written</html>")
    problems = gate.content_problems("main", root)
    assert any("ai-security.json" in p and "http(s)" in p for p in problems)
    assert any("docs/index.html" in p for p in problems)
    assert any("claim b" in p for p in problems)


def test_missing_page_is_a_problem(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": []})
    root = _tree(tmp_path)
    (root / "docs" / "index.html").unlink()
    assert "docs/index.html is missing" in gate.content_problems("main", root)


def test_main_ledger_reads_git_not_the_tree():
    ledger = gate.main_ledger("HEAD")
    assert isinstance(ledger, dict) and "claims" in ledger


def test_feed_check_accepts_exact_render_and_refuses_edits(tmp_path, monkeypatch):
    import generate_html as gh

    root = _tree(tmp_path)
    page = (root / "docs" / "index.html").read_text()
    feed = root / "docs" / "feed.xml"
    monkeypatch.setattr(gate, "main_has_feed", lambda base: True)
    assert gate.feed_check("main", root) == ["docs/feed.xml is missing"]
    feed.write_text(gh.render_feed_for_page(page))
    assert gate.feed_check("main", root) == []
    feed.write_text(feed.read_text().replace("<title>", "<title>x", 1))
    assert gate.feed_check("main", root) != []
    feed.unlink()
    monkeypatch.setattr(gate, "main_has_feed", lambda base: False)
    assert gate.feed_check("main", root) == []


REAL_MAIN_HAS_FEED = gate.main_has_feed


@pytest.mark.parametrize("eol", ["\r\n", "\r"])
def test_feed_and_page_are_compared_as_raw_bytes(tmp_path, monkeypatch, eol):
    import generate_html as gh

    root = _tree(tmp_path)
    monkeypatch.setattr(gate, "main_has_feed", lambda base: True)
    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": [{"id": "a"}]})
    index, feed = root / "docs" / "index.html", root / "docs" / "feed.xml"
    good = gh.render_feed_for_page(index.read_text())
    feed.write_bytes(good.encode())
    assert gate.feed_check("main", root) == []
    feed.write_bytes(good.replace("\n", eol).encode())
    assert gate.feed_check("main", root) != []
    feed.write_bytes(good.encode())
    index.write_bytes(index.read_text().replace("\n", eol).encode())
    assert any("docs/index.html" in p for p in gate.content_problems("main", root))


def test_main_has_feed_fails_closed():
    main_has_feed = REAL_MAIN_HAS_FEED  # the autouse fixture stubs gate.main_has_feed
    with pytest.raises(RuntimeError):
        main_has_feed("no-such-ref-xyz")
    head = gate.subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=gate.ROOT, capture_output=True, text=True
    ).stdout.strip()
    assert main_has_feed(head) in (True, False)  # a valid commit answers
    with pytest.raises(RuntimeError):
        main_has_feed("4b825dc642cb6eb9a060e54bf8d69288fbee4904")  # a tree, not a commit


def _argument_row(url="https://www.reddit.com/r/netsec/comments/abc123/slug/"):
    return {
        "id": "arg-0123456789",
        "created": "2026-07-14",
        "position": "p",
        "counterpoint": "",
        "sources": [
            {"url": url, "label": "r/netsec", "kind": "reddit"},
            {"url": "https://x.com/a/status/1900000000000000001", "label": "@a", "kind": "x"},
        ],
        "reddit_score": 10,
        "reddit_comments": 2,
        "x_authors": 1,
        "weight": 10 + 4 + 25,
    }


def test_content_problems_refuse_an_argument_row_with_a_foreign_link(tmp_path, monkeypatch):
    import json

    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": [{"id": "a"}]})
    root = _tree(tmp_path)
    rows = root / "data" / "arguments.json"
    rows.write_text(json.dumps([_argument_row()]))
    assert gate.content_problems("main", root) == []
    rows.write_text(json.dumps([_argument_row("https://evil.example/r/netsec/comments/abc123/")]))
    assert any("permalink" in p for p in gate.content_problems("main", root))


# --------------------------------------------------- new claims against main's registry
def _claims_root(tmp_path, evidence_url):
    (tmp_path / "data").mkdir()
    claims = [
        {"id": "kept", "status": "current", "evidence": [{"url": "https://blog.example/old"}]},
        {"id": "fresh", "status": "current", "title": "t", "statement": "s",
         "guidance": "g", "evidence": [{"url": evidence_url}]},
    ]  # fmt: skip
    (tmp_path / "data" / "claims.json").write_text(json.dumps({"claims": claims}))
    return tmp_path


def _fake_git(monkeypatch, registry_doc):
    main = {"claims": [{"id": "kept", "evidence": [{"url": "https://blog.example/old"}]}]}
    monkeypatch.setattr(gate, "main_ledger", lambda base: main)
    monkeypatch.setattr(gate, "git_json", lambda ref, default: registry_doc)


FEED = {"id": "rss:a", "type": "rss", "active": True, "url": "https://blog.example/feed/"}


@pytest.mark.parametrize("doc", [{"sources": [FEED]}, [FEED]])
def test_new_claim_check_reads_main_registry_in_either_shape(tmp_path, monkeypatch, doc):
    _fake_git(monkeypatch, doc)
    assert (
        gate.new_claim_check("origin/main", _claims_root(tmp_path, "https://blog.example/p")) == []
    )


def test_new_claim_check_refuses_a_host_main_does_not_register(tmp_path, monkeypatch):
    _fake_git(monkeypatch, {"sources": [FEED]})
    root = _claims_root(tmp_path, "https://evil.example/p")
    assert gate.new_claim_check("origin/main", root) != []


def test_new_claim_check_without_a_registry_on_main_refuses(tmp_path, monkeypatch):
    _fake_git(monkeypatch, {})
    root = _claims_root(tmp_path, "https://blog.example/p")
    assert gate.new_claim_check("origin/main", root) != []


def test_content_problems_includes_the_new_claim_check():
    import inspect

    assert "new_claim_check(base, root)" in inspect.getsource(gate.content_problems)


# ---------------------------------------------------------------- hot-incident rows


def _hot_tree(tmp_path, doc):
    root = _tree(tmp_path)
    (root / "data" / "hot_incidents.json").write_text(json.dumps(doc))
    return root


def test_hot_check_passes_the_committed_file():
    assert gate.hot_incident_check(gate.ROOT, "main") == []


def test_hot_check_without_a_file_is_clean(tmp_path):
    assert gate.hot_incident_check(_tree(tmp_path), "main") == []


def test_hot_check_refuses_a_malformed_row(tmp_path):
    problems = gate.hot_incident_check(
        _hot_tree(tmp_path, {"incidents": [{"id": "Bad Id"}]}), "main"
    )
    assert problems and all(p.startswith("hot_incidents.json: ") for p in problems)


def test_hot_check_refuses_a_row_that_is_not_an_object(tmp_path):
    assert gate.hot_incident_check(_hot_tree(tmp_path, {"incidents": ["x"]}), "main")


@pytest.mark.parametrize("doc", [[], {"incidents": "x"}, {"incidents": None}, {}])
def test_hot_check_refuses_a_file_without_a_row_list(tmp_path, doc):
    assert gate.hot_incident_check(_hot_tree(tmp_path, doc), "main") == [
        "hot_incidents.json: `incidents` is not a list"
    ]


def test_hot_check_refuses_a_duplicate_id(tmp_path):
    import copy

    import hot_incidents as hot

    row = copy.deepcopy(hot.load()[0])  # any committed row: no pin on a particular incident
    problems = gate.hot_incident_check(_hot_tree(tmp_path, {"incidents": [row, row]}), "main")
    assert any("duplicate id" in p for p in problems)


@pytest.mark.parametrize("bar", [5, True])
def test_hot_check_refuses_a_row_validate_cannot_read(tmp_path, bar):
    import copy

    import hot_incidents as hot

    row = copy.deepcopy(hot.load()[0])
    row["bar"] = bar  # `"x" in 5` raises inside validate; the gate must refuse, not crash
    problems = gate.hot_incident_check(_hot_tree(tmp_path, {"incidents": [row]}), "main")
    assert problems and all(p.startswith("hot_incidents.json: ") for p in problems)


def test_content_problems_refuse_a_bad_hot_file(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": [{"id": "a"}]})
    root = _hot_tree(tmp_path, {"incidents": [{"id": "Bad Id"}]})
    assert any("hot_incidents.json" in p for p in gate.content_problems("main", root))


def test_hot_check_refuses_a_scan_that_deletes_a_file_main_has(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "git_json", lambda ref_path, default: {"incidents": []})
    problems = gate.hot_incident_check(_tree(tmp_path), "origin/main")
    assert problems == ["hot_incidents.json: main has it and this PR removes it"]


def test_hot_check_lets_a_file_absent_on_both_sides_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "git_json", lambda ref_path, default: default)
    assert gate.hot_incident_check(_tree(tmp_path), "origin/main") == []


def test_content_problems_refuse_a_deleted_hot_file(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "main_ledger", lambda base: {"claims": [{"id": "a"}]})
    real = gate.git_json
    monkeypatch.setattr(
        gate,
        "git_json",
        lambda ref_path, default: (
            {"incidents": []}
            if ref_path.endswith(":data/hot_incidents.json")
            else real(ref_path, default)
        ),
    )
    assert any("removes it" in p for p in gate.content_problems("main", _tree(tmp_path)))
