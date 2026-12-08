#!/usr/bin/env python3
"""Collect build artifacts and write build-info.json, the traceability manifest of one build leg.

It links: source revision -> build configuration (preset, compilers, toolchain image,
factory.yaml hash, pipeline version) -> artifacts (sha256) -> test evidence (JUnit).
All inputs arrive as environment variables set by action.yml, so the script also runs locally.
"""
from __future__ import annotations

import datetime as dt
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SCHEMA = "factory.build-info/v1"


def sh(args: list[str], cwd: Path) -> str:
    try:
        out = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=30, check=False)
        return out.stdout.strip().splitlines()[0] if out.returncode == 0 and out.stdout.strip() else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def cmake_cache(build_dir: Path) -> dict[str, str]:
    wanted = {"CMAKE_BUILD_TYPE", "CMAKE_C_COMPILER", "CMAKE_CXX_COMPILER", "CMAKE_TOOLCHAIN_FILE", "CMAKE_GENERATOR"}
    values: dict[str, str] = {}
    cache = build_dir / "CMakeCache.txt"
    if cache.is_file():
        for line in cache.read_text(encoding="utf-8", errors="replace").splitlines():
            if ":" in line and "=" in line and not line.startswith(("//", "#")):
                key = line.split(":", 1)[0]
                if key in wanted:
                    values[key] = line.split("=", 1)[1]
    return values


def test_counts(junit: Path) -> dict[str, int] | None:
    if not junit.is_file():
        return None
    root = ET.parse(junit).getroot()
    cases = root.iter("testcase")
    counts = {"total": 0, "failed": 0, "skipped": 0}
    for case in cases:
        counts["total"] += 1
        if case.find("failure") is not None or case.find("error") is not None:
            counts["failed"] += 1
        elif case.find("skipped") is not None or case.get("status") in ("notrun", "disabled"):
            counts["skipped"] += 1
    counts["passed"] = counts["total"] - counts["failed"] - counts["skipped"]
    return counts


def collect_artifacts(project_dir: Path, patterns: list[str], dest: Path, preset: str) -> list[dict[str, object]]:
    found: list[dict[str, object]] = []
    for pattern in patterns:
        # "{preset}" scopes a glob to the current build leg, e.g. build/{preset}/libfoo.a
        pattern = pattern.replace("{preset}", preset)
        for match in sorted(glob.glob(str(project_dir / pattern), recursive=True)):
            src = Path(match)
            if not src.is_file():
                continue
            rel = src.relative_to(project_dir)
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            found.append({"path": rel.as_posix(), "sha256": sha256(src), "bytes": src.stat().st_size})
    return found


def main() -> int:
    env = os.environ
    workspace = Path(env.get("GITHUB_WORKSPACE", os.getcwd()))
    project_dir = (workspace / env.get("FI_WORKING_DIRECTORY", ".")).resolve()
    build_dir = project_dir / env["FI_BUILD_DIR"]
    out_dir = (workspace / env["FI_OUTPUT_DIR"]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    patterns = json.loads(env.get("FI_ARTIFACT_PATHS") or "[]")

    cache = cmake_cache(build_dir)
    git = ["git", "-c", "safe.directory=*"]
    config_file = workspace / env.get("FI_CONFIG_FILE", "factory.yaml")

    junit = build_dir / "junit.xml"
    if junit.is_file():
        shutil.copy2(junit, out_dir / "junit.xml")

    info = {
        "schema": SCHEMA,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "project": env.get("FI_PROJECT_NAME", project_dir.name),
        "source": {
            "repository": env.get("GITHUB_REPOSITORY", ""),
            "commit": env.get("GITHUB_SHA") or sh(git + ["rev-parse", "HEAD"], project_dir),
            "ref": env.get("GITHUB_REF", sh(git + ["rev-parse", "--abbrev-ref", "HEAD"], project_dir)),
            "version": sh(git + ["describe", "--tags", "--always", "--dirty"], project_dir),
        },
        "build": {
            "preset": env.get("FI_PRESET", ""),
            "build_type": cache.get("CMAKE_BUILD_TYPE", ""),
            "generator": cache.get("CMAKE_GENERATOR", ""),
            "c_compiler": sh([cache["CMAKE_C_COMPILER"], "--version"], project_dir) if cache.get("CMAKE_C_COMPILER") else "",
            "cxx_compiler": sh([cache["CMAKE_CXX_COMPILER"], "--version"], project_dir) if cache.get("CMAKE_CXX_COMPILER") else "",
            "toolchain_file": cache.get("CMAKE_TOOLCHAIN_FILE", ""),
            "cmake": sh(["cmake", "--version"], project_dir),
            "toolchain_image": env.get("FI_TOOLCHAIN_IMAGE") or "(runner host)",
            "config_sha256": sha256(config_file) if config_file.is_file() else "",
        },
        "pipeline": {
            "factory_ref": env.get("FI_FACTORY_REF", ""),
            "run_url": (
                f"{env['GITHUB_SERVER_URL']}/{env['GITHUB_REPOSITORY']}/actions/runs/{env['GITHUB_RUN_ID']}"
                if env.get("GITHUB_RUN_ID") else ""
            ),
            "run_attempt": env.get("GITHUB_RUN_ATTEMPT", ""),
            "event": env.get("GITHUB_EVENT_NAME", "local"),
            "runner_os": env.get("RUNNER_OS", sys.platform),
        },
        "tests": test_counts(junit),
        "artifacts": collect_artifacts(project_dir, patterns, out_dir / "artifacts", env.get("FI_PRESET", "")),
    }

    (out_dir / "build-info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")

    summary = env.get("GITHUB_STEP_SUMMARY")
    if summary:
        tests = info["tests"]
        test_txt = f"{tests['passed']}/{tests['total']} passed" if tests else "not run"
        rows = [
            ("Commit", info["source"]["commit"][:12]),
            ("Version", info["source"]["version"]),
            ("Preset", info["build"]["preset"]),
            ("Compiler", info["build"]["cxx_compiler"] or info["build"]["c_compiler"]),
            ("Toolchain image", info["build"]["toolchain_image"]),
            ("Pipeline (factory_ref)", info["pipeline"]["factory_ref"]),
            ("Tests", test_txt),
            ("Artifacts", str(len(info["artifacts"]))),
        ]
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"### Traceability: `{info['build']['preset']}`\n\n| Field | Value |\n|---|---|\n")
            fh.writelines(f"| {k} | `{v}` |\n" for k, v in rows)
            fh.write("\n")

    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
