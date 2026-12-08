#!/usr/bin/env python3
"""Turn a CTest/JUnit XML report into a GitHub job-summary table and error annotations.

Usage: junit_summary.py <junit.xml> [title]
Exit code is always 0: pass/fail is owned by the test step; this step only reports.
"""
from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field


@dataclass
class Report:
    total: int = 0
    passed: int = 0
    failed: int = 0
    skipped: int = 0
    seconds: float = 0.0
    failures: list[tuple[str, str]] = field(default_factory=list)


def parse(path: str) -> Report:
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
    rep = Report()
    for suite in suites:
        for case in suite.findall("testcase"):
            rep.total += 1
            rep.seconds += float(case.get("time") or 0)
            failure = case.find("failure")
            if failure is None:
                failure = case.find("error")
            if failure is not None:
                rep.failed += 1
                text = (failure.get("message") or "") + "\n" + (failure.text or "")
                out = case.findtext("system-out") or ""
                rep.failures.append((case.get("name", "?"), (text.strip() + "\n" + out.strip()).strip()))
            elif case.find("skipped") is not None or case.get("status") in ("notrun", "disabled"):
                rep.skipped += 1
            else:
                rep.passed += 1
    return rep


def markdown(rep: Report, title: str) -> str:
    icon = "✅" if rep.failed == 0 and rep.total > 0 else "❌"
    lines = [
        f"## {icon} {title}",
        "",
        "| Total | Passed | Failed | Skipped | Duration |",
        "|---:|---:|---:|---:|---:|",
        f"| {rep.total} | {rep.passed} | {rep.failed} | {rep.skipped} | {rep.seconds:.2f}s |",
    ]
    if rep.total == 0:
        lines += ["", "> ⚠️ No tests were discovered. Check `enable_testing()` and your test registration."]
    for name, detail in rep.failures:
        snippet = detail[-1500:] if detail else "(no output captured)"
        lines += ["", f"<details><summary>❌ <code>{name}</code></summary>", "", "```text", snippet, "```", "</details>"]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else "junit.xml"
    title = argv[2] if len(argv) > 2 else "Test results"
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if not os.path.isfile(path):
        print(f"::warning title=Test report::{path} not found (tests did not run?)")
        return 0
    rep = parse(path)
    md = markdown(rep, title)
    for name, _ in rep.failures:
        print(f"::error title=Test failed::{name}")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
