"""
check_submission - test the rows a pull request adds against CONTRIBUTING.md.

Compares two copies of README.md and checks only the tool rows that are new:
row format, clean links, duplicates, and for GitHub repos whether the repo exists,
is archived, is dormant, is very new, or falls under the star bar.

FAIL breaks a written rule. REVIEW needs a maintainer to look: a rule with a
documented exception, or a pattern seen in copycat repos (a listed tool's name under
another owner, or plenty of stars with almost no forks). Neither says a repo is
malicious. The check is advisory; a maintainer still decides.

    python tools/check_submission.py --base old/README.md --head README.md

Only fetch_repo touches GitHub, so everything else is unit-tested offline. CC0.
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

MIN_STARS = 250
MIN_AGE_DAYS = 56
MAX_IDLE_DAYS = 180

_ROW = re.compile(r"^\|\s*(🟢|🔵|🟠)")
_NAME = re.compile(r"^(🟢|🔵|🟠) \[([^\]]+)\]\((https?://[^)\s]+)\)$")
_REPO = re.compile(r"^https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.I)
_TRACKING = re.compile(r"[?&](utm_[a-z]+|ref|referral|aff|affiliate|via|gclid|fbclid)=", re.I)
# repo names too generic to say anything about copying
_GENERIC = {"gateway", "inspector", "sdk", "python-sdk", "evals", "mcp-gateway", "agent", "docs"}


def parse_rows(text: str):
    """Every tool row as {'line', 'cells', 'marker', 'name', 'url', 'repo'}."""
    rows = []
    for raw in text.splitlines():
        line = raw.strip()
        if not _ROW.match(line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        m = _NAME.match(cells[0])
        url = m.group(3) if m else None
        g = _REPO.match(url) if url else None
        repo = f"{g.group(1)}/{g.group(2).removesuffix('.git')}" if g else None
        rows.append({"line": line, "cells": cells, "marker": cells[0][0],
                     "name": m.group(2) if m else cells[0][1:].strip(), "url": url, "repo": repo})
    return rows


def _key(row):
    return (row["repo"] or row["url"] or row["name"]).lower().rstrip("/")


def added_rows(base: str, head: str):
    """Rows whose link is not in the base list. Moved or reworded rows don't count."""
    known = {_key(r) for r in parse_rows(base)}
    return [r for r in parse_rows(head) if _key(r) not in known]


def check_row(row, head_rows, repo_data, now: dt.datetime):
    """Return [(level, message)]. repo_data: a dict, None (no such repo) or 'unknown'."""
    out = []
    if len(row["cells"]) != 4:
        out.append(("FAIL", f"expected 4 columns (tool, stars, license, description), found {len(row['cells'])}"))
    if row["url"] is None:
        out.append(("FAIL", "the first cell should be `<marker> [Name](https://link)`"))
        return out
    if _TRACKING.search(row["url"]):
        out.append(("FAIL", "the link carries a tracking or referral parameter"))
    if sum(_key(r) == _key(row) for r in head_rows) > 1:
        out.append(("FAIL", "this link is listed more than once"))
    if row["repo"] is None:
        out.append(("REVIEW", "no GitHub repo: confirm real docs, plus self-serve signup or published pricing"))
        return out

    short = row["repo"].split("/")[1].lower()
    for r in head_rows:
        if r["repo"] and r["repo"].lower() != row["repo"].lower() \
                and r["repo"].split("/")[1].lower() == short and short not in _GENERIC:
            out.append(("REVIEW", f"same repo name as {r['repo']}, which is listed: confirm this isn't a copy"))
            break

    if repo_data == "unknown":
        out.append(("REVIEW", "GitHub didn't answer, so the repo checks were skipped: re-run this job"))
        return out
    if repo_data is None:
        out.append(("FAIL", "GitHub repo not found"))
        return out
    if repo_data["archived"]:
        out.append(("FAIL", "the repo is archived"))
    if repo_data["last_commit"] and _days(repo_data["last_commit"], now) > MAX_IDLE_DAYS:
        out.append(("FAIL", f"no commit since {repo_data['last_commit'][:10]} (the limit is 6 months)"))
    age = _days(repo_data["created"], now)
    if age < MIN_AGE_DAYS:
        out.append(("FAIL", f"the repo is {age} days old (the minimum is 8 weeks)"))
    stars, forks = repo_data["stars"], repo_data["forks"]
    if row["marker"] != "🟠" and stars < MIN_STARS:
        out.append(("REVIEW", f"{stars} stars, under {MIN_STARS}: needs a recognized lab or organization behind it"))
    if stars >= MIN_STARS and forks * 100 < stars:
        out.append(("REVIEW", f"{stars} stars but {forks} forks: check the stars look organic"))
    if not repo_data["license"]:
        out.append(("REVIEW", "GitHub detects no license: confirm the License cell by hand"))
    return out


def _days(iso: str, now: dt.datetime) -> int:
    return (now - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days


def fetch_repo(repo: str):
    """Live facts for owner/name, None on a 404, 'unknown' if GitHub can't answer."""
    try:
        d = _get(f"https://api.github.com/repos/{repo}")
        commits = _get(f"https://api.github.com/repos/{repo}/commits?per_page=1")
    except urllib.error.HTTPError as e:
        return None if e.code == 404 else "unknown"
    except (OSError, ValueError):
        return "unknown"
    return {"stars": d["stargazers_count"], "forks": d["forks_count"], "created": d["created_at"],
            "archived": d["archived"], "license": (d.get("license") or {}).get("spdx_id"),
            "last_commit": commits[0]["commit"]["committer"]["date"] if commits else None}


def _get(url: str):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if os.getenv("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.load(resp)


def report(results) -> str:
    """Markdown for the job summary."""
    if not results:
        return "## Submission check\n\nNo new tool rows in this pull request.\n"
    out = ["## Submission check", ""]
    for row, findings in results:
        level = "FAIL" if any(f[0] == "FAIL" for f in findings) else "REVIEW" if findings else "PASS"
        out.append(f"### {level}: {row['repo'] or row['url'] or 'row without a link'}")
        out += [f"- **{lvl}** {msg}" for lvl, msg in findings] or ["- Meets the automatic checks."]
        out.append("")
    out.append("A maintainer still decides. The rules are in CONTRIBUTING.md.")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Check the tool rows a pull request adds.")
    p.add_argument("--base", required=True, help="README.md before the change")
    p.add_argument("--head", required=True, help="README.md after the change")
    args = p.parse_args(argv)
    head = pathlib.Path(args.head).read_text(encoding="utf-8")
    new = added_rows(pathlib.Path(args.base).read_text(encoding="utf-8"), head)
    now = dt.datetime.now(dt.timezone.utc)
    head_rows = parse_rows(head)
    results = [(r, check_row(r, head_rows, fetch_repo(r["repo"]) if r["repo"] else None, now)) for r in new]
    print(report(results))
    return int(any(lvl == "FAIL" for _, f in results for lvl, _ in f))


if __name__ == "__main__":
    sys.exit(main())
