"""install_launchd.sh's plist, printed without installing anything (--print-plist).

The installer itself drives launchctl and uv and is verified by running it (ISA,
2026-10-19). Only the plist it would write is tested here: the first scan's time, and the
optional second-scan time (SLOT2=HH:MM, 2026-12-08) and its refusals.
"""

from __future__ import annotations

import os
import plistlib
import shutil
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "install_launchd.sh"


def print_plist(tmp_path: Path, *args: str, **env: str) -> subprocess.CompletedProcess:
    full = {k: v for k, v in os.environ.items() if k != "SLOT2"}  # only what the test sets
    full.update(SCAN_RUNNER_HOME=str(tmp_path / "runner"), **env)
    return subprocess.run(
        ["/bin/bash", str(SCRIPT), "--print-plist", *args],
        env=full,
        capture_output=True,
        text=True,
    )


def test_one_scan_a_day_by_default(tmp_path):
    res = print_plist(tmp_path)
    assert res.returncode == 0, res.stderr
    plist = plistlib.loads(res.stdout.encode())
    assert plist["StartCalendarInterval"] == {"Hour": 9, "Minute": 30}
    assert plist["EnvironmentVariables"] == {"SCAN_NOT_BEFORE": "09:30"}
    assert plist["StartInterval"] == 3600
    assert not (tmp_path / "runner").exists()  # printing changes nothing


def test_slot2_adds_a_second_start_and_tells_the_wrapper(tmp_path):
    res = print_plist(tmp_path, "9", "05", SLOT2="13:30", TZ="America/Los_Angeles")
    assert res.returncode == 0, res.stderr
    plist = plistlib.loads(res.stdout.encode())
    assert plist["StartCalendarInterval"] == [
        {"Hour": 9, "Minute": 5},
        {"Hour": 13, "Minute": 30},
    ]
    assert plist["EnvironmentVariables"] == {
        "SCAN_NOT_BEFORE": "09:05",
        "SCAN_SLOT2_NOT_BEFORE": "13:30",
    }


@pytest.mark.parametrize(
    "slot2,needle",
    [
        ("1:30", "must be HH:MM"),
        ("13:3", "must be HH:MM"),
        ("24:00", "must be HH:MM"),
        ("09:30", "must be after the first scan"),
        ("08:00", "must be after the first scan"),
        ("23:00", "when the UTC day turns here"),  # 16:00 PST / 17:00 PDT
    ],
)
def test_a_bad_slot2_is_refused(tmp_path, slot2, needle):
    res = print_plist(tmp_path, SLOT2=slot2, TZ="America/Los_Angeles")
    assert res.returncode == 1 and needle in res.stderr, res.stderr
    assert res.stdout == ""


@pytest.mark.skipif(shutil.which("plutil") is None, reason="plutil is macOS-only")
def test_the_printed_plist_passes_plutil(tmp_path):
    res = print_plist(tmp_path, SLOT2="13:30", TZ="America/Los_Angeles")
    out = tmp_path / "job.plist"
    out.write_text(res.stdout)
    lint = subprocess.run(["plutil", "-lint", str(out)], capture_output=True, text=True)
    assert lint.returncode == 0, lint.stdout + lint.stderr
