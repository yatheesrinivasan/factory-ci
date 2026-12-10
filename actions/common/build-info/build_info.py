#!/usr/bin/env python3
"""Collect this build's artifacts and write build-info.json next to them.

build-info.json records which commit, preset, compiler and toolchain image produced
the artifacts, their sha256, the test result and, if a requirements file is given,
which requirements are verified by passing tests.
Inputs come from FI_* environment variables set by action.yml.
"""
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


def first_line(cmd, cwd):
    try:
        out = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=30)
        return out.stdout.strip().splitlines()[0] if out.stdout.strip() else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compiler_used(build_dir):
    """The compiler CMake actually used for this preset, as recorded in CMakeCache.txt."""
    cache = build_dir / "CMakeCache.txt"
    if not cache.is_file():
        return ""
    for key in ("CMAKE_CXX_COMPILER:", "CMAKE_C_COMPILER:"):
        for line in cache.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith(key):
                return first_line([line.split("=", 1)[1], "--version"], build_dir)
    return ""


def norm(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def trace(req_file, cases):
    """Link each requirement ("REQ-RB-003: text") to the tests whose name contains its ID."""
    rows = []
    for line in req_file.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*(REQ[-_A-Za-z0-9]+)\s*:\s*(.+?)\s*$", line)
        if not m:
            continue
        hits = [c for c in cases if norm(m[1]) in norm(c.get("name", ""))]
        passed = all(c.find("failure") is None and c.find("error") is None and c.find("skipped") is None for c in hits)
        status = "not tested" if not hits else ("passed" if passed else "failed")
        rows.append({"id": m[1], "requirement": m[2], "tests": [c.get("name") for c in hits], "status": status})
    return rows


def write_trace_summary(rows):
    for r in rows:
        if r["status"] != "passed":
            print(f"::warning title=Traceability::{r['id']} is {r['status']}: {r['requirement']}")
    if "GITHUB_STEP_SUMMARY" in os.environ:
        ok = sum(r["status"] == "passed" for r in rows)
        lines = [f"### Requirements: {ok}/{len(rows)} verified by passing tests", "", "| ID | Requirement | Tests | Result |", "|---|---|---|---|"]
        lines += [f"| {r['id']} | {r['requirement']} | {len(r['tests'])} | {r['status']} |" for r in rows]
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")


def main():
    env = os.environ
    workspace = Path(env.get("GITHUB_WORKSPACE", "."))
    project = workspace / env.get("FI_WORKING_DIRECTORY", ".")
    preset = env["FI_PRESET"]
    build_dir = project / env["FI_BUILD_DIR"]
    out = workspace / env["FI_OUTPUT_DIR"]
    out.mkdir(parents=True, exist_ok=True)

    artifacts = []
    for pattern in json.loads(env.get("FI_ARTIFACT_PATHS") or "[]"):
        for match in glob.glob(str(project / pattern.replace("{preset}", preset))):
            src = Path(match)
            if src.is_file():
                shutil.copy2(src, out / src.name)
                artifacts.append({"file": src.name, "sha256": sha256(src)})

    tests = None
    cases = []
    junit = build_dir / "junit.xml"
    if junit.is_file():
        shutil.copy2(junit, out / "junit.xml")
        cases = list(ET.parse(junit).getroot().iter("testcase"))
        failed = sum(1 for c in cases if c.find("failure") is not None)
        tests = {"total": len(cases), "failed": failed}

    requirements = None
    req_file = project / env["FI_REQUIREMENTS"] if env.get("FI_REQUIREMENTS") else None
    if req_file and req_file.is_file():
        requirements = trace(req_file, cases)
        write_trace_summary(requirements)

    git = ["git", "-c", "safe.directory=*"]
    info = {
        "project": env.get("FI_PROJECT_NAME", ""),
        "commit": env.get("GITHUB_SHA") or first_line(git + ["rev-parse", "HEAD"], project),
        "version": first_line(git + ["describe", "--tags", "--always"], project),
        "preset": preset,
        "compiler": compiler_used(build_dir),
        "toolchain_image": env.get("FI_TOOLCHAIN_IMAGE") or "runner host",
        "pipeline_version": env.get("FI_FACTORY_REF", ""),
        "pipeline_commit": first_line(git + ["rev-parse", "HEAD"], workspace / ".factory"),
        "run": f"{env.get('GITHUB_SERVER_URL', '')}/{env.get('GITHUB_REPOSITORY', '')}/actions/runs/{env.get('GITHUB_RUN_ID', '')}",
        "tests": tests,
        "requirements": requirements,
        "artifacts": artifacts,
    }
    (out / "build-info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
