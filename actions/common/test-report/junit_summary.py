#!/usr/bin/env python3
"""Write a short test summary (and one annotation per failed test) from a JUnit XML file.

Usage: junit_summary.py <junit.xml> [title]
Always exits 0: the test step decides pass/fail, this step only reports.
"""
import os
import sys
import xml.etree.ElementTree as ET


def summarize(path):
    cases = ET.parse(path).getroot().iter("testcase")
    total, failed = 0, []
    for case in cases:
        total += 1
        if case.find("failure") is not None or case.find("error") is not None:
            failed.append(case.get("name", "?"))
    return total, failed


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "junit.xml"
    title = sys.argv[2] if len(sys.argv) > 2 else "Tests"
    if not os.path.isfile(path):
        print(f"::warning::{path} not found, tests did not run")
        return 0

    total, failed = summarize(path)
    status = "passed" if not failed else "FAILED"
    lines = [f"### {title}: {status}", "", f"{total - len(failed)}/{total} tests passed", ""]
    lines += [f"- failed: `{name}`" for name in failed]
    for name in failed:
        print(f"::error title=Test failed::{name}")

    text = "\n".join(lines) + "\n"
    print(text)
    if "GITHUB_STEP_SUMMARY" in os.environ:
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
