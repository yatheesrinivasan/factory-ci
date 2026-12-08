#!/usr/bin/env python3
"""Read factory.yaml, apply defaults, and write the values as GitHub step outputs.

Run locally to check a config before pushing:  python3 parse_config.py factory.yaml
"""
import json
import os
import sys

import yaml

DEFAULTS = {
    "project": {"name": None},
    "build": {"presets": None, "toolchainImage": ""},
    "test": {"enabled": True, "timeoutSeconds": 300},
    "staticAnalysis": {"enabled": False, "paths": ["src"], "includeDirs": ["include"], "std": "c11"},
    "artifacts": {"paths": [], "retentionDays": 14},
}


def load(path):
    with open(path, encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}

    errors = []
    cfg = {}
    for section, fields in DEFAULTS.items():
        given = raw.get(section) or {}
        for key in given:
            if key not in fields:
                errors.append(f"{section}.{key}: unknown key (allowed: {', '.join(fields)})")
        cfg[section] = {**fields, **given}
    for section in raw:
        if section not in DEFAULTS and section != "version":
            errors.append(f"{section}: unknown section")

    if not cfg["project"]["name"]:
        errors.append("project.name: required")
    presets = cfg["build"]["presets"]
    if not isinstance(presets, list) or not presets:
        errors.append("build.presets: list at least one CMake preset")
    for p in cfg["artifacts"]["paths"] + cfg["staticAnalysis"]["paths"]:
        if p.startswith("/") or ".." in p:
            errors.append(f"path must be relative to the project: {p}")
    return cfg, errors


def outputs(cfg):
    sa = cfg["staticAnalysis"]
    return {
        "project_name": cfg["project"]["name"],
        "presets": json.dumps(cfg["build"]["presets"]),
        "toolchain_image": cfg["build"]["toolchainImage"],
        "test_enabled": str(cfg["test"]["enabled"]).lower(),
        "test_timeout": str(cfg["test"]["timeoutSeconds"]),
        "static_analysis_enabled": str(sa["enabled"]).lower(),
        "static_analysis_paths": " ".join(sa["paths"]),
        "static_analysis_includes": " ".join(sa["includeDirs"]),
        "static_analysis_std": sa["std"],
        "artifact_paths": json.dumps(cfg["artifacts"]["paths"]),
        "retention_days": str(cfg["artifacts"]["retentionDays"]),
    }


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "factory.yaml"
    if not os.path.isfile(path):
        print(f"::error::{path} not found")
        return 1
    cfg, errors = load(path)
    for err in errors:
        print(f"::error file={path}::{err}")
    if errors:
        return 1

    values = outputs(cfg)
    for key, value in values.items():
        print(f"{key}={value}")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as fh:
            fh.writelines(f"{k}={v}\n" for k, v in values.items())
    return 0


if __name__ == "__main__":
    sys.exit(main())
