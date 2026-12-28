import datetime as dt
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from check_submission import added_rows, check_row, parse_rows, report  # noqa: E402

NOW = dt.datetime(2026, 12, 28, tzinfo=dt.timezone.utc)
BASE = """\
| Tool | ⭐ | License | Description |
|---|---|---|---|
| 🟢 [promptfoo](https://github.com/promptfoo/promptfoo) | 28.7k | MIT | Tests prompts. |
| 🟠 [Lunary](https://lunary.ai) | - | commercial | Analytics. |
"""
GOOD = {"stars": 900, "forks": 80, "created": "2025-01-01T00:00:00Z", "archived": False,
        "license": "MIT", "last_commit": "2026-12-20T00:00:00Z"}


def run(row_text, data=GOOD):
    head = BASE + row_text + "\n"
    (row,) = added_rows(BASE, head)
    return check_row(row, parse_rows(head), data, NOW)


def has(findings, level, text):
    return any(lvl == level and text in msg for lvl, msg in findings)


NEW = "| 🟢 [Tool](https://github.com/acme/tool) | 900 | MIT | Traces agents. |"


def test_good_row_passes():
    assert run(NEW) == []


def test_moved_or_reworded_rows_are_not_new():
    lines = BASE.splitlines()
    lines[2], lines[3] = lines[3], lines[2].replace("Tests prompts.", "Reworded.")
    assert added_rows(BASE, "\n".join(lines)) == []


@pytest.mark.parametrize("change, level, text", [
    ({"archived": True}, "FAIL", "archived"),
    ({"last_commit": "2026-05-25T00:00:00Z"}, "FAIL", "no commit since 2026-05-25"),
    ({"created": "2026-12-22T00:00:00Z"}, "FAIL", "6 days old"),
    ({"stars": 100}, "REVIEW", "under 250"),
    ({"stars": 446, "forks": 0}, "REVIEW", "0 forks"),
    ({"license": None}, "REVIEW", "no license"),
])
def test_repo_rules(change, level, text):
    assert has(run(NEW, {**GOOD, **change}), level, text)


def test_boundaries_are_allowed():
    edge = {**GOOD, "stars": 250, "forks": 3, "created": "2026-11-02T00:00:00Z",
            "last_commit": "2026-07-01T00:00:00Z"}
    assert run(NEW, edge) == []


def test_missing_repo_fails_but_an_outage_does_not():
    assert has(run(NEW, None), "FAIL", "not found")
    assert [f[0] for f in run(NEW, "unknown")] == ["REVIEW"]


def test_copycat_name_is_flagged():
    row = "| 🟢 [promptfoo](https://github.com/someone/promptfoo) | 446 | MIT | Tests prompts. |"
    assert has(run(row), "REVIEW", "same repo name as promptfoo/promptfoo")


def test_generic_names_are_not_flagged():
    base = BASE + "| 🟢 [A](https://github.com/a/gateway) | 900 | MIT | Gateway. |\n"
    head = base + "| 🟢 [B](https://github.com/b/gateway) | 900 | MIT | Gateway. |\n"
    (row,) = added_rows(base, head)
    assert check_row(row, parse_rows(head), GOOD, NOW) == []


def test_commercial_rows():
    sdk = "| 🟠 [Acme](https://github.com/acme/sdk-py) | 15 (SDK) | MIT | Tracing SDK. |"
    assert run(sdk, {**GOOD, "stars": 15}) == []
    assert has(run("| 🟠 [Acme](https://acme.dev/docs) | - | commercial | Tracing. |"), "REVIEW", "pricing")


def test_format_and_link_rules():
    assert has(run("| 🟢 Tool | 900 | MIT | No link. |"), "FAIL", "first cell")
    assert has(run("| 🟢 [Tool](https://github.com/acme/tool) | MIT | Three cells. |"), "FAIL", "4 columns")
    assert has(run("| 🟠 [T](https://t.dev/?utm_source=x) | - | commercial | D. |"), "FAIL", "tracking")


def test_adding_the_same_tool_twice_fails():
    head = BASE + NEW + "\n" + NEW + "\n"
    row = added_rows(BASE, head)[0]
    assert has(check_row(row, parse_rows(head), GOOD, NOW), "FAIL", "more than once")


def test_report_levels():
    row = parse_rows(NEW)[0]
    assert "PASS: acme/tool" in report([(row, [])])
    assert "FAIL: acme/tool" in report([(row, [("REVIEW", "x"), ("FAIL", "y")])])
    assert "No new tool rows" in report([])
