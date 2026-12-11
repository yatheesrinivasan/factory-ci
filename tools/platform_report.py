#!/usr/bin/env python3
"""Platform report: which repositories use the pipeline, which version, and how their CI is doing.

Finds every repository of an owner whose .github/workflows/ci.yml calls cpp-cmake-pipeline.yml
and reports per repository: pipeline version, last result, success rate, CI time p50/p90 and
time to first green build (repository created -> first successful CI run on main).

Usage: GH_TOKEN=<token> python3 platform_report.py <owner>
"""
import base64
import json
import os
import re
import statistics
import sys
import urllib.error
import urllib.request
from datetime import datetime

API = "https://api.github.com"


def get(path):
    req = urllib.request.Request(API + path, headers={
        "Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError:
        return None


def ts(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def run_stats(runs, created_at):
    """Success rate, p50/p90 duration and time to first green for completed runs (newest first)."""
    durations = sorted((ts(r["updated_at"]) - ts(r["run_started_at"])).total_seconds() for r in runs)
    greens = [ts(r["updated_at"]) for r in runs if r["conclusion"] == "success"]
    return {
        "runs": len(runs),
        "success_rate": round(100 * len(greens) / len(runs)) if runs else None,
        "p50_s": round(statistics.median(durations)) if durations else None,
        "p90_s": round(durations[int(0.9 * (len(durations) - 1))]) if durations else None,
        "last": runs[0]["conclusion"] if runs else None,
        "first_green_min": round((min(greens) - ts(created_at)).total_seconds() / 60, 1) if greens else None,
    }


def main():
    owner = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GITHUB_REPOSITORY_OWNER", "")
    rows = []
    for repo in get(f"/users/{owner}/repos?per_page=100") or []:
        ci = get(f"/repos/{repo['full_name']}/contents/.github/workflows/ci.yml")
        text = base64.b64decode(ci["content"]).decode() if ci else ""
        uses = re.search(r"cpp-cmake-pipeline\.yml@(\S+)", text)
        if not uses:
            continue
        runs = (get(f"/repos/{repo['full_name']}/actions/workflows/ci.yml/runs?branch=main&status=completed&per_page=100")
                or {}).get("workflow_runs", [])
        rows.append({"repo": repo["name"], "version": uses[1], **run_stats(runs, repo["created_at"])})

    versions = {}
    for r in rows:
        versions[r["version"]] = versions.get(r["version"], 0) + 1
    lines = [f"## Golden Path platform report ({owner})", "",
             f"{len(rows)} repositories use the pipeline. Versions: " + ", ".join(f"`{v}` x {n}" for v, n in sorted(versions.items())), "",
             "| Repository | Version | Last run | Success | CI time p50 / p90 | First green after creation |", "|---|---|---|---|---|---|"]
    for r in rows:
        first = f"{r['first_green_min']} min" if r["first_green_min"] is not None else "-"
        lines.append(f"| {r['repo']} | `{r['version']}` | {r['last']} | {r['success_rate']}% ({r['runs']} runs) | "
                     f"{r['p50_s']} s / {r['p90_s']} s | {first} |")
    report = "\n".join(lines) + "\n"
    print(report)
    with open("platform-report.md", "w", encoding="utf-8") as fh:
        fh.write(report)
    with open("platform-report.json", "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=2)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
